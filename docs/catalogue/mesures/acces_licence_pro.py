"""Test d'accès de la licence pro à part entière (docs/catalogue/CONCEPTION-licence-pro-moteur.md, section 3), hors ligne.

Usage : PYTHONPATH=. python docs/catalogue/mesures/acces_licence_pro.py <base>   (ORIENTIA_SABOTAGE_V2=<levier> pour falsifier)
"""
import sys, os, json
from pathlib import Path
from src.v2.outils import Outils
o = Outils(chemin_base=Path(sys.argv[1]), conversation=True, fil=True, l4=True)
o.activer_metiers(v06=True); o.activer_lot_v2(); o.activer_perimetre(); o.activer_licence_pro()
def ch(a): return o.executer("chercher_formations", a)
r = {}
t = ch({"types": ["licence"], "communes": ["Brive-la-Gaillarde"]}).texte
r["licence a Brive : licences pro"] = t.count("Licence professionnelle")
t = ch({"types": ["licence_pro"], "communes": ["Brive-la-Gaillarde"]}).texte
r["licence_pro a Brive : licences pro"] = t.count("Licence professionnelle"); r["  en-tete SISE"] = "SISE" in t; r["  site de l'universite"] = "site de l'université" in t
t = ch({"types": ["licence_pro"], "communes": ["Lyon"], "apprentissage": True}).texte
r["licence_pro alternance Lyon : section non renseignee"] = "pas renseignée par la source" in t
t = o.executer("trouver_formation", {"texte": "LP métiers du notariat Brive"}).texte
r["trouver LP notariat : en tete"] = t.split("\n")[1][:80] if "\n" in t else t[:80]
t = ch({"types": ["licence_pro"], "intitule_contient": "administration et sécurité des systèmes et des réseaux"}).texte
r["apres BTS SIO : licences pro de la poursuite"] = t.count("Licence professionnelle")
print(json.dumps(r, ensure_ascii=False, indent=1))
