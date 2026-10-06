"""Effet des relevés de C4 et C5 sur ce que l'élève lit, avant et après le lot v0.5 (contrat Métiers, 14.3 points 1, 2
et 4 ; ajout de Jarvis du 06/10). Lecture seule, aucun appel au modèle, aucun réseau.

Le même script tourne sur deux codes : celui de `main` (exporté hors de l'arbre de travail, `git archive 97413b24 src`)
et le code candidat. Le code est celui du premier `src` du chemin d'import :

    PYTHONPATH=<export de main> python docs/metiers/mesures/effet_c5_v05.py --sortie avant.json
    PYTHONPATH=. python docs/metiers/mesures/effet_c5_v05.py --sortie apres.json
    python docs/metiers/mesures/effet_c5_v05.py --comparer avant.json apres.json

Corpus :
- bancs métiers du 05/10 (`results/demo/2026-10-05-metiers*`) et les 3 témoins de prod (`tests/fixtures/metiers_v05/`) :
  l'état de conversation est reconstruit en rejouant, avec le code mesuré, les appels archivés (`fil.appels`) de la
  conversation jusqu'au tour lu ;
- réponses historiques distinctes de `results/` hors bancs métiers : aucun appel rejoué (état vide), comme une réponse
  qui n'a pas appelé l'outil.
Pour chaque réponse : relevés de C4 et C5 qui déclencheraient une réécriture, phrases que le nettoyage retirerait pour
C4 et C5 (et elles seules), et si la réponse n'aurait plus aucune phrase (`REPONSE_VIDE`). Limite : le nettoyage
s'applique au 2e brouillon, non archivé ; on le mesure sur la réponse finale, c'est sa borne haute.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
BASE = os.environ.get("METIERS_BASE", str(RACINE / "data/processed/base_etape_c.sqlite"))
# Relevés dont la phrase est retirée après la réécriture (contrat Métiers 6.5, 14.2 ; pipeline.RETIRES_C5 et C4).
RETIRES = ("suites_non_adossees", "metiers_non_adosses", "formulations_interdites", "fausses_absences",
           "attribution_fautive", "couples_non_rendus", "niveaux_faux", "voie_hors_discipline", "exhaustivite",
           "temps_eleve")
CLES = ("suites_non_adossees", "metiers_non_adosses", "formulations_interdites", "fausses_absences", "sans_attribution",
        "sans_sens", "attribution_fautive", "couples_non_rendus", "niveaux_faux", "voie_hors_discipline", "exhaustivite",
        "temps_eleve")


def _texte(evenements: list[dict]) -> str:
    return "".join(e.get("content", "") for e in evenements if isinstance(e, dict) and e.get("type") == "token")


def _retirees(evenements: list[dict]) -> list[str]:
    done = next((e for e in evenements if isinstance(e, dict) and e.get("type") == "done"), {})
    return list((done.get("fil") or {}).get("phrases_retirees") or [])


def _appels(evenements: list[dict]) -> list[tuple[str, dict]]:
    done = next((e for e in evenements if isinstance(e, dict) and e.get("type") == "done"), {})
    return [(a["nom"], a.get("arguments") or {}) for a in (done.get("fil") or {}).get("appels", []) if not a.get("erreur")]


def corpus_bancs() -> list[dict]:
    """Conversations des bancs métiers du 05/10 et des témoins de prod : [{id, tours: [{texte, appels}]}]."""
    out = []
    for f in sorted(glob.glob(str(RACINE / "results/demo/2026-10-05-metiers*/reponse*.json"))):
        d = json.loads(Path(f).read_text(encoding="utf-8"))
        rel = str(Path(f).relative_to(RACINE))
        if "conversations" in d:
            for c in d["conversations"]:
                out.append({"id": f"{rel}:{c['id']}", "tours": [{"texte": _texte(t["evenements"]),
                                                               "appels": _appels(t["evenements"]),
                                                               "retirees_0510": _retirees(t["evenements"])}
                                                              for t in c["tours"] if t.get("evenements")]})
        elif "evenements" in d:
            out.append({"id": rel, "tours": [{"texte": _texte(d["evenements"]), "appels": _appels(d["evenements"])}]})
    temoins = json.loads((RACINE / "tests/fixtures/metiers_v05/temoins_prod_2026-10-05.json").read_text(encoding="utf-8"))
    for k, t in temoins["temoins"].items():
        out.append({"id": f"prod:{k}", "tours": [{"texte": t["reponse"],
                                                  "appels": [(a["nom"], a["arguments"]) for a in t["appels"]
                                                             if not a.get("erreur")]}]})
    return out


def _textes(obj):
    if isinstance(obj, dict):
        ev = obj.get("evenements")
        if isinstance(ev, list) and any(isinstance(e, dict) and e.get("type") == "token" for e in ev):
            yield _texte(ev)
            return
        if isinstance(obj.get("reponse"), str):
            yield obj["reponse"]
            return
        for v in obj.values():
            yield from _textes(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _textes(v)


def corpus_historique() -> list[str]:
    """Réponses distinctes de `results/` hors bancs métiers (même corpus que repro_fp2.py de l'audit C : 1 006)."""
    vus, out = set(), []
    for f in sorted(glob.glob(str(RACINE / "results/**/*.json"), recursive=True)):
        if "metiers" in str(Path(f).relative_to(RACINE)):     # le dossier de travail peut porter « metiers »
            continue
        try:
            d = json.loads(Path(f).read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError):
            continue
        for t in _textes(d):
            if t and t not in vus:
                vus.add(t)
                out.append(t)
    return out


def _noter(nom, res, etat):
    """`noter_resultat` du code mesuré ; le code de main n'en a pas : ses lignes de `_boucle` (pipeline.py:372-383)."""
    from src.v2 import pipeline as pl
    if hasattr(pl, "noter_resultat"):
        return pl.noter_resultat(nom, res, etat, True, True)
    etat.valeurs += res.valeurs
    etat.ids_rendus += [i for i in res.ids if i not in etat.ids_rendus]
    if nom == "metiers" and not res.erreur:
        etat.metiers_rendus += [m for m in res.meta.get("metiers_ids", []) if m not in etat.metiers_rendus]
        etat.metiers_attribution.update(res.meta.get("attributions", {}))
        etat.metiers_sens += [x for x in res.meta.get("sens", []) if x not in etat.metiers_sens]
        for m, srcs in res.meta.get("sources_metiers", {}).items():
            etat.metiers_sources[m] = sorted(set(etat.metiers_sources.get(m, [])) | set(srcs))
        etat.metiers_minimale += [m for m in res.meta.get("minimale", []) if m not in etat.metiers_minimale]
    if nom == "suites" and not res.erreur:
        etat.mentions_suites += [m for m in res.meta.get("mentions_master", []) if m not in etat.mentions_suites]


def mesurer() -> dict:
    from src.v2 import verificateur as vf
    from src.v2.outils import Outils
    from src.v2.pipeline import EtatConversation, Pipeline

    class Filtre:
        def classify(self, *a, **k):
            raise AssertionError("non appelé")

    outils = Outils(chemin_base=BASE, conversation=True, fil=True)
    outils.activer_metiers()
    p = Pipeline(client=None, outils=outils, classifieur=Filtre(), connaissance=False, conversation=True, fil=True,
                 metiers=True)

    def lire(texte: str, etat) -> dict:
        trace = {"outils": [], "verifications": [], "phrases_retirees": []}
        if hasattr(p, "_substituer_r2"):           # candidat : table R2 appliquée avant les contrôles, comme le pipeline
            texte = p._substituer_r2(texte, etat, trace)
        v = p._controler(texte, etat, [], trace)
        declenche = sorted(k for k in CLES if v.get(k))
        # Phrases que le nettoyage retirerait pour C4 et C5, et elles seules : `retirer_phrases` retire aussi les
        # chiffres non adossés, or l'état d'une réponse historique est vide (aucun appel rejoué) et tous ses chiffres le
        # seraient (constaté au premier passage : « 710 places, taux d'accès 29 % »).
        a_retirer = vf.phrases_a_retirer_suites(v.get("suites_non_adossees", [])) | vf.phrases_a_retirer_metiers(
            [x for k in RETIRES if k != "suites_non_adossees" for x in v.get(k, [])])
        retirees = [ph for ph in vf._phrases(texte) if ph in a_retirer]
        reste = [ph for ph in vf._phrases(texte) if ph not in a_retirer]
        return {"declenche": declenche, "retirees": retirees, "vide": not reste,
                "releves": {k: [x.get("phrase") or x.get("mention") or x.get("metier") for x in v[k]]
                            for k in declenche}}

    bancs = []
    for c in corpus_bancs():
        etat = EtatConversation()
        for i, t in enumerate(c["tours"]):
            for nom, args in t["appels"]:
                try:
                    _noter(nom, outils.executer(nom, json.dumps(args), etat), etat)
                except Exception as e:                       # un outil que ce rejeu ne sait pas jouer : dit, pas caché
                    t.setdefault("non_rejoues", []).append(f"{nom}: {type(e).__name__}")
            # G2 (14.3, point 2) : les phrases que C4 et C5 ont retirées le 05/10 (archivées), relues seules par le code
            # mesuré : C4 les relèverait-il encore ?
            c4 = {ph: bool(p._controler(ph, etat, [], {"outils": [], "verifications": []}).get("suites_non_adossees"))
                  for ph in t.get("retirees_0510", [])}
            bancs.append({"id": f"{c['id']}.{i + 1}", **lire(t["texte"], etat),
                          "non_rejoues": t.get("non_rejoues", []), "c4_sur_retirees_0510": c4})
    historique = [{"n": i, **lire(t, EtatConversation())} for i, t in enumerate(corpus_historique())]
    return {"code": str(Path(sys.modules["src.v2"].__file__).parent), "bancs": bancs, "historique": historique}


def resume(m: dict) -> dict:
    out = {}
    for k in ("bancs", "historique"):
        xs = m[k]
        out[k] = {"reponses": len(xs), "reecriture": sum(bool(x["declenche"]) for x in xs),
                  "perdent_une_phrase": sum(bool(x["retirees"]) for x in xs), "reponse_vide": sum(x["vide"] for x in xs),
                  "phrases_retirees": sum(len(x["retirees"]) for x in xs)}
    return out


def comparer(avant: dict, apres: dict) -> dict:
    """Phrases retirées après et pas avant (à lire, une par une), et réponses qui deviennent vides."""
    out = {"avant": resume(avant), "apres": resume(apres), "retirees_neuves": [], "plus_retirees": [], "vides_neuves": []}
    for k, cle in (("bancs", "id"), ("historique", "n")):
        a = {x[cle]: x for x in avant[k]}
        for x in apres[k]:
            ant = a.get(x[cle], {"retirees": [], "vide": False})
            neuves = [ph for ph in x["retirees"] if ph not in ant["retirees"]]
            if neuves:
                out["retirees_neuves"].append({"corpus": k, "id": x[cle], "phrases": neuves, "releves": x["releves"]})
            gardees = [ph for ph in ant["retirees"] if ph not in x["retirees"]]
            if gardees:
                out["plus_retirees"].append({"corpus": k, "id": x[cle], "phrases": gardees,
                                             "releves_avant": ant.get("releves", {})})
            if x["vide"] and not ant["vide"]:
                out["vides_neuves"].append({"corpus": k, "id": x[cle]})
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie")
    ap.add_argument("--comparer", nargs=2)
    a = ap.parse_args()
    if a.comparer:
        r = comparer(*(json.loads(Path(f).read_text(encoding="utf-8")) for f in a.comparer))
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        m = mesurer()
        Path(a.sortie).write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(resume(m), ensure_ascii=False))
