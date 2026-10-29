"""Ce qui allonge la 1re rédaction en v9 (lot du vérificateur, demande de Jarvis du 29/10 : les 2 échéances avant le 1er
brouillon de l'éclaireur ciblé sont le risque n°1 pour la prod). Hors ligne, 0 USD, traces seules, aucune base.

Paires : mêmes tours (question, tour) joués en v2r (recette du 28/10, prompt v8) et en v2r9 (éclaireur du 28/10 et
éclaireur ciblé du 29/10, prompt v9), même cerveau (Mistral, GLM 5.3), même date figée. Pour chaque appel au cerveau,
la trace porte sa durée, la longueur de son raisonnement et de son texte (caractères) ; pour chaque tour, les jetons
d'entrée et de sortie facturés. Mécanismes mesurés, un par un :
1. longueur du prompt système (v8 contre v9) ;
2. entrée lue par la 1re rédaction : jetons d'entrée du tour, et texte des sorties d'outils (la v9 y ajoute les
   valeurs calculées par Clairière) ;
3. raisonnement de la 1re rédaction ;
4. texte écrit : longueur du brouillon, part des caractères pris par les jetons ;
5. débit du serveur (caractères produits par seconde), pour séparer « plus de travail » de « serveur plus lent ».
Usage : .venv/bin/python docs/chiffres/mesures/latence_v9.py
"""
from __future__ import annotations

import json
import re
import statistics as st
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import chiffres as ch  # noqa: E402

R = "results/multiversion/"
V2R = [R + "2026-10-28_recette_v2r/v2r__vertical.jsonl", R + "2026-10-28_recette_v2r/v2r__lot_v2.jsonl"]
V9 = {"28/10": [R + "2026-10-28_eclaireur_chiffres/v2r9__vertical.jsonl",
                R + "2026-10-28_eclaireur_chiffres_reprise/v2r9__vertical.jsonl",
                R + "2026-10-28_eclaireur_chiffres_reprise/v2r9__lot_v2.jsonl"],
      "29/10": [R + "2026-10-28_eclaireur_chiffres_cible/v2r9__vertical.jsonl",
                R + "2026-10-28_eclaireur_chiffres_cible/v2r9__lot_v2.jsonl"]}
SORTIE = Path(__file__).resolve().parent / "latence_v9.json"
JETONS = re.compile(r"\[\[[^\]]*\]\]")


def charger(fichiers: list[str]) -> dict:
    out = {}
    for f in fichiers:
        for ligne in (RACINE / f).read_text(encoding="utf-8").splitlines():
            x = json.loads(ligne)
            out[(x["id"], x.get("turn") or 0)] = x
    return out


def mesures(x: dict) -> dict | None:
    t = x["trace"]
    appels = t.get("appels_modele") or []
    stops = [a for a in appels if a.get("finish_reason") == "stop" and a.get("raisonnement") is not None]
    b = [y for y in t.get("brouillons") or [] if y]
    usage = (x.get("usage") or {}).get("zai-glm-5-3") or {}
    produits = [(a.get("raisonnement") or 0) + (a.get("caracteres_texte") or 0) for a in appels]
    debit = [p / a["secondes"] for p, a in zip(produits, appels) if a.get("secondes", 0) > 1 and p > 0]
    return {
        "redaction_s": stops[0]["secondes"] if stops else None,
        "raisonnement": stops[0]["raisonnement"] if stops else None,
        "texte": len(b[0]) if b else None,
        "texte_jetons": sum(len(m) for m in JETONS.findall(b[0])) if b else None,
        "nb_jetons": len(ch.VALEUR.findall(b[0]) + ch.JETON.findall(b[0]) + ch.PLAGE.findall(b[0])) if b else None,
        "sorties_outils": sum(len(o.get("texte") or "") for o in t.get("outils") or []),
        "entree_jetons": usage.get("entree"), "appels": usage.get("appels"),
        "debit_car_s": st.median(debit) if debit else None,
        "echeance": bool(t.get("echeance")), "latence_s": x.get("latency_s")}


def med(xs):
    xs = [v for v in xs if v is not None]
    return round(st.median(xs), 1) if xs else None


def main() -> int:
    ref = charger(V2R)
    out = {"prompt": {}, "comparaisons": {}}
    for v in ("v8", "v9"):
        texte = (RACINE / f"docs/cerveau/v2/prompt_conseiller_{v}.txt").read_text(encoding="utf-8")
        out["prompt"][v] = {"caracteres": len(texte), "mots": len(texte.split())}
    for jour, fichiers in V9.items():
        v9 = charger(fichiers)
        paires = [(k, mesures(ref[k]), mesures(v9[k])) for k in sorted(v9) if k in ref]
        bloc = {"tours": len(paires)}
        for cle in ("redaction_s", "raisonnement", "texte", "texte_jetons", "nb_jetons", "sorties_outils",
                    "entree_jetons", "appels", "debit_car_s", "latence_s"):
            a, b = [p[1][cle] for p in paires], [p[2][cle] for p in paires]
            rapports = [y / x for x, y in zip(a, b) if x and y is not None]
            bloc[cle] = {"v2r_mediane": med(a), "v2r9_mediane": med(b),
                         "rapport_median_par_tour": round(st.median(rapports), 2) if rapports else None}
        bloc["echeances_v2r9"] = [f"{k[0]}.{k[1]}" for k, _, m in paires if m["echeance"]]
        out["comparaisons"][jour] = bloc
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
