# TP 7 - Automatiser les workflows MLOps (Prefect + Node-RED)

## Synthese comparative

| Critere                  | Prefect (orchestrateur)          | Node-RED (low-code)               | Chaine CI (GitHub Actions, GitLab CI) |
|--------------------------|----------------------------------|-----------------------------------|---------------------------------------|
| Ce qui declenche         | une planification (cron          | un evenement : bouton (inject),   | un evenement Git : push, merge        |
| l'execution              | `0 6 * * 1`), un Quick run dans  | minuterie (toutes les 10 s), une  | request, tag, ou un cron              |
|                          | l'UI, un appel API               | erreur (noeud catch), un webhook  |                                       |
| Qui peut la modifier     | un developpeur Python (code      | n'importe qui a acces a l'editeur | un developpeur, via une merge request |
|                          | `flow_mlops.py` + deploiement)   | web, a la souris, sans relecture  | relue sur le fichier YAML             |
| En cas d'echec           | tache en rouge (Failed), journaux| le noeud passe en erreur (statut  | job rouge, merge bloque, mail a       |
|                          | par tache, reessais automatiques | rouge), le catch route l'erreur   | l'auteur du commit                    |
|                          | (2 sur le pipeline), arret du    | vers une alerte et un journal     |                                       |
|                          | flux : rien n'est promu          | (`reports/alertes.log`)           |                                       |
| Comment on la versionne  | le code Python est dans Git      | export JSON (`nodered/flows.json`)| le YAML du pipeline est dans Git avec |
|                          | (le deploiement se recree avec   | commite a la main ; illisible en  | le code qu'il teste                   |
|                          | `prefect deploy`)                | diff (positions x/y, ids)         |                                       |
| Adapte a                 | des TRAITEMENTS recurrents en    | brancher ces traitements sur des  | valider le CODE a chaque modification |
|                          | Python : reentrainement, ETL,    | evenements, surveillance simple,  | (tests, lint, `dvc repro` sur petit   |
|                          | batch d'inference, avec suivi    | alertes, boutons pour un profil   | jeu, construction d'image)            |
|                          | et historique                    | metier                            |                                       |

**Conclusion** : Prefect execute et surveille des traitements recurrents ecrits en Python ;
Node-RED branche ces traitements sur des evenements (un bouton, une minuterie, une erreur)
sans code ; une chaine CI valide le code a chaque modification. Les trois sont
complementaires.

## Resultats obtenus

Mesures prises le 30/10/2026 sur ce poste (Windows 11, Prefect 3.9.0, Node-RED 5.0.9,
Node.js 22.16.0, MLflow 3.16.1). Logs bruts : `reports/tp7_logs/`, captures : `rendu/tp7/captures/`.

| Execution Prefect   | Declenchee par                         | Etat      | F1     |
|---------------------|----------------------------------------|-----------|--------|
| vengeful-ringtail   | `python flow_mlops.py` (etape 2)       | Completed | 0.8636 |
| thistle-goldfish    | `python flow_mlops.py`, max_depth 2    | Failed    | 0.2013 |
| mini-barnacle       | relance, `entrainer` en cache DVC      | Completed | 0.8636 |
| speedy-terrier      | UI : Run > Quick run (etape 5), worker | Completed | 0.8636 |
| celadon-wapiti      | Node-RED flux 1 (appel du bouton)      | Completed | 0.8636 |
| jade-koel           | Node-RED flux 1, clic dans l'editeur   | Completed | 0.8636 |
| puzzling-albatross  | planification : lundi 02/11/2026 6 h   | Scheduled | -      |

- **Etape 3** : `valider` echoue avec `ValueError: F1 0.2013 < seuil 0.82 : modele refuse`,
  `notifier` n'est jamais execute (3 taches sur 4). A la relance, DVC affiche
  `Stage 'entrainer' is cached - skipping run` : le modele de profondeur 12 est restaure
  sans reentrainement.
- **Etape 4** : deploiement `reentrainement-fraude/hebdomadaire`, id
  `2f52285d-9954-46ef-8212-17ea469ed97c`, pool `pool-tp`, cron `0 6 * * 1`.
- **Etape 8** : service FLAML arrete a 10:02:06 ; 5 incidents dans `reports/alertes.log`
  (un toutes les 10 s, `RequestError: connect ECONNREFUSED 127.0.0.1:8101`) ; apres la
  relance du service, les alertes cessent et "Transaction suspecte : 8500 MAD la nuit"
  revient.

### Ecarts avec l'enonce

- **Pipeline DVC du TP 4 absent** : le projet n'avait pas de `dvc.yaml`. Il a ete recree
  (etapes `preparer`, `entrainer`, `evaluer`, parametres `preparation` et `entrainement`,
  metrique `reports/metrics.json`). `dvc repro` redonne exactement F1 = 0.8636.
- **Planification cassee par SQLAlchemy 2.1** : le serveur Prefect demarrait, mais son
  service de planification echouait en boucle (`InvalidRequestError: Can't evaluate bulk
  DML statement`) et aucune execution du lundi n'etait creee (onglet Upcoming vide).
  Correction : `pip install "sqlalchemy[asyncio]>=2.0,<2.1"` (2.0.55), puis redemarrage
  de `prefect server start`. Les executions des 02/11, 09/11 et 16/11 a 06:00 sont apparues.
- **Flux Node-RED** : construits avec exactement les reglages de l'enonce, puis deployes par
  l'API d'administration de Node-RED (`POST /flows`), ce qui revient a cliquer sur Deploy.
  `nodered/flows.json` est l'export de tous les flux (`GET /flows`), au meme format que
  Menu > Export > all flows.
- **Fuseau** : le cron n'a pas de fuseau horaire ; Prefect l'interprete en UTC.

## Reponses aux questions

1. **Roles** : l'orchestrateur (Prefect) execute un traitement compose de taches, le
   planifie, le reessaie, garde l'historique et les journaux de chaque execution : il
   repond a "le traitement a-t-il bien tourne ?". L'outil low-code (Node-RED) relie des
   evenements a des actions (bouton -> API Prefect, minuterie -> appel du modele, erreur ->
   alerte), sans programmer : c'est la colle entre les systemes. La chaine CI se declenche
   a chaque modification du code et verifie qu'il est correct avant de l'integrer : elle
   valide le CODE, alors que Prefect execute les TRAITEMENTS sur les donnees.
2. **Echec a 6 h un lundi** : l'execution passe en Failed dans Prefect, mais personne ne
   regarde l'interface a 6 h. Il faut une notification active : une Automation Prefect
   ("flow run entre dans l'etat Failed" -> mail/Slack/webhook) ou un flux Node-RED qui
   interroge `POST /api/flow_runs/filter` (etat FAILED) ou recoit le webhook, puis alerte
   l'equipe et ecrit l'incident. L'equipe doit trouver : quelle tache a echoue (ici
   `valider` ou `rejouer_pipeline`), le message d'erreur, les journaux, les parametres et
   la version des donnees (`dvc.lock`), les metriques obtenues, et la confirmation que le
   modele en production n'a pas ete remplace.
3. **Reessais** : `rejouer_pipeline` peut echouer pour des causes transitoires (fichier
   verrouille, disque ou reseau momentanement indisponible, remote DVC injoignable) : un
   nouvel essai 10 s plus tard peut reussir. `valider` est deterministe : avec les memes
   metriques, un F1 de 0.2013 restera sous 0.82 a chaque essai. Le reessayer ne ferait que
   retarder l'echec, et un reessai qui finirait par passer masquerait un vrai probleme de
   qualite.
4. **Bouton accessible a tous** : risques = lancements en rafale qui saturent la machine,
   reentrainement sur des donnees en cours de modification, personne ne sait qui a lance
   quoi, l'API Prefect et l'editeur Node-RED sont sans authentification (n'importe qui sur
   le reseau peut modifier le flux ou appeler l'API), et un modele different peut etre
   produit sans revue. Protections : authentification sur l'editeur et l'API Node-RED
   (`adminAuth`, `httpNodeAuth`) et sur Prefect, ecoute sur 127.0.0.1 seulement, limite de
   concurrence de 1 sur le deploiement, anti-rebond / confirmation avant envoi, journal de
   qui a clique (tag ou parametre `declencheur`), et surtout la regle de qualite plus une
   validation humaine avant de deplacer l'alias `production` : le bouton entraine, il ne
   promeut pas.
5. **Incident "otherwise"** : en cas de panne, le noeud http request signale l'erreur au
   catch, mais transmet AUSSI le message a la suite, avec le texte de l'erreur dans
   `msg.payload`. `payload.predictions[0]` n'existe pas ; avec "otherwise", ce message
   tombait dans la branche "Transaction normale" : la panne etait affichee comme un cas
   normal. Avec "== 0", seul un vrai 0 est classe normal, un message inattendu ne sort par
   aucune branche et la panne est traitee par le catch. Lecon : une surveillance doit
   classer explicitement les cas connus, traiter "inconnu" comme une anomalie (fail-closed)
   et etre testee en provoquant la panne, pas seulement dans le cas nominal.
6. **Interface graphique contre fichier** : avantages = rapide, visuel, accessible a un
   profil metier, essai immediat (bouton inject, barre Debug). Risques = modifications sans
   relecture ni historique, Deploy direct en production, configuration cachee dans des
   fenetres, flux qui n'existe que dans `~/.node-red`. L'export JSON ne regle pas tout : il
   faut penser a exporter (sinon Git n'a pas la version active), le diff est peu lisible
   (ids, coordonnees x/y), les identifiants sont exclus de l'export, les chemins et l'id du
   deploiement Prefect sont codes en dur, et rien ne teste le flux automatiquement. Mieux :
   le mode Projects de Node-RED (Git integre) ou des variables d'environnement pour les
   URL, et un test de non-regression du flux.
7. **Autre declencheur** : l'arrivee de nouvelles donnees (nouveau `data/transactions.csv`
   : hash DVC different), une derive des donnees (distribution du montant ou de `nuit`
   qui s'eloigne de celle d'entrainement, test de Kolmogorov-Smirnov / PSI), ou une baisse
   de performance en production (taux de fraude predit anormal, F1 mesure sur les
   etiquettes confirmees par les analystes sous le seuil). Detection : un flux Node-RED ou
   une tache Prefect planifiee qui calcule ces indicateurs et appelle
   `create_flow_run` quand un seuil est franchi (ou une Automation Prefect sur evenement).
