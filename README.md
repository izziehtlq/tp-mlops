# TP MLOps - Deploiement d'applications intelligentes

Etudiant : LIQ Hatim

Un dossier par TP. Dans chaque dossier :

- `enonce_TPxx.pdf` : l'enonce ;
- `reponses_TPxx.txt` : les reponses aux questions du compte rendu ;
- le code (`src/`, projets), les sorties brutes (`logs/`), les captures (`captures/`) et,
  quand il existe, le compte rendu complet (`compte_rendu/`).

| Dossier | Sujet |
|---|---|
| [TP01](TP01) | Decouverte de la boite a outils MLOps (Git, MLflow, DVC) |
| [TP02](TP02) | Pipeline MLOps simple (preparer, entrainer, evaluer, valider) |
| [TP03](TP03) | Enregistrer modeles et artefacts dans MLflow (registre, alias, service HTTP) |
| [TP04](TP04) | Versionner les donnees avec DVC (pipeline `dvc.yaml`, experimentations) |
| [TP05](TP05) | AutoML et low-code (FLAML, Orange, KNIME) |
| [TP06](TP06) | Creer et deployer un modele AutoML (H2O, FLAML) |
| [TP07](TP07) | Automatiser les workflows (Prefect, Node-RED) |
| [TP08](TP08) | Techniques XAI (SHAP, LIME, contrefactuels, equite, fiche modele) |
| [TP09](TP09) | Conteneurs et Kubernetes (Docker, kind) |
| [TP10](TP10) | Deployer et securiser une API REST (FastAPI) |
| [TP11](TP11) | Applications web (Flask, Django) et mobile (React Native) autour de l'API |

Ne sont volontairement pas dans le depot : les fichiers `.env`, les certificats, les bases
SQLite, `node_modules`, les modeles serialises (`*.pkl`), la base et les artefacts MLflow,
et les tres gros journaux de serveur. Les modeles se regenerent avec les scripts fournis.
