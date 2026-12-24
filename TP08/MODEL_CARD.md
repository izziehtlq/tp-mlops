# Fiche modele - detection-fraude (foret du TP 3)
## Usage prevu
Signaler une transaction pour verification humaine. Le client recoit une raison et un contrefactuel.
## Usages exclus
Blocage definitif sans revue humaine (loi 09-08, art. 11). Octroi de credit.
## Donnees
transactions.csv, 5 000 lignes, 11,4 % de fraudes, version DVC du TP 4 (tag v1, md5 cf9f6f86...).
## Performances (test, 1 250 transactions)
F1 0.8636 - precision 0.8769 - rappel 0.8507.
## Explicabilite
SHAP (TreeExplainer) par decision ; graphiques globaux journalises dans MLflow.
Variables les plus influentes : montant, puis anciennete, nuit, freq_24h.
## Equite (groupe A/B fictif du TP)
Fausses alertes : A 1,08 % ; B 2,13 %. Variable proxy identifiee : anciennete.
## Alternatives interpretables mesurees
Logistique + log(montant) : F1 0.8593. EBM : F1 0.8538.
## Limites connues
- Donnees synthetiques (5 000 lignes, une seule regle de generation) : aucune garantie sur des transactions reelles.
- Quatre variables seulement ; ni commercant, ni pays, ni appareil : le modele ne voit pas les fraudes qui ne passent
  pas par montant / nuit / frequence / anciennete.
- Seuil de decision fixe a 0,5, non optimise sur le cout (une fraude manquee coute bien plus qu'une fausse alerte).
- 15 % des fraudes du test sont manquees (rappel 0.8507).
- Les clients recents (anciennete faible) recoivent deux fois plus de fausses alertes : anciennete agit comme proxy du groupe B.
- Sensible a l'echelle du montant : un jeu ou les montants changent (inflation, jeu v2 = +30 %) deplace les seuils appris ;
  il faut reentrainer et surveiller la derive.
- Les explications LIME ne sont stables que pour montant et nuit ; on ne communique pas les autres au client.
- Aucune evaluation dans le temps (pas de date dans les donnees) : la derive de concept n'est pas mesuree.
## Revue
Auteurs : binome du TP 8 - revue prevue dans 6 mois.
