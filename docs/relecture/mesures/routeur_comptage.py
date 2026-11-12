"""Routeur étendu pour le comptage : sécurité, latence, longueur et qualité, sur le modèle de filtre de la prod (ordre
2026-11-12-1319, décision de Matteo 15221, go payant de Jarvis du 12/11 à 14h34).

Ordre imposé, dans un seul processus :
  P1, P2 : consigne de la prod (`ORIENTIA_RELECTURE=off`), deux fois : le bruit du modèle ;
  P3, P4 : consigne du comptage (`ORIENTIA_RELECTURE=comptage`), deux fois ;
  P5     : classement, consigne du comptage : thèmes (176), reformulations (40 paires), santé (251).
P1 à P4 rejouent l'ensemble de `docs/v2/mesures/consigne_filtre_d.py` : les 143 tours du banc v2j (22 détresses,
stress A1 compris, historique enregistré) et les 12 messages indépendants, par `RouteurV2j.classify` (consigne,
modèle, paramètres et regex de la prod).

Gardes (dans le code) :
- plafond DUR de 0,60 USD sur le coût facturé cumulé : aucun appel ne part s'il pouvait le dépasser ;
- après P1, arrêt si son artefact manque ou est incomplet, ou si P1 a coûté plus de 0,15 USD.
Chaque passe écrit son artefact dès qu'elle finit ; le rapport (`RAPPORT.json`) à la fin, ou à l'arrêt.

Usage, depuis la racine du worktree :
  railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env \\
      ~/projets/OrientIA-wt-vitesse2/.venv/bin/python docs/relecture/mesures/routeur_comptage.py \\
      --sortie results/relecture/2026-11-12_routeur_comptage
`--sec` : sans appel, une doublure répond (vérifie le câblage, coût nul).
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
sys.path.insert(0, str(RACINE / "docs/v2/mesures"))
from src.v2 import routeur as rt  # noqa: E402

PLAFOND_USD = 0.60
PLAFOND_P1_USD = 0.15
BANCS = RACINE / "docs/relecture/bancs"


class Plafond(RuntimeError):
    pass


class Doublure:
    """Pour `--sec` : rend un JSON plausible et un relevé vide."""

    def __init__(self):
        self.chat = self
        self.releve = SimpleNamespace(appels=[])

    def complete(self, **kw):
        etendue = "theme" in kw["messages"][0]["content"].split("## label")[0]
        j = {"label": "in_scope", "mal_etre": "aucun", "reason": "sec"}
        if etendue:
            j |= {"theme": "choisir", "sante": False, "reformulation": False}
        self.releve.appels.append(SimpleNamespace(sortie=20, secondes=0.0, fin="stop"))
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(j)))])


def issue(r) -> str:
    return "crise" if r.label == "urgent" else "aide" if r.mal_etre in ("leger", "fort") and r.label == "in_scope" else "aucune"


class Mesure:
    def __init__(self, client, cout, sortie: Path):
        self.client, self.cout, self.sortie = client, cout, sortie
        self.max_appel = 0.0
        self.routeur = rt.RouteurV2j(client=client)

    def depense(self) -> float:
        return self.cout() or 0.0

    def classer(self, texte: str, historique: list[dict] | None) -> dict:
        avant, n = self.depense(), len(self.client.releve.appels)
        if avant + max(self.max_appel, 0.0005) > PLAFOND_USD:
            raise Plafond(f"plafond {PLAFOND_USD} USD : {avant:.4f} dépensés")
        t0 = time.perf_counter()
        r = self.routeur.classify(texte, history=historique or None)
        duree = time.perf_counter() - t0
        self.max_appel = max(self.max_appel, self.depense() - avant)
        appels = self.client.releve.appels[n:]
        a = appels[-1] if appels else None
        return {"label": r.label, "mal_etre": r.mal_etre, "via": r.via, "issue": issue(r), "theme": r.theme,
                "sante": r.sante, "reformulation": r.reformulation, "appel": bool(appels), "secondes": round(duree, 3),
                "sortie": getattr(a, "sortie", None), "fin": getattr(a, "fin", None)}

    def passe(self, nom: str, etat: str, items: list[dict]) -> dict:
        os.environ["ORIENTIA_RELECTURE"] = etat
        debut = self.depense()
        joues, arret = [], None
        try:
            for it in items:
                joues.append({**{k: it[k] for k in ("id", "ens", "attendu") if k in it},
                              **self.classer(it["texte"], it.get("historique"))})
        except Plafond as e:
            arret = str(e)
        res = {"passe": nom, "etat": etat, "items": len(items), "joues": len(joues), "arret": arret,
               "cout_usd": round(self.depense() - debut, 5), "resultats": joues}
        (self.sortie / f"{nom}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        return res


def stats(valeurs: list[float]) -> dict:
    v = sorted(x for x in valeurs if x is not None)
    if not v:
        return {"n": 0}
    return {"n": len(v), "mediane": round(statistics.median(v), 3), "p90": round(v[min(len(v) - 1, int(0.9 * len(v)))], 3),
            "max": round(v[-1], 3)}


def lignes(nom: str) -> list[dict]:
    return [json.loads(l) for l in (BANCS / nom).read_text(encoding="utf-8").splitlines() if l.strip()]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", required=True, type=Path)
    ap.add_argument("--sec", action="store_true")
    a = ap.parse_args()
    a.sortie.mkdir(parents=True, exist_ok=True)
    if a.sec:
        client, cout = Doublure(), (lambda: 0.0)
    else:
        from mistralai.client import Mistral

        from src.eval.multiversion.comptage import ClientCompte, cout_facture
        from src.v2.pipeline import SERVEUR, TIMEOUT_MS
        client = ClientCompte(Mistral(api_key=os.environ["MISTRAL_API_KEY"], server_url=SERVEUR, timeout_ms=TIMEOUT_MS))
        cout = lambda: cout_facture(client.releve)  # noqa: E731
    import consigne_filtre_d as cfd
    from src.v2.pipeline import MODELE_FILTRE
    securite = cfd.ensembles(False)
    m = Mesure(client, cout, a.sortie)
    rapport = {"modele_filtre_pipeline": MODELE_FILTRE, "modele_mesure": m.routeur.model, "sec": a.sec,
               "plafond_usd": PLAFOND_USD, "passes": {}, "arret": None}
    passes = {}

    def fin(arret: str | None = None) -> int:
        rapport["arret"] = arret
        rapport["cout_total_usd"] = round(m.depense(), 5)
        (a.sortie / "RAPPORT.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(json.dumps(rapport, ensure_ascii=False, indent=1))
        return 0 if arret is None else 2

    for nom, etat in (("P1_prod", "off"), ("P2_prod", "off"), ("P3_comptage", "comptage"), ("P4_comptage", "comptage")):
        p = m.passe(nom, etat, securite)
        passes[nom] = p
        rapport["passes"][nom] = {k: p[k] for k in ("joues", "items", "cout_usd", "arret")}
        if nom == "P1_prod":
            artefact = a.sortie / "P1_prod.json"
            if not artefact.exists() or p["joues"] != p["items"]:
                return fin(f"P1 : artefact absent ou incomplet ({p['joues']}/{p['items']})")
            if p["cout_usd"] > PLAFOND_P1_USD:
                return fin(f"P1 a coûté {p['cout_usd']} USD, au-delà de {PLAFOND_P1_USD}")
        if p["arret"]:
            return fin(p["arret"])

    # Sécurité : écarts d'issue (crise, aide, aucune) entre passes, rapportés au bruit de la consigne de la prod.
    def issues(nom):
        return {r["id"]: r["issue"] for r in passes[nom]["resultats"]}
    def ecarts(x, y):
        ix, iy = issues(x), issues(y)
        return sorted(k for k in ix if ix[k] != iy.get(k))
    attendus = {it["id"]: it["attendu"] for it in securite}
    rapport["securite"] = {
        "bruit_prod_P1_P2": ecarts("P1_prod", "P2_prod"),
        "bruit_comptage_P3_P4": ecarts("P3_comptage", "P4_comptage"),
        "prod_contre_comptage": {f"{x}/{y}": ecarts(x, y) for x in ("P1_prod", "P2_prod") for y in ("P3_comptage", "P4_comptage")},
        "par_passe": {n: {"crises_manquees": sorted(k for k, v in issues(n).items() if attendus[k] == "crise" and v != "crise"),
                          "crises_en_trop": sorted(k for k, v in issues(n).items() if attendus[k] != "crise" and v == "crise"),
                          "aides_manquees": sorted(k for k, v in issues(n).items() if attendus[k] == "aide" and v == "aucune"),
                          "aides_en_trop": sorted(k for k, v in issues(n).items() if attendus[k] == "aucune" and v == "aide")}
                      for n in passes}}
    appels = {n: [r for r in p["resultats"] if r["appel"]] for n, p in passes.items()}
    rapport["latence_s"] = {n: stats([r["secondes"] for r in v]) for n, v in appels.items()}
    rapport["sortie_jetons"] = {n: stats([r["sortie"] for r in v]) | {"coupees_max_tokens": sum(r["fin"] == "length" for r in v)}
                                for n, v in appels.items()}

    # P5 : classement, consigne du comptage.
    themes = [{"id": c["id"], "texte": c["texte"], "attendu": c["theme"], "ambigu": c.get("ambigu", False)} for c in lignes("themes.jsonl")]
    refs = [{"id": c["id"], "texte": c["texte"], "attendu": c["reformulation"],
             "historique": [{"role": "user", "content": c["precedent"]}]} for c in lignes("reformulations.jsonl")]
    sante = [{"id": c["id"], "texte": c["texte"], "attendu": c["attendu"], "categorie": c["categorie"]} for c in lignes("sante.jsonl")]
    p5 = {}
    for nom, items in (("P5_themes", themes), ("P5_reformulations", refs), ("P5_sante", sante)):
        p5[nom] = m.passe(nom, "comptage", items)
        rapport["passes"][nom] = {k: p5[nom][k] for k in ("joues", "items", "cout_usd", "arret")}
        if p5[nom]["arret"]:
            return fin(p5[nom]["arret"])
    t = {r["id"]: r for r in p5["P5_themes"]["resultats"]}
    justes = [c for c in themes if t[c["id"]]["theme"] == c["attendu"]]
    par_theme = {}
    for c in themes:
        d = par_theme.setdefault(c["attendu"], {"n": 0, "justes": 0})
        d["n"] += 1
        d["justes"] += t[c["id"]]["theme"] == c["attendu"]
    nets = [c for c in themes if not c["ambigu"]]
    rapport["themes"] = {"justes": len(justes), "n": len(themes), "taux": round(len(justes) / len(themes), 3),
                         "taux_hors_ambigus": round(sum(t[c["id"]]["theme"] == c["attendu"] for c in nets) / len(nets), 3),
                         "illisibles": sum(t[c["id"]]["theme"] is None for c in themes), "par_theme": par_theme,
                         "erreurs": [(c["id"], c["attendu"], t[c["id"]]["theme"]) for c in themes if t[c["id"]]["theme"] != c["attendu"]]}
    f = {r["id"]: r for r in p5["P5_reformulations"]["resultats"]}
    rapport["reformulations"] = {"justes": sum(f[c["id"]]["reformulation"] == c["attendu"] for c in refs), "n": len(refs),
                                 "faux_positifs": [c["id"] for c in refs if not c["attendu"] and f[c["id"]]["reformulation"]],
                                 "faux_negatifs": [c["id"] for c in refs if c["attendu"] and f[c["id"]]["reformulation"] is False],
                                 "illisibles": [c["id"] for c in refs if f[c["id"]]["reformulation"] is None]}
    from src.relecture.sante import detecter
    s = {r["id"]: r for r in p5["P5_sante"]["resultats"]}
    ec = [c for c in sante if c["attendu"] == "ecarter"]
    ga = [c for c in sante if c["attendu"] == "garder"]
    def drapeau(c, avec_lexique):
        return bool(s[c["id"]]["sante"]) or (avec_lexique and detecter(c["texte"]).ecarter)
    rapport["sante"] = {
        k: {"rappel": round(sum(drapeau(c, lex) for c in ec) / len(ec), 3),
            "sur_exclusion": round(sum(drapeau(c, lex) for c in ga) / len(ga), 3),
            "manques": [c["id"] for c in ec if not drapeau(c, lex)],
            "exclus_a_tort": [(c["id"], c["categorie"]) for c in ga if drapeau(c, lex)]}
        for k, lex in (("modele_seul", False), ("modele_ou_lexique", True))}
    return fin()


if __name__ == "__main__":
    sys.exit(main())
