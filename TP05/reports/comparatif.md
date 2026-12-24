# TP 5 - Tableau comparatif : reglage manuel, FLAML, Orange, KNIME

Jeu : `data/transactions.csv` (5 000 lignes, 11,4 % de fraudes), partage 75 % / 25 % stratifie,
F1 mesure sur le jeu de test (1 250 lignes, 142 fraudes).

## Resultats mesures sur ce poste

| Approche | Meilleur modele | F1 test | Temps passe | Code a ecrire | Trace laissee |
|---|---|---|---|---|---|
| Reference (`src/reference.py`) | Regression logistique | 0,7407 | immediat | ~15 lignes | sortie console |
| Reglage manuel (TP 1 a 3) | Foret aleatoire (meilleure execution du TP 3) | **0,8669** | le plus long (essais successifs) | scripts complets | MLflow (parametres, metriques, modele) |
| FLAML, budget 10 s | LightGBM | 0,8514 | 10 s | ~30 lignes (`src/automl.py`) | MLflow + `reports/flaml.log` |
| FLAML, budget 60 s | XGBoost | 0,8359 | 60 s | idem | idem |
| FLAML, budget 120 s | XGBoost | 0,8550 | 120 s | idem | idem |
| Orange, reglages par defaut | Gradient Boosting | 0,837 | manuel (clics) | aucun | le fichier `.ows` |
| Orange, apres amelioration | Gradient Boosting (kNN normalise 0,785 ; foret 100 arbres 0,829) | 0,837 | manuel (clics) | aucun | `.ows` + `fraude-gb.pkcls` |
| KNIME, 3 modeles + composant AutoML | workflow `tp5-fraude.knwf` (dossier `knime/`) | valeurs des Scorers non recopiees ici (voir note) | manuel (clics) | aucun | le fichier `.knwf` |

Detail Orange (rejoue sans interface avec le Python d'Orange, sortie dans `tp5_orange_rejoue.log`) :

| Modele | F1 par defaut | F1 apres amelioration |
|---|---|---|
| Regression logistique | 0,779 | 0,779 |
| kNN | 0,478 | 0,785 (avec normalisation) |
| Arbre | 0,739 | 0,739 |
| Foret aleatoire | 0,801 (10 arbres) | 0,829 (100 arbres) |
| Gradient Boosting | 0,837 | 0,837 |

Matrice de confusion du Gradient Boosting (Orange) : 1 093 vrais negatifs, 15 fausses alertes,
29 fraudes manquees, 113 fraudes detectees (identique a l'enonce).

## Ecarts avec l'enonce

- L'enonce annonce 0,8636 pour FLAML. Sur ce poste : 0,8514 (10 s), 0,8359 (60 s), 0,8550 (120 s).
  La recherche de FLAML est bornee par le temps : le nombre d'essais depend de la vitesse et de la
  charge de la machine, donc le resultat n'est pas le meme d'un poste a l'autre. On voit aussi que
  plus de budget ne donne pas forcement un meilleur F1 de test (60 s < 10 s) : FLAML optimise la
  perte de validation, pas le F1 du jeu de test.
- KNIME : le workflow a ete construit et exporte (fichiers dans `knime/`), mais les valeurs des
  trois Scorers et du composant AutoML n'ont pas ete relevees dans un fichier ; elles ne sont donc
  pas recopiees dans ce tableau plutot que d'etre inventees. Elles se relisent en ouvrant le
  workflow dans KNIME (noeuds Scorer).

## Lecture

- Meilleur score : le reglage manuel (0,8669), mais c'est aussi l'approche la plus longue.
- Meilleur rapport resultat / effort : FLAML (0,85 en 10 s, 30 lignes de code, tout est journalise).
- Orange et KNIME arrivent a 0,84 environ sans ecrire de code : ideal pour explorer et montrer,
  mais le workflow est un fichier binaire/XML difficile a comparer dans Git et rien n'est prevu
  pour servir le modele (pas d'API, pas de registre).
