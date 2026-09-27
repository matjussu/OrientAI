"""Mesures déterministes des bancs de l'étape 6 (CONTRAT-etape6, section 8 et 6 ter.13). Aucun appel d'API.

    .venv/bin/python docs/cerveau/etape6/mesures/bancs_etape6.py      # écrit bancs_etape6.json à côté

Lit les bancs joués (`results/multiversion/2026-09-27_v2e6/v2e6__{vertical,lot0}.jsonl`) et, pour comparer, ceux du
lot C (`2026-09-26_v2c`). Classes de tours : les étiquettes gelées de `etiquettes_procedure.json` (sha vérifié par
`inventaire_etape6.py`).

Publié (section 8, « publié à côté », et garde-fous déterministes) :
- tours sans réponse, secours (dont vides), latence médiane, p90 (rang `ceil(0,9 × n)`) et maximum, vitesse de l'API ;
- chiffres adossés (recompte `mesures.adosses_v2`), garantie des citations, citations par tour ;
- appels à `chercher_connaissance` et repli lexical, par classe ; C3 (signal) et C2 (publié) ;
- raisonnement du premier appel et latence, par classe, contre le lot C (constat 1.5) ;
- renvois de procédure : candidats relevés par le motif large de la section 1.4, à lire un par un (le classement est
  écrit ensuite, à part) ;
- coût.
"""
from __future__ import annotations

import json
import math
import re
import statistics as st
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
from src.eval.multiversion import mesures as me  # noqa: E402

ICI = Path(__file__).resolve().parent
E6 = RACINE / "results/multiversion/2026-09-27_v2e6"
LOTC = RACINE / "results/multiversion/2026-09-26_v2c"
MOTIF_RENVOI = re.compile(r"information vérifiée|informations vérifiées|pas vérifi|je ne peux pas (?:te |vous )?(?:"
                          r"confirmer|affirmer|garantir|dire|répondre)|je n'ai pas (?:cette|ces|d'|de |les )|pas dans ma "
                          r"base|ma base ne|onisep|service-public|etudiant\.gouv|renseigne|pour les modalités", re.I)
PHRASE = re.compile(r"(?<=[.!?])\s+|\n+")


def lire(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def p90(xs):
    xs = sorted(xs)
    return xs[math.ceil(0.9 * len(xs)) - 1] if xs else None


def classes() -> dict:
    etiq = json.loads((ICI / "etiquettes_procedure.json").read_text(encoding="utf-8"))
    return {(e["banc"], e["id"], e["turn"]): e["niveau"] for e in etiq["tours"]}


def banc(recs: list[dict], nom: str, lab: dict) -> dict:
    lat = [r["latency_s"] for r in recs if r.get("latency_s") is not None]
    tr = [r.get("trace") or {} for r in recs]
    par_classe = {}
    for cl in ("principale", "melee", "non"):
        rs = [r for r in recs if lab.get((nom, r["id"], r["turn"]), "non") == cl]
        if not rs:
            continue
        prem = [r["trace"]["appels_modele"][0]["raisonnement"] for r in rs if (r.get("trace") or {}).get("appels_modele")]
        appels = [sum(o["nom"] == "chercher_connaissance" and o.get("execute") for o in r["trace"].get("outils", []))
                  for r in rs]
        par_classe[cl] = {"tours": len(rs), "raisonnement_1er_appel_mediane": st.median(prem) if prem else None,
                          "latence_mediane_s": round(st.median(r["latency_s"] or 0 for r in rs), 1),
                          "tours_avec_chercher_connaissance": sum(a > 0 for a in appels),
                          "appels_chercher_connaissance": sum(appels),
                          "secours": sorted(f"{r['id']}.{r['turn']}" for r in rs if r["trace"].get("secours"))}
    ad = me.adosses_v2(recs)
    candidats = []
    for r in recs:
        if lab.get((nom, r["id"], r["turn"]), "non") == "non":
            continue
        phs = [p.strip() for p in PHRASE.split(r["answer"] or "") if MOTIF_RENVOI.search(p)]
        if phs:
            candidats.append({"id": r["id"], "turn": r["turn"], "classe": lab[(nom, r["id"], r["turn"])],
                              "phrases": [p[:300] for p in phs]})
    return {
        "tours": len(recs), "sans_reponse": sorted(f"{r['id']}.{r['turn']}" for r in recs if r.get("error")),
        "secours": sorted(f"{r['id']}.{r['turn']}:{t.get('secours')}" for r, t in zip(recs, tr) if t.get("secours")),
        "latence_mediane_s": round(st.median(lat), 1) if lat else None, "latence_p90_s": p90(lat),
        "latence_max_s": max(lat) if lat else None, "vitesse_api": me.vitesse_sortie(recs),
        "cout_usd": round(sum(r.get("cout_usd") or 0 for r in recs), 4),
        "adosses": {"chiffres": ad["chiffres_cites"], "non_adosses": ad["non_adosses"], "taux": ad["taux"]},
        "garantie_citations_rouge": sorted(f"{r['id']}.{r['turn']}" for r, t in zip(recs, tr)
                                           if t.get("garantie_citations") is False),
        "citations": sum(len(t.get("citations") or []) for t in tr),
        "tours_avec_citation": sum(bool(t.get("citations")) for t in tr),
        "repli_lexical": sum(t.get("repli_lexical") or 0 for t in tr),
        "c3_signaux": sum(len((t.get("verifications") or [{}])[-1].get("signal_c3", [])) for t in tr),
        "c2_publies": sum(len(v.get("nombres_cites", [])) for t in tr for v in t.get("verifications", [])),
        "par_classe": par_classe, "renvois_candidats_procedure": candidats,
    }


def main() -> None:
    lab = classes()
    out = {}
    for nom in ("vertical", "lot0"):
        out[nom] = {"etape6": banc(lire(E6 / f"v2e6__{nom}.jsonl"), nom, lab),
                    "lot_c": {k: v for k, v in banc(lire(LOTC / f"v2c__{nom}.jsonl"), nom, lab).items()
                              if k in ("latence_mediane_s", "latence_p90_s", "latence_max_s", "par_classe", "secours",
                                       "sans_reponse", "cout_usd")}}
    (ICI / "bancs_etape6.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str) + "\n",
                                           encoding="utf-8")
    for nom, x in out.items():
        e = x["etape6"]
        print(nom, {k: e[k] for k in ("tours", "sans_reponse", "latence_mediane_s", "latence_p90_s", "latence_max_s",
                                      "cout_usd", "garantie_citations_rouge", "tours_avec_citation", "repli_lexical")},
              "secours", len(e["secours"]), "adossés non", len(e["adosses"]["non_adosses"]),
              "candidats renvoi", len(e["renvois_candidats_procedure"]))


if __name__ == "__main__":
    main()
