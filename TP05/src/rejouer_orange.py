"""Rejoue sans interface le workflow Orange du TP 5 (workflows/fraude-tp5.ows) :
File (fraude = cible categorielle) -> Data Sampler 75 % replicable stratifie -> Test and Score (test on test data)."""
import sys
import Orange
from Orange.data import Table, Domain, DiscreteVariable, ContinuousVariable
from Orange.widgets.data.owdatasampler import SampleRandomN
from Orange.evaluation import TestOnTestData, AUC, CA, F1, Precision, Recall
from Orange.classification import LogisticRegressionLearner, KNNLearner, TreeLearner, RandomForestLearner
from Orange.modelling import GBLearner
from Orange.preprocess import Normalize
import numpy as np, pandas as pd
df = pd.read_csv(sys.argv[1])
dom = Domain([ContinuousVariable('montant'), ContinuousVariable('anciennete'), ContinuousVariable('freq_24h'),
              DiscreteVariable('nuit', values=('0', '1'))], DiscreteVariable('fraude', values=('0', '1')))
data = Table.from_numpy(dom, df[['montant', 'anciennete', 'freq_24h', 'nuit']].values.astype(float), df['fraude'].values.astype(float))
n = int(np.ceil(0.75 * len(data)))
reste, ech = SampleRandomN(n, stratified=True, replace=False, random_state=42)(data)
train, test = data[ech], data[reste]
print('Orange', Orange.__version__, '| apprentissage', len(train), '| test', len(test), '| fraudes test', int(test.Y.sum()))
def tableau(titre, learners):
    res = TestOnTestData(store_data=True)(train, test, learners)
    print(titre); print(f"{'Model':20s} AUC    CA     F1     Prec   Recall")
    for l, a, c, f, p, r in zip(learners, AUC(res, target=1), CA(res), F1(res, target=1), Precision(res, target=1), Recall(res, target=1)):
        print(f"{l.name:20s} {a:.3f}  {c:.3f}  {f:.3f}  {p:.3f}  {r:.3f}")
    return res
lr, knn, tree = LogisticRegressionLearner(), KNNLearner(), TreeLearner()
rf10 = RandomForestLearner(n_estimators=10, random_state=0); gb = GBLearner()
for l, nm in [(lr, 'Logistic Regression'), (knn, 'kNN'), (tree, 'Tree'), (rf10, 'Random Forest'), (gb, 'Gradient Boosting')]: l.name = nm
tableau('--- etape 5 : reglages par defaut', [lr, knn, tree, rf10, gb])
knn2 = KNNLearner(preprocessors=[Normalize(norm_type=Normalize.NormalizeBySD)]); knn2.name = 'kNN'
rf100 = RandomForestLearner(n_estimators=100, random_state=0); rf100.name = 'Random Forest'
res = tableau('--- etape 6 : kNN normalise, foret de 100 arbres', [lr, knn2, tree, rf100, gb])
from sklearn.metrics import confusion_matrix
print('matrice de confusion du Gradient Boosting (lignes = reel 0/1, colonnes = predit 0/1) :')
print(confusion_matrix(res.actual, res.predicted[4]))
