"""Envoie le formulaire aux deux versions du site Flask et affiche le message obtenu.
Usage (depuis tp11-projet) : python web_flask/essai_flask.py"""
import importlib, re, sys
sys.path.insert(0, "web_flask")
BENALI = {"montant": "1800", "anciennete": "30", "freq_24h": "4", "nuit": "1"}
for nom in ["app_v1", "app"]:
    client = importlib.import_module(nom).app.test_client()
    print("---", "version 1 (app_v1.py)" if nom == "app_v1" else "version 2 (app.py)")
    for cas, montant in [("Benali", "1800"), ("montant -5", "-5"), ("montant abc", "abc")]:
        html = client.post("/", data={**BENALI, "montant": montant}).get_data(as_text=True)
        msg = re.search(r'<div class="(?:ok|alerte)">(.*?)</div>', html, re.S).group(1)
        print(f"{cas:12s}: {' '.join(msg.split())}")
