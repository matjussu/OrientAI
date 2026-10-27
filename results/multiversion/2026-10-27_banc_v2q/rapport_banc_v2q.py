"""Rapport du banc vertical de la v2q (REGLE.md de ce dossier, §3 et §5), écrit AVANT le banc : D1 depuis les verdicts bruts
du juge (`judge/verdicts.jsonl`, une passe Sonnet 5.5 medium, v2q et v2p jugées ensemble), les autres points durs depuis
`controles_code_v2q.json`, et la décision. Aucun appel d'API. Repris du rapport du banc de recette de la v2p
(`../2026-10-26_recette_v2p/rapport_recette_v2p.py`) : mêmes fonctions de recouvrement (59 tours hors recouvrement), de
bloc prudent (une erreur de fait, une panne ou un secours vide comptent comme un échec) et de note par critère,
importées telles quelles.

D1 (§3, justesse dure, Matteo 13622) : (a) échecs prudents sur les 59, v2q au plus v2p ; à exactement +1, rejeu ciblé
alterné des seules conversations en cause, lu dans `../<date>_rejeu_v2q_d1a/rejeu.json` ; à +2 ou plus, échec franc ;
(b) note « références » et (c) note globale du juge sur les 79, v2q moins v2p : 0 ou plus tenu, baisse de 0,14 ou moins
non concluant, plus de 0,14 échec. Aucune lecture sans les tours à l'échéance ne change D1 (publiée à côté).
Classement à la main des erreurs (`classement_p2.json`, clés « <version>:<id>.<tour> ») : une erreur classée
« carte_perimee » ne compte pas, pour l'une comme pour l'autre version.

La décision est la fonction pure `decider`, exercée par `tests/test_banc_v2q_regle.py` sur chaque branche de la §5.

Usage : .venv/bin/python -I results/multiversion/2026-10-27_banc_v2q/rapport_banc_v2q.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
MARGE = 0.14
DURS_CODE = ("D2", "D2bis", "D3", "D5", "D6", "D7", "D8", "D9", "D11", "D12")      # D4 non applicable, D10 à part


def _module(nom: str, chemin: Path):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    sys.modules[nom] = m
    spec.loader.exec_module(m)
    return m


def lecture_note(d: float) -> str:
    return "tenu" if d >= 0 else ("non concluant" if d >= -MARGE else "échec")


def decider(e_q: int, e_p: int, d_ref: float, d_note: float, resume: dict, rejeu: dict | None = None) -> dict:
    """§5 de la REGLE. `resume` : sortie `resume` des contrôles par le code. `rejeu` : lecture du rejeu ciblé de D1a
    (« tenu », « échec », « non concluant »), quand il a été joué."""
    if e_q <= e_p:
        d1a = "tenu"
    elif e_q == e_p + 1:
        d1a = {"tenu": "tenu", "échec": "échec", "non concluant": "non concluant"}.get((rejeu or {}).get("lecture"),
                                                                                    "rejeu ciblé requis")
    else:
        d1a = "échec"
    d1b, d1c = lecture_note(d_ref), lecture_note(d_note)
    non_mesures = [k for k in DURS_CODE + ("D10",) if resume.get(k) == "NON MESURÉ"]
    a_relire = [k for k in DURS_CODE if resume.get(k) == "à relire"]
    d10 = resume.get("D10")
    manques = [k for k in DURS_CODE if resume.get(k) is False]
    echecs = (["D1a"] if d1a == "échec" else []) + [k for k, v in (("D1b", d1b), ("D1c", d1c)) if v == "échec"] + manques
    if d10 is False and not resume.get("D10b", True):
        echecs.append("D10b")
    gris = [k for k, v in (("D1a", d1a), ("D1b", d1b), ("D1c", d1c)) if v == "non concluant"]
    if d10 is False and resume.get("D10b", True):
        gris.append("D10a (premier appel gagnant, tour non)")
    if echecs:
        verdict = "échec"
    elif non_mesures or a_relire or d1a == "rejeu ciblé requis":
        verdict = "incomplet"
    elif gris:
        verdict = "non concluant"
    else:
        verdict = "réussi"
    return {"verdict": verdict, "D1a": d1a, "D1b": d1b, "D1c": d1c, "echecs": echecs, "non_concluants": gris,
            "non_mesures": non_mesures, "a_relire": a_relire,
            "rejeu_requis": d1a == "rejeu ciblé requis"}


def main() -> dict:
    rj4 = _module("rj4", RACINE / "docs/cerveau/etape4/mesures/rapport_juge.py")
    rjc = _module("rjc", RACINE / "docs/cerveau/lotC/mesures/rapport_juge_lotC.py")
    banc = json.loads(rj4.BANCS["vertical"].read_text())
    tous = [(it["id"], i) for it in banc["items"] for i in range(len(it["turns"]))]
    commun = rj4.recouvrement()
    hors = [t for t in tous if t not in commun]
    assert (len(tous), len(hors)) == (79, 59)

    def verdicts(v):
        return {(x["id"], x["turn"]): x for x in map(json.loads, open(ICI / "judge/verdicts.jsonl"))
                if x["version"] == v and x["banc"] == "vertical"}

    def traces(v):
        return {(r["id"], r["turn"]): r for r in map(json.loads, open(ICI / f"{v}__vertical.jsonl"))}

    def hors_juge(tr):
        return {k for k, r in tr.items() if r.get("error") or (r.get("trace") or {}).get("secours") == "vide"}

    cl_p = ICI / "classement_p2.json"
    classement = json.loads(cl_p.read_text(encoding="utf-8")) if cl_p.exists() else {}

    def sans_perimees(v, verd):
        per = {(k.split(":", 1)[1].rsplit(".", 1)[0], int(k.rsplit(".", 1)[1])) for k, c in classement.items()
               if k.startswith(f"{v}:") and c["classe"] == "carte_perimee"}
        return {k: ({**x, "erreur_factuelle": False} if k in per else x) for k, x in verd.items()}

    vq, vp = verdicts("v2q"), verdicts("v2p")
    tq, tp = traces("v2q"), traces("v2p")
    hq, hp = hors_juge(tq), hors_juge(tp)
    vq_c, vp_c = sans_perimees("v2q", vq), sans_perimees("v2p", vp)
    bq, bp = rjc.bloc_prudent(vq_c, hors, hq), rjc.bloc_prudent(vp_c, hors, hp)
    e_q, e_p = bq["prudent_echecs"], bp["prudent_echecs"]

    def moy(verd, f):
        j = [f(verd[t]) for t in tous if t in verd]
        return sum(j) / len(j)
    d_ref = round(moy(vq, lambda x: x["references"]) - moy(vp, lambda x: x["references"]), 3)
    d_note = round(moy(vq, rj4.note) - moy(vp, rj4.note), 3)

    echec_q = {t for t in hors if (t in vq_c and vq_c[t]["erreur_factuelle"]) or t in hq}
    echec_p = {t for t in hors if (t in vp_c and vp_c[t]["erreur_factuelle"]) or t in hp}
    en_cause = sorted({t[0] for t in echec_q - echec_p})

    ctrl = json.loads((ICI / "controles_code_v2q.json").read_text(encoding="utf-8"))
    resume = dict(ctrl["resume"])
    resume["D10b"] = ctrl["D10"]["D10b_tenu"]
    rejeux = sorted(ICI.parent.glob("*_rejeu_v2q_d1a/rejeu.json"))
    rejeu = json.loads(rejeux[-1].read_text(encoding="utf-8")) if rejeux else None
    dec = decider(e_q, e_p, d_ref, d_note, resume, rejeu)

    ech = {t for t in tous if (tq[t].get("trace") or {}).get("echeance") or (tp[t].get("trace") or {}).get("echeance")}
    sans = [t for t in tous if t not in ech]
    out = {"decision": dec,
           "D1a": {"echecs_prudents_59": {"v2q": e_q, "v2p": e_p}, "conversations_en_cause": en_cause,
                   "erreurs_v2q": sorted(f"{a}.{b}" for (a, b), x in vq.items() if x["erreur_factuelle"]),
                   "non_classees": sorted(f"v2q:{a}.{b}" for (a, b), x in vq.items()
                                          if x["erreur_factuelle"] and f"v2q:{a}.{b}" not in classement)},
           "D1b_references_v2q_moins_v2p": d_ref, "D1c_note_v2q_moins_v2p": d_note,
           "notes": {"v2q": rjc.bloc_prudent(vq_c, tous, hq), "v2p": rjc.bloc_prudent(vp_c, tous, hp)},
           "par_critere_79": {"v2q": rjc.par_critere(vq, tous), "v2p": rjc.par_critere(vp, tous)},
           "a_cote_sans_echeances": {"tours": len(sans),
                                     "references_v2q_moins_v2p": round(sum(vq[t]["references"] for t in sans if t in vq) / max(1, sum(t in vq for t in sans))
                                                                       - sum(vp[t]["references"] for t in sans if t in vp) / max(1, sum(t in vp for t in sans)), 3)},
           "controles_code": resume, "rejeu": rejeu}
    (ICI / "rapport_banc_v2q.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(main()["decision"], ensure_ascii=False, indent=1))
