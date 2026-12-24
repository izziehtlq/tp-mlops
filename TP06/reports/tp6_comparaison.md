# TP 6 - Comparaison H2O AutoML / FLAML / reglage manuel

| Critere              | Manuel (TP 3) | H2O AutoML           | FLAML         |
|----------------------|---------------|----------------------|---------------|
| F1 sur le jeu test   | 0.8636        | 0.8613               | 0.8359        |
| Modele retenu        | foret 300     | Stacked Ensemble     | LightGBM      |
| Latence mediane      | non mesuree   | 79 a 87 ms (a chaud) | 10.7 ms       |
| (HTTP, 50 appels)    | en HTTP       | 289 ms (a froid)     |               |
| Latence p95          | -             | 115 a 342 ms         | 12.5 a 13.3 ms|
| Taille du modele     | 7.8 Mo        | 5.2 Mo               | 43 Ko         |
| Dependances en prod  | Python        | Python + Java 17     | Python        |
|                      |               | + serveur H2O actif  |               |
| Explicabilite        | moyenne       | faible (ensemble de  | bonne (un     |
|                      | (300 arbres,  | 10 modeles + meta-   | seul modele,  |
|                      | importances)  | modele GLM)          | importances)  |

Mesures prises le 30/10/2026 sur ce poste (16 coeurs, Windows 11, H2O-3 3.46.0.12,
Java 17.0.20, MLflow 3.16.1, FLAML 2.7.0). Logs bruts : `reports/tp6_logs/`.

## Commentaires

- **H2O** : projet `AutoML_1_20261030_101231`, 12 modeles (10 + 2 ensembles), validation
  croisee 5 plis, graine 42. Sous Windows, H2O desactive XGBoost ("XGBoost is not
  available; skipping it") : le classement contient donc des GBM a la place des XGBoost de
  l'enonce, et le F1 (0.8613) differe de celui de l'enonce (0.8464). Meilleur modele simple :
  `GBM_1` (AUC CV 0.9856). Ordre des variables : montant, freq_24h, anciennete, nuit.
- **Matrices de GBM_1** : TRAINING = 410 fraudes reconnues sur 434, 50 fausses alertes sur
  3 316 ; CROSS VALIDATION = 357/434 et 78 fausses alertes. La matrice d'apprentissage est
  la plus optimiste car le modele a deja vu ces lignes ; la validation croisee mesure des
  lignes non vues, elle est la seule a refleter la production.
- **FLAML** : LightGBM, F1 = 0.8359, identique a l'enonce (reproductible).
- **Latence** : FLAML est environ 8 fois plus rapide que H2O a chaud sur ce poste (et
  environ 27 fois apres un redemarrage d'H2O). L'enonce annonce x50 sur un poste plus lent :
  l'ordre de grandeur va dans le meme sens.
- **Panne (etape 7)** : apres redemarrage d'H2O, le port 8100 renvoie un code 400 :
  `H2OKeyNotFoundArgumentException: Object 'StackedEnsemble_AllModels_1_AutoML_1_20261030_101231'
  not found in function: predict for argument: model`. Il a fallu relancer `mlflow models serve`.
  Avec H2O arrete, FLAML (8101) repond toujours 200 en 16.7 ms.

## Reponses aux questions

1. **Stacked Ensemble** : un meta-modele (ici un GLM) qui combine les predictions de tous les
   modeles de base. Il gagne quelques milliemes d'AUC, mais pour expliquer a un client
   pourquoi sa carte a ete bloquee il faut remonter dans une dizaine de modeles puis dans le
   poids que le meta-modele leur donne : l'explication est beaucoup plus difficile qu'avec un
   seul modele boosting ou une foret.
2. **max_models, seed, sans Deep Learning** : pour que deux executions donnent exactement le
   meme classement (reproductibilite, audit). Avec `max_runtime_secs=60`, le nombre de modeles
   entraines depend de la vitesse et de la charge de la machine : deux executions donnent deux
   classements et deux scores differents. Deep Learning est exclu car il est multi-thread non
   deterministe par defaut.
3. **Ecart de latence** : chaque appel H2O traverse MLflow -> client Python h2o -> conversion
   en H2OFrame -> requete REST vers la JVM -> prediction de 10 modeles + meta-modele ->
   reconversion en pandas. FLAML appelle directement un LightGBM en memoire dans le meme
   processus Python. Pour autoriser un paiement en temps reel (budget de quelques dizaines de
   ms), on choisit FLAML/LightGBM.
4. **"Object ... not found"** : le service MLflow ne contient pas le modele, il ne fait que
   le referencer dans la memoire d'un serveur H2O externe. C'est une dependance a etat : si
   H2O redemarre, le service est vivant mais inutilisable. Detection (TP 7) : un test de sante
   qui envoie une vraie prediction (pas seulement `/ping`) a intervalle regulier ou dans le
   pipeline CI, et alerte/redemarre si le code n'est pas 200.
5. **Choix pour la production** : le modele manuel a le meilleur F1, mais l'ecart avec FLAML
   est faible. Criteres : latence, taille (43 Ko contre 7.8 Mo), dependances (Python seul),
   robustesse aux redemarrages, explicabilite, cout de reentrainement. Je deploierais le
   LightGBM FLAML (ou la foret manuelle si quelques points de F1 valent le surcout), jamais
   l'ensemble H2O pour du temps reel.
6. **Reconstruire le modele H2O dans deux ans** : le script `src/h2o_automl.py`, les donnees
   versionnees (DVC, `data/transactions.csv.dvc`), le decoupage (`random_state=42`), la graine
   AutoML (42), `max_models=10`, la liste des algos exclus, la version exacte d'H2O
   (3.46.0.12), de Java (17.0.20) et du systeme (sous Windows XGBoost est absent, sous Linux il
   serait present et le classement changerait), ainsi que le binaire du modele dans MLflow.
