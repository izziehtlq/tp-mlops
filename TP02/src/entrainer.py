import yaml, pandas as pd, joblib, numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import FunctionTransformer, StandardScaler
p = yaml.safe_load(open('params.yaml'))['entrainement']
tr = pd.read_csv('data/prepare/train.csv')                # entree : sortie de l'etape 1
X, y = tr.drop(columns='fraude'), tr['fraude']
if p.get('modele', 'rf') == 'logreg_log':                 # defi 1 : la fraude depend de log10(montant)
    log_montant = ColumnTransformer([('log', FunctionTransformer(np.log10), ['montant'])],
                                    remainder='passthrough')
    m = make_pipeline(log_montant, StandardScaler(),
                      LogisticRegression(C=p['C'], max_iter=1000)).fit(X, y)
else:                                                     # modele de base des TP 1 et 2
    m = RandomForestClassifier(n_estimators=p['n_estimators'],
                               max_depth=p['max_depth'], random_state=42).fit(X, y)
joblib.dump(m, 'models/model.pkl')                        # sortie : l'artefact modele
print('entrainement : modele ecrit dans models/model.pkl')
