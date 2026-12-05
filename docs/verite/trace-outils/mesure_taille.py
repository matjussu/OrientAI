"""Taille et temps de la trace des outils (B844) sur un tour large rejoué hors ligne : 9 appels réels d'outils sur la
base servie (aucun modèle, aucun réseau), mis dans la forme de `trace["outils"]` (`src/v2/pipeline.py`), puis passés à
`src/api/trace_outils.appels_outils`. Usage, depuis la racine du dépôt :
    PYTHONPATH=. .venv/bin/python docs/verite/trace-outils/mesure_taille.py [chemin de la base]"""
import json
import sys
import time
from pathlib import Path

from src.api import trace_outils
from src.v2.outils import Outils

BASE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "projets/clairiere/moteur/data/processed/base_etape_c.sqlite"
# Tour type de Léa (séance du 01/12, 20:20:29 à 20:27:04) : recherche large de MPSI en Île-de-France, lectures, suites.
APPELS = [
    ("chercher_formations", {"types": ["cpge"], "filieres": ["MPSI"], "regions": ["Île-de-France"], "limite": 40}),
    ("chercher_formations", {"types": ["cpge"], "intitule_contient": "MPSI", "pres_de": {"commune": "Versailles", "rayon_km": 30}}),
    ("trouver_formation", {"texte": "prépa MPSI au lycée Hoche de Versailles"}),
    ("lire_fiche", {"ids": ["psup:8974", "psup:8964", "psup:11783"], "detail": True}),
    ("lire_fiche", {"id": "psup:8275", "detail": True}),
    ("suites", {"id": "psup:8974"}),
    ("comparer", {"ids": ["psup:8974", "psup:8964"]}),
    ("chercher_masters", {"mention_contient": "informatique", "regions_academiques": ["Île-de-France"]}),
    ("chercher_connaissance", {"question": "Comment se passe l'admission en prépa MPSI ?"}),
]


def lieux_pire_cas() -> dict:
    """Ordre 2026-12-03-1055 : ce que les lieux en clair ajoutent, au plus, à un appel. Un `chercher_formations` aux
    bornes de la trace (`LIEUX_MAX` valeurs de `LIEU_MAX` caractères dans chacune de ses trois listes de lieux, et
    `pres_de` à `LIEU_MAX`), contre le même appel sans lieux ; calculé, pas observé."""
    long = "x" * trace_outils.LIEU_MAX
    liste = [long] * trace_outils.LIEUX_MAX
    avec = {"types": ["bts"], "communes": liste, "departements": liste, "regions": liste,
            "pres_de": {"commune": long, "departement": "xxx", "rayon_km": 300}}
    sans = {"types": ["bts"]}
    taille = lambda a: len(json.dumps(trace_outils.arguments("chercher_formations", a), ensure_ascii=False).encode("utf-8"))
    return {"octets_par_appel": taille(avec) - taille(sans), "appels_executes_max": 11,
            "octets_par_tour": 11 * (taille(avec) - taille(sans))}


def main():
    o = Outils(chemin_base=BASE, conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True); o.activer_lot_v2(); o.activer_memoire(); o.activer_licence_pro(); o.activer_perimetre()
    outils = []
    for nom, args in APPELS:
        t0 = time.time()
        res = o.executer(nom, json.dumps(args))
        outils.append({"nom": nom, "arguments": args, "execute": True, "ids_rendus": res.ids, "valeurs": res.valeurs,
                       "meta": res.meta, "texte": res.texte, "erreur": res.erreur, "secondes": round(time.time() - t0, 3)})
    trace = {"outils": outils}
    t0 = time.perf_counter()
    for _ in range(100):
        detail = trace_outils.appels_outils(trace)
    duree_ms = (time.perf_counter() - t0) * 1000 / 100
    ligne = json.dumps({"outils_detail": detail}, ensure_ascii=False)
    print(json.dumps({"base": str(BASE), "appels": len(detail), "octets_outils_detail": len(ligne.encode("utf-8")),
                      "ms_par_tour": round(duree_ms, 3), "ids_par_appel": [a["n_ids"] for a in detail],
                      "car_sortie_par_appel": [a["car"] for a in detail],
                      "erreurs": [a["erreur"] for a in detail], "lieux_pire_cas": lieux_pire_cas()},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
