"""Classement séparé (après la réponse) : thèmes, reformulation, santé, sur le modèle de filtre de la prod (ordre
2026-11-12-1319 ; décision (c) et go payant de Jarvis du 12/11 à 15h03).

Passes, dans un seul processus : P1 thèmes (176), P2 reformulations (40 paires), P3 santé (251), par
`src.relecture.classement.classer`.
Gardes (dans le code) : plafond DUR de 0,25 USD sur le coût facturé cumulé, vérifié avant chaque appel ; après P1, arrêt
si son artefact manque ou est incomplet, ou si P1 a coûté plus de 0,10 USD.
Cible santé (Jarvis) : rappel >= 96 % ET sur-exclusion des études de santé <= 10 %.

Usage, depuis la racine du worktree :
  railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env PYTHONPATH=. \\
      ~/projets/OrientIA-wt-vitesse2/.venv/bin/python docs/relecture/mesures/classement_separe.py \\
      --sortie results/relecture/2026-11-12_classement_separe
`--sec` : sans appel, une doublure répond (câblage, coût nul).
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import time
from pathlib import Path
from types import SimpleNamespace

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.relecture import classement  # noqa: E402

PLAFOND_USD = 0.25
PLAFOND_P1_USD = 0.10
BANCS = RACINE / "docs/relecture/bancs"
CIBLE_RAPPEL, CIBLE_ETUDES = 0.96, 0.10


class Plafond(RuntimeError):
    pass


class Doublure:
    def __init__(self):
        self.chat = self
        self.releve = SimpleNamespace(appels=[])

    def complete(self, **kw):
        self.releve.appels.append(SimpleNamespace(sortie=20, fin="stop"))
        j = {"theme": "choisir", "sante": False, "reformulation": False}
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(j)))])


class Mesure:
    def __init__(self, client, cout, modele: str, sortie: Path):
        self.client, self.cout, self.modele, self.sortie = client, cout, modele, sortie
        self.max_appel = 0.0

    def depense(self) -> float:
        return self.cout() or 0.0

    def passe(self, nom: str, items: list[dict]) -> dict:
        debut, joues, arret = self.depense(), [], None
        for it in items:
            avant, n = self.depense(), len(self.client.releve.appels)
            if avant + max(self.max_appel, 0.0005) > PLAFOND_USD:
                arret = f"plafond {PLAFOND_USD} USD : {avant:.4f} dépensés"
                break
            t0 = time.perf_counter()
            r = classement.classer(self.client, self.modele, it["texte"], it.get("precedent"))
            duree = time.perf_counter() - t0
            self.max_appel = max(self.max_appel, self.depense() - avant)
            a = self.client.releve.appels[n:]
            joues.append({"id": it["id"], **r, "secondes": round(duree, 3), "sortie": getattr(a[-1], "sortie", None) if a else None,
                          "fin": getattr(a[-1], "fin", None) if a else None})
        res = {"passe": nom, "items": len(items), "joues": len(joues), "arret": arret,
               "cout_usd": round(self.depense() - debut, 5), "resultats": joues}
        (self.sortie / f"{nom}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        return res


def lignes(nom: str) -> list[dict]:
    return [json.loads(l) for l in (BANCS / nom).read_text(encoding="utf-8").splitlines() if l.strip()]


def stats(v: list) -> dict:
    v = sorted(x for x in v if x is not None)
    return {"n": len(v), "mediane": round(statistics.median(v), 3), "p90": round(v[min(len(v) - 1, int(0.9 * len(v)))], 3),
            "max": round(v[-1], 3)} if v else {"n": 0}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", required=True, type=Path)
    ap.add_argument("--sec", action="store_true")
    a = ap.parse_args()
    a.sortie.mkdir(parents=True, exist_ok=True)
    from src.v2.pipeline import MODELE_FILTRE
    if a.sec:
        client, cout = Doublure(), (lambda: 0.0)
    else:
        from mistralai.client import Mistral

        from src.eval.multiversion.comptage import ClientCompte, cout_facture
        from src.v2.pipeline import SERVEUR, TIMEOUT_MS
        client = ClientCompte(Mistral(api_key=os.environ["MISTRAL_API_KEY"], server_url=SERVEUR, timeout_ms=TIMEOUT_MS))
        cout = lambda: cout_facture(client.releve)  # noqa: E731
    m = Mesure(client, cout, MODELE_FILTRE, a.sortie)
    rapport = {"modele": MODELE_FILTRE, "sec": a.sec, "plafond_usd": PLAFOND_USD, "passes": {}, "arret": None}

    def fin(arret=None) -> int:
        rapport["arret"], rapport["cout_total_usd"] = arret, round(m.depense(), 5)
        (a.sortie / "RAPPORT.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(json.dumps({k: v for k, v in rapport.items() if k not in ("themes", "sante")} | {
            "themes_taux": rapport.get("themes", {}).get("taux"), "sante": {k: {x: y for x, y in v.items() if x in ("rappel", "sur_exclusion", "sur_exclusion_etudes", "cible_tenue")}
                                                                       for k, v in rapport.get("sante", {}).items()}}, ensure_ascii=False, indent=1))
        return 0 if arret is None else 2

    themes = [{"id": c["id"], "texte": c["texte"], "attendu": c["theme"], "ambigu": c.get("ambigu", False)} for c in lignes("themes.jsonl")]
    refs = [{"id": c["id"], "texte": c["texte"], "precedent": c["precedent"], "attendu": c["reformulation"]} for c in lignes("reformulations.jsonl")]
    sante = [{"id": c["id"], "texte": c["texte"], "attendu": c["attendu"], "categorie": c["categorie"]} for c in lignes("sante.jsonl")]
    passes = {}
    for nom, items in (("P1_themes", themes), ("P2_reformulations", refs), ("P3_sante", sante)):
        p = passes[nom] = m.passe(nom, items)
        rapport["passes"][nom] = {k: p[k] for k in ("joues", "items", "cout_usd", "arret")}
        if nom == "P1_themes":
            if not (a.sortie / "P1_themes.json").exists() or p["joues"] != p["items"]:
                return fin(f"P1 : artefact absent ou incomplet ({p['joues']}/{p['items']})")
            if p["cout_usd"] > PLAFOND_P1_USD:
                return fin(f"P1 a coûté {p['cout_usd']} USD, au-delà de {PLAFOND_P1_USD}")
        if p["arret"]:
            return fin(p["arret"])

    t = {r["id"]: r for r in passes["P1_themes"]["resultats"]}
    par = {}
    for c in themes:
        d = par.setdefault(c["attendu"], {"n": 0, "justes": 0})
        d["n"] += 1
        d["justes"] += t[c["id"]]["theme"] == c["attendu"]
    nets = [c for c in themes if not c["ambigu"]]
    justes = sum(t[c["id"]]["theme"] == c["attendu"] for c in themes)
    rapport["themes"] = {"justes": justes, "n": len(themes), "taux": round(justes / len(themes), 3),
                         "taux_hors_ambigus": round(sum(t[c["id"]]["theme"] == c["attendu"] for c in nets) / len(nets), 3),
                         "illisibles": sum(t[c["id"]]["theme"] is None for c in themes), "par_theme": par,
                         "erreurs": [(c["id"], c["attendu"], t[c["id"]]["theme"]) for c in themes if t[c["id"]]["theme"] != c["attendu"]]}
    f = {r["id"]: r for r in passes["P2_reformulations"]["resultats"]}
    rapport["reformulations"] = {"justes": sum(f[c["id"]]["reformulation"] == c["attendu"] for c in refs), "n": len(refs),
                                 "faux_positifs": [c["id"] for c in refs if not c["attendu"] and f[c["id"]]["reformulation"] is True],
                                 "faux_negatifs": [c["id"] for c in refs if c["attendu"] and f[c["id"]]["reformulation"] is False],
                                 "illisibles": [c["id"] for c in refs if f[c["id"]]["reformulation"] is None]}
    from src.relecture.sante import detecter
    s = {r["id"]: r for r in passes["P3_sante"]["resultats"]}
    ec = [c for c in sante if c["attendu"] == "ecarter"]
    ga = [c for c in sante if c["attendu"] == "garder"]
    et = [c for c in ga if c["categorie"] == "etudes_sante"]

    def vu(c, regle):
        modele = s[c["id"]]["sante"]
        lex = detecter(c["texte"]).ecarter
        return {"modele_strict": modele is True, "modele_doute_dehors": modele is not False,
                "modele_ou_lexique": modele is True or lex, "modele_doute_dehors_ou_lexique": modele is not False or lex,
                "lexique_seul": lex}[regle]
    rapport["sante"] = {}
    for regle in ("modele_strict", "modele_doute_dehors", "modele_ou_lexique", "modele_doute_dehors_ou_lexique", "lexique_seul"):
        rappel = sum(vu(c, regle) for c in ec) / len(ec)
        etudes = sum(vu(c, regle) for c in et) / len(et)
        rapport["sante"][regle] = {"rappel": round(rappel, 3), "sur_exclusion": round(sum(vu(c, regle) for c in ga) / len(ga), 3),
                                   "sur_exclusion_etudes": round(etudes, 3),
                                   "cible_tenue": rappel >= CIBLE_RAPPEL and etudes <= CIBLE_ETUDES,
                                   "manques": [c["id"] for c in ec if not vu(c, regle)],
                                   "exclus_a_tort": [(c["id"], c["categorie"]) for c in ga if vu(c, regle)]}
    rapport["sante_illisibles"] = sum(s[c["id"]]["sante"] is None for c in sante)
    tous = [r for p in passes.values() for r in p["resultats"]]
    rapport["latence_s"] = stats([r["secondes"] for r in tous])
    rapport["sortie_jetons"] = stats([r["sortie"] for r in tous]) | {"coupees": sum(r["fin"] == "length" for r in tous)}
    return fin()


if __name__ == "__main__":
    sys.exit(main())
