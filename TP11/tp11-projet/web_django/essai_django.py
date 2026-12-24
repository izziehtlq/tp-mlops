"""Joue les tests de l'etape 9 sur le site Django (port 8001) et affiche le message obtenu.
Usage : python web_django/essai_django.py [cas...]"""
import re, sys
import requests

URL = "http://127.0.0.1:8001/"
CAS = {"benali": ("Benali", dict(montant="1800", anciennete="30", freq_24h="4", nuit="on")),
       "moins5": ("montant -5 (serveur)", dict(montant="-5", anciennete="30", freq_24h="4", nuit="on")),
       "normal": ("250, 84, 1, jour", dict(montant="250", anciennete="84", freq_24h="1")),
       "gros": ("12000, 2, 15, nuit", dict(montant="12000", anciennete="2", freq_24h="15", nuit="on"))}
s = requests.Session()
for cle in sys.argv[1:] or CAS:
    nom, donnees = CAS[cle]
    jeton = re.search(r'name="csrfmiddlewaretoken" value="(.+?)"', s.get(URL).text).group(1)
    html = s.post(URL, data={**donnees, "csrfmiddlewaretoken": jeton}).text
    m = re.search(r'<div class="(?:ok|alerte)">(.*?)</div>', html, re.S) or \
        re.search(r'<ul class="errorlist"[^>]*>(.*?)</ul>', html, re.S)
    print(f"{nom:22s}: {' '.join(re.sub('<[^>]+>', ' ', m.group(1)).split())}")
