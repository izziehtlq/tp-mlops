import joblib, numpy as np, pandas as pd
from sklearn.metrics import confusion_matrix
COUT_FN, COUT_FP = 1000, 50          # fraude manquee / fausse alerte, en MAD
te = pd.read_csv('data/prepare/test.csv')
m = joblib.load('models/model.pkl')
proba = m.predict_proba(te.drop(columns='fraude'))[:, 1]    # probabilite de fraude
def cout(seuil):
    tn, fp, fn, tp = confusion_matrix(te['fraude'], (proba >= seuil).astype(int)).ravel()
    return int(COUT_FN * fn + COUT_FP * fp), int(fn), int(fp)
print('seuil 0.50 :', cout(0.50))
seuils = np.round(np.arange(0.05, 0.951, 0.01), 2)           # 0.05, 0.06, ..., 0.95
couts = [cout(s) for s in seuils]
i = int(np.argmin([c[0] for c in couts]))                    # seuil de cout minimal
total, fn, fp = couts[i]
print(f'meilleur seuil : {seuils[i]:.2f} -> cout {total} MAD '
      f'({fn} fraudes manquees, {fp} fausses alertes)')
print(f'economie : {cout(0.50)[0] - total} MAD par rapport au seuil 0.50')
