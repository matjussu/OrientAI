"""Mesure de la conception des lots 1 et 2 (ordre 2026-10-07-1611), lecture seule, base c44cb994d85e.
Lit l'état des lieux de Jarvis : ~/projets/_orientai-ref/couverture-2026-10-07/out/c1_out.json (filières des fiches).
    PYTHONPATH=. unshare -rn python docs/couverture/mesures/sonde_for_onisep.py"""
import re, collections
from src.collect.graphe_metiers import Sources
from src.collect.insertion import norme_libelle
s = Sources.charger()
par_for = collections.defaultdict(list)
for x in s.fiches:
    for fo in x["formations_min_requise"]:
        par_for[fo["id"]].append(x["nom_metier"])
CLES = {"D.E Infirmier": ["infirmier"], "DTS Imagerie": ["imagerie medicale", "radiologie therapeutique"],
        "Ergothérapeute": ["ergotherap"], "manipulateur": ["manipulateur"], "Orthophoniste": ["orthophon"],
        "Psychomotricien": ["psychomotric"], "Orthoptiste": ["orthopt"], "Pédicure": ["pedicure"],
        "Audioprothésiste": ["audioprothes"], "Technicien de Laboratoire": ["technicien de laboratoire medical", "laboratoire medical"],
        "BTS Diététique": ["dietetique"], "BTS Biologie médicale": ["biologie medicale", "analyses de biologie"],
        "BTS Opticien": ["opticien"], "BTS Prothésiste dentaire": ["prothesiste dentaire"],
        "licence Informatique": ["licence mention informatique"], "master Informatique": ["master mention informatique"]}
def n(t): return " ".join(norme_libelle(t).lower().split())
for k, mots in CLES.items():
    cands = [(fo, lib) for fo, lib in s.for_libelle.items() if any(m in n(lib) for m in mots)]
    print(f"== {k}")
    for fo, lib in sorted(cands, key=lambda x: -len(par_for.get(x[0], [])))[:8]:
        print(f"   {fo:10s} {len(par_for.get(fo, [])):3d} métiers | {lib[:110]} | {sorted(par_for.get(fo, []))[:6]}")
