# TP 11 - Bilan
Parcours mobile : React Native (Expo SDK, Node.js 22.16)     Appareil : navigateur du poste (Expo web, port 8083)

Ecarts avec l'enonce, imposes par le poste : Flask sur 5001 (5000 = MLflow), Django sur 8001 (8080 = httpd,
8090 reserve par Windows), Expo web sur 8083 (8081 et 8082 = conteneurs d'un autre projet). ORIGINES_WEB a ete
adapte en consequence : http://localhost:8083,http://localhost:8082.

## Contrat (etape 3)
| Champ envoye | Type  | Bornes            |   | Champ renvoye  | Type   |
|--------------|-------|-------------------|---|----------------|--------|
| montant      | float | > 0 et <= 1000000 |   | fraude         | bool   |
| anciennete   | int   | 0 a 600 (mois)    |   | probabilite    | float  |
| freq_24h     | int   | 0 a 500           |   | version_modele | string |
| nuit         | int   | 0 ou 1            |   | id_requete     | string |

En-tete obligatoire : X-API-Key. Champ inconnu refuse (extra = forbid).
Codes : 200 prediction ; 401 cle absente ou invalide ; 422 donnees hors contrat ; 429 plus de 60 requetes par minute.

## Flask et Django (etapes 4 a 9)
| Test          | Flask v1                                 | Flask v2                           | Django                                                         |
|---------------|------------------------------------------|------------------------------------|----------------------------------------------------------------|
| Mme Benali    | Fraude probable : probabilite 0.8899     | Fraude probable : 0.8899           | Fraude probable : 0,8899 - modele 1.0.0, reference dc73d206    |
| montant = -5  | Transaction normale : probabilite 0.0011 | Valeur hors bornes : montant       | Assurez-vous que cette valeur est superieure ou egale a 0.01.  |
| montant = abc | Tous les champs doivent etre des nombres.| idem                               | (refuse par le champ numerique)                                |
| API arretee   | (sans objet)                             | (sans objet)                       | Service de prediction indisponible, reessayez plus tard.       |

Historique Django (administration) : 12000/2/15/nuit -> 1,0 (44388492) ; 250/84/1/jour -> 0,0 (871f1655) ;
1800/30/4/nuit -> 0,8899 (dc73d206). Les trois references se retrouvent dans le journal de l'API.

## Couche service sans ecran (etape 12, node essai.mjs)
| Cas                  | Message / resultat                              | Duree   |
|----------------------|-------------------------------------------------|---------|
| 1. dossier Benali    | fraude=true probabilite=0.8899 version=1.0.0    | 377 ms  |
| 2. montant = -5      | Donnees saisies invalides.                      | 19 ms   |
| 3. mauvaise cle      | Application non autorisee.                      | 9 ms    |
| 4. API arretee       | Pas de connexion au service.                    | 11 ms   |
| 5. API muette (3 s)  | Le service ne repond pas, reessayez.            | 3022 ms |

## Plan de tests (etape 17)
| # | Test               | Message attendu                         | Obtenu                                                        | Capture |
|---|--------------------|-----------------------------------------|---------------------------------------------------------------|---------|
| 1 | Mme Benali         | verdict, 0.8899, version, reference     | Fraude probable, 0.8899, modele 1.0.0, ref. 8d506318          | test1_benali.png |
| 2 | montant = -5       | Donnees saisies invalides.              | Donnees saisies invalides.                                    | test2_montant_-5.png |
| 3 | mauvaise cle       | Application non autorisee.              | Application non autorisee. (couche service, cas 3 ; ecran non rejoue) | - |
| 4 | conteneur arrete   | Pas de connexion / Service indisponible | appli : Pas de connexion au service. ; Django : Service de prediction indisponible, reessayez plus tard. | test4_conteneur_arrete.png, django_04_api_arretee.png |
| 5 | API muette         | Le service ne repond pas, reessayez.    | Le service ne repond pas, reessayez. (couche service, cas 5 ; ecran non rejoue) | - |
| 6 | sans CORS (web)    | Pas de connexion au service.            | Pas de connexion au service. ; console : blocked by CORS policy ; journal : OPTIONS 400 | test6_sans_cors.png |
| 7 | Django, montant -5 | refuse, aucune ligne dans le journal    | refuse par le formulaire ; 0 ligne prediction dans le journal | django_02_montant_-5.png |
| 8 | mode avion (tel.)  | Pas de connexion au service.            | non joue : pas de telephone, application testee dans le navigateur | - |

Tests 3 et 5 cote ecran : Expo etait lance en mode sans rechargement, l'ecran n'a pas pris la modification de
src/config.js. Les deux messages sont produits par src/service.js et ont ete verifies sur ce fichier (etape 12).

## Trace (etape 16)
Reference application : 4fc557b5   Reference Django : 13c53998
Lignes du journal du conteneur (docker logs fraude-tp11) :
    INFO: "OPTIONS /v1/predict HTTP/1.1" 200 OK          <- pre-verification CORS du navigateur (application web)
    prediction id=4fc557b5 version=1.0.0 proba=0.8899 duree_ms=160.3
    prediction id=13c53998 version=1.0.0 proba=0.8899 duree_ms=260.6   <- Django : pas de ligne OPTIONS (serveur a serveur)
