# TP 10 - Bilan

Machine : Windows 11, AMD Ryzen 7 PRO 4750U (16 coeurs logiques), Python 3.13 (.venv).
Ecarts : le port 8000 etant occupe par une autre application, l'API de la partie B a tourne
sur le port 8010. Pour les mesures, l'adresse 127.0.0.1 remplace localhost : sous Windows,
localhost essaie d'abord ::1 (IPv6, refuse par uvicorn) et perd environ 2 s par connexion.

## Mesures (etapes 6 et 7)
| Mesure                          | req/s | mediane  | p95       |
|---------------------------------|-------|----------|-----------|
| Modele charge une seule fois    | 26    | 33.2 ms  | 53.2 ms   |
| Modele recharge a chaque appel  | 8     | 115.4 ms | 140.2 ms  |
| 1 processus, 20 clients         | 23    | 884.8 ms | 1053.8 ms |
| 2 processus, 20 clients         | 53    | 379.8 ms | 541.4 ms  |

Recharger le modele a chaque appel multiplie la mediane par 3.5 (115.4 / 33.2), pour la meme
probabilite 0.8899. Deux processus traitent 2.3 fois plus de requetes par seconde (53 / 23).

## Securite (etapes 9 a 16)
| Pratique             | Attaque            | Brouillon                                  | Version securisee                          |
|----------------------|--------------------|--------------------------------------------|--------------------------------------------|
| 1 HTTPS              | espion             | X-API-Key: admin et dossier lus en clair   | octets chiffres (16 03 01...), reponse 200 |
| 2 Cle d'API          | dictionnaire       | cle trouvee en 11 essais ('admin')         | 14 essais, tous 401                        |
| 3 Secrets            | docker history     | ENV API_KEY=k3y-ex3mple-2026, printenv ok  | aucune ligne, printenv vide                |
| 4 Validation         | entrees piegees    | 3 x 200 absurdes (nuit=7...), 3 x 500      | 6 x 422, avant d'appeler le modele         |
| 5 Limite de debit    | 100 requetes       | 100 x 200 en 5.3 s                         | 54 x 200 + 46 x 429 en 4.0 s               |
| 6 Erreurs discretes  | montant = abc      | 500, 5235 caracteres (chemin, ligne, libs) | 422, 151 caracteres ; brouillon corrige : 21 |
| 7 Sans privileges    | touch dans models/ | root, modele_pirate.pkl cree               | app, Permission denied                     |
| 8 Journal            | lecture des logs   | 110 lignes cle=admin + dossier du client   | id, version, proba, duree ; 14x401, 7x422, 47x429 |

Note etape 13 : 54 et non 60 reponses 200, car les 6 requetes piegees de l'etape 12 avaient
deja ete comptees par limiter_debit dans la meme minute (les requetes 422 passent aussi par
la dependance). Avant l'etape 14, on a attendu une minute pour vider la fenetre.
