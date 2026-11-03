"""Démêler la lenteur du combo (avenant 14101, sans modèle) : part des questions, de l'appel de décision, de la réflexion de GLM au plan.
Lit `results/un_coup/2026-11-03_combo/tours.jsonl` et le bras m du 02/11. Sortie : `results/un_coup/2026-11-03_combo/lenteur.txt`.
Lancement : .venv/bin/python docs/un_coup/combo/lenteur.py
"""
from __future__ import annotations

import json
import statistics as st
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[3]
ICI = DEPOT / "results/un_coup/2026-11-03_combo"
GLM_IN, GLM_OUT = 2.0205, 6.1738     # src/eval/battery/config.py, 1,80 et 5,50 EUR x 1,1225
ROLES = ("plan", "plan_repasse", "decision", "redaction", "redaction_apres_relance", "relance_vide")


def med(v):
    return round(st.median(v), 1) if v else None


def charge():
    t = [json.loads(x) for x in (ICI / "tours.jsonl").read_text().splitlines()]
    m = [json.loads(x) for x in (DEPOT / "results/un_coup/2026-11-02_modeles/tours.jsonl").read_text().splitlines()]
    return t, [x for x in m if x["bras"] == "m"]


def role(t, r):
    return sum(a["secondes"] for a in t["appels"] if a.get("role") == r)


def bloc(nom, ts):
    if not ts:
        return []
    tot = [t["latence_s"] for t in ts]
    ligne = [f"| {nom} | {len(ts)} | {med(tot)} | {round(sum(tot))}"]
    for r in ("plan", "decision"):
        ligne.append(f"{med([role(t, r) for t in ts])}")
    red = [sum(a["secondes"] for a in t["appels"] if a.get("role") in ("redaction", "redaction_apres_relance", "relance_vide")) for t in ts]
    ligne.append(f"{med(red)}")
    appels = sum(a["secondes"] for t in ts for a in t["appels"])
    d = sum(role(t, "decision") for t in ts)
    ligne.append(f"{round(100 * d / sum(tot))} %")
    ligne.append(f"{round(sum(t['cout_facture_usd'] for t in ts) / len(ts), 4)}")
    autre = sum(tot) - appels
    ligne.append(f"{round(100 * autre / sum(tot))} %")
    return [" | ".join(ligne) + " |"]


def jetons(nom, ts, roles):
    xs = [a for t in ts for a in t["appels"] if a.get("role") in roles and a.get("sortie")]
    if not xs:
        return []
    return [f"| {nom} | {'+'.join(roles)} | {len(xs)} | {med([a['secondes'] for a in xs])} ; {max(a['secondes'] for a in xs)} | {med([a['sortie'] for a in xs])} ; {max(a['sortie'] for a in xs)} | "
            f"{round(st.mean(a['entree'] for a in xs))} | {round(sum(a['sortie'] for a in xs) / sum(a['secondes'] for a in xs))} |"]


def main():
    t, m = charge()
    neuf = lambda x: x["id"].startswith("N-")
    ch_n, cm_n = [x for x in t if x["bras"] == "ch" and neuf(x)], [x for x in t if x["bras"] == "cm" and neuf(x)]
    ch_a, cm_a = [x for x in t if x["bras"] == "ch" and not neuf(x)], [x for x in t if x["bras"] == "cm" and not neuf(x)]
    out = ["Lenteur du combo. Un tirage par tour : des ordres de grandeur.", "",
           "1. Où part le temps d'un tour", "",
           "| Jeu | tours | durée médiane | somme (s) | plan médian | décision médiane | rédaction médiane | part de la décision dans la somme | coût moyen | hors appels au modèle (filtre, outils) |", "|---|---|---|---|---|---|---|---|---|---|"]
    out += bloc("m, 12 anciennes, 02/11 (sans décision)", m) + bloc("ch, 12 anciennes, 03/11", ch_a) + bloc("cm, 12 anciennes, 03/11", cm_a) + bloc("ch, 15 neufs", ch_n) + bloc("cm, 15 neufs", cm_n)
    out += ["", "2. Appels : durée, jetons de sortie, débit", "", "| Jeu | Appel | n | durée médiane ; max (s) | sortie médiane ; max | entrée moyenne | jetons de sortie par seconde |", "|---|---|---|---|---|---|---|"]
    for nom, ts in (("m 02/11, anciennes", m), ("ch anciennes", ch_a), ("cm anciennes", cm_a), ("ch neufs", ch_n), ("cm neufs", cm_n)):
        for rs in (("plan",), ("decision",), ("redaction", "redaction_apres_relance")):
            out += jetons(nom, ts, rs)
    # Même question, même plan possible : ce qui ne vient pas de la difficulté.
    par = {(x["id"], x["bras"]): x for x in [*t, *m]}
    ids = [x["id"] for x in m]
    out += ["", "3. Mêmes 12 questions : le 02/11 sans décision, le 03/11 avec", "", "| Question | m : durée, plan, relance | ch : durée, plan, décision, rédaction | cm : durée, plan, décision, rédaction |", "|---|---|---|---|"]
    for q in ids:
        a, b, c = par[(q, "m")], par[(q, "ch")], par[(q, "cm")]
        f = lambda x: f"{x['latence_s']} ; {round(role(x, 'plan'), 1)} ; {round(role(x, 'decision'), 1)} ; {round(sum(y['secondes'] for y in x['appels'] if y.get('role', '').startswith('redaction')), 1)}"
        out.append(f"| {q} | {a['latence_s']} ; {round(role(a, 'plan'), 1)} ; {'oui' if a['trace']['un_coup']['relances'] else 'non'} | {f(b)} | {f(c)} |")
    somme_m, somme_ch = sum(par[(q, "m")]["latence_s"] for q in ids), sum(par[(q, "ch")]["latence_s"] for q in ids)
    dec_ch = sum(role(par[(q, "ch")], "decision") for q in ids)
    plan_m, plan_ch = sum(role(par[(q, "m")], "plan") for q in ids), sum(role(par[(q, "ch")], "plan") for q in ids)
    red = lambda x: sum(y["secondes"] for y in x["appels"] if y.get("role", "").startswith("redaction"))
    red_m, red_ch = sum(red(par[(q, "m")]) for q in ids), sum(red(par[(q, "ch")]) for q in ids)
    out += ["", f"Sur ces 12 questions, somme des durées : m {round(somme_m)} s, ch {round(somme_ch)} s, écart {round(somme_ch - somme_m)} s.",
            f"- décision : +{round(dec_ch)} s ;", f"- plan : {round(plan_ch - plan_m):+d} s ({round(plan_m)} s le 02/11, {round(plan_ch)} s le 03/11) ;",
            f"- rédaction : {round(red_ch - red_m):+d} s ({round(red_m)} s, {round(red_ch)} s) ;",
            f"- reste (outils, filtre, relances d'appel) : {round((somme_ch - somme_m) - dec_ch - (plan_ch - plan_m) - (red_ch - red_m)):+d} s.", ""]
    # Difficulté : mêmes bras, autre jeu de questions.
    out += ["4. Neufs contre anciennes, même bras, même jour", "", "| Bras | durée médiane anciennes | durée médiane neufs | séries demandées anciennes | séries demandées neufs |", "|---|---|---|---|---|"]
    for b, a, n in (("ch", ch_a, ch_n), ("cm", cm_a, cm_n)):
        s = lambda ts: sum(1 for x in ts if x["trace"]["un_coup"]["decision"] == "serie")
        out.append(f"| {b} | {med([x['latence_s'] for x in a])} | {med([x['latence_s'] for x in n])} | {s(a)} sur {len(a)} | {s(n)} sur {len(n)} |")
    # Les plus longs appels de GLM.
    longs = sorted(((a["secondes"], x["id"], x["bras"], a["role"], a.get("sortie"), a.get("entree")) for x in [*ch_a, *cm_a, *ch_n, *cm_n] for a in x["appels"] if a.get("role") in ("plan", "decision")), reverse=True)[:10]
    out += ["", "5. Les 10 plus longs appels de GLM", "", "| Secondes | Tour | Bras | Appel | Sortie | Entrée |", "|---|---|---|---|---|---|"]
    out += [f"| {a} | {b} | {c} | {d} | {e} | {f} |" for a, b, c, d, e, f in longs]
    # Coût.
    dec = [a for x in [*ch_a, *cm_a, *ch_n, *cm_n] for a in x["appels"] if a.get("role") == "decision"]
    plan = [a for x in [*ch_a, *cm_a, *ch_n, *cm_n] for a in x["appels"] if a.get("role") == "plan"]
    prix = lambda a: (a["entree"] * GLM_IN + a["sortie"] * GLM_OUT) / 1e6
    tot = sum(x["cout_facture_usd"] for x in [*ch_a, *cm_a, *ch_n, *cm_n])
    out += ["", "6. Coût, 54 tours du combo", "", f"- total {round(tot, 4)} USD, soit {round(tot / 54, 4)} par tour ;",
            f"- plan {round(sum(map(prix, plan)), 4)} USD ({round(st.mean(map(prix, plan)), 4)} par appel) ;",
            f"- décision {round(sum(map(prix, dec)), 4)} USD ({round(st.mean(map(prix, dec)), 4)} par appel), dont entrée {round(sum(a['entree'] * GLM_IN for a in dec) / 1e6, 4)} ;",
            f"- le reste (Flash, filtre, embedding) {round(tot - sum(map(prix, plan)) - sum(map(prix, dec)), 4)} USD."]
    (ICI / "lenteur.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
