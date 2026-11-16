"""Lecture du banc réel « supérieur » : à sec contre réel, question par question (rejouable à chaque train).

Usage : lire.py <tag>   (ex. 2026-11-16_superieur_avant). Écrit results/multiversion/<tag>/RAPPORT.md.
Entrées : le banc (attendus.a_sec), les réponses de chaque version (`<version>__superieur_avant.jsonl`), les verdicts du
juge aveugle (`judge/verdicts.jsonl`), le budget.

Seuils, fixés avant la lecture des notes (16/11) :
- réponse BONNE : références >= 4 et couverture >= 4, sans refus ni erreur factuelle ;
- réponse FAIBLE : références <= 2 ou couverture <= 2, ou refus ;
- entre les deux : MOYENNE.
- « sourcé » : la réponse désigne au moins une fiche (champ `sources` du tour, vide pour ChatGPT par construction).
Écarts nommés : « donnée là, pas trouvée » = à sec oui ou partiel et réel FAIBLE ; « bon sans la donnée » = à sec non et
réel BONNE (à relire : connaissance générale juste, ou invention que le juge n'a pas vue).
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[3]
CRITERES = ("references", "comprehension", "expression", "couverture")


def classe(v: dict) -> str:
    if v["refus"] or v["references"] <= 2 or v["couverture"] <= 2:
        return "FAIBLE"
    if v["references"] >= 4 and v["couverture"] >= 4 and not v["erreur_factuelle"]:
        return "BONNE"
    return "MOYENNE"


def main(tag: str) -> str:
    d = RACINE / "results/multiversion" / tag
    banc = {it["id"]: it for it in json.loads((ICI / "banc_superieur_avant.json").read_text(encoding="utf-8"))["items"]}
    verdicts = defaultdict(dict)
    for li in (d / "judge/verdicts.jsonl").read_text(encoding="utf-8").splitlines():
        v = json.loads(li)
        verdicts[v["version"]][v["id"]] = v
    tours = defaultdict(dict)
    for f in d.glob("*__superieur_avant.jsonl"):
        for li in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(li)
            tours[r["version"]][r["id"]] = r
    budget = json.loads((d / "budget.json").read_text(encoding="utf-8"))
    versions = [v for v in ("v2w", "chatgpt") if v in verdicts]

    L = [f"# Banc réel « supérieur » : {tag}", "",
         "Règle : `REGLE.md` du tag (écrite avant le premier tour). Lecture : `docs/couverture/carte_v0/banc_reel/lire.py`",
         "(seuils en tête du script, fixés avant la lecture des notes). Juge aveugle, un seul passage, sans fiche de référence.",
         "", "## Note globale (moyennes du juge, 1 à 5)", "",
         "| Version | " + " | ".join(CRITERES) + " | bonnes | moyennes | faibles | refus | erreurs factuelles | sourcées |",
         "|---|" + "---|" * (len(CRITERES) + 6)]
    for ver in versions:
        vs = list(verdicts[ver].values())
        c = Counter(classe(v) for v in vs)
        moy = [sum(v[k] for v in vs) / len(vs) for k in CRITERES]
        sourcees = sum(bool(tours[ver][i].get("sources")) for i in verdicts[ver])
        L.append(f"| {ver} | " + " | ".join(f"{m:.2f}" for m in moy) + f" | {c['BONNE']} | {c['MOYENNE']} | "
                 f"{c['FAIBLE']} | {sum(v['refus'] for v in vs)} | {sum(v['erreur_factuelle'] for v in vs)} | "
                 f"{sourcees} sur {len(vs)} |")
    L += ["", f"Coût réel (registre `budget.json`) : " + ", ".join(f"{k} {v:.4f} USD" for k, v in budget["depense_usd"].items())
          + f", soit {sum(budget['depense_usd'].values()):.2f} USD ; appels non mesurés : {budget['non_mesures']}.", ""]

    L += ["## Question par question", "",
          "| | Public | Question | À sec | Claire (v2w) | réf / couv | fiches | ChatGPT | réf / couv | Écart |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    ecarts = Counter()
    for qid, it in banc.items():
        sec = it["attendus"]["a_sec"]
        v = verdicts.get("v2w", {}).get(qid)
        g = verdicts.get("chatgpt", {}).get(qid)
        cv = classe(v) if v else "?"
        ecart = ""
        if sec in ("oui", "partiel") and cv == "FAIBLE":
            ecart = "donnée là, pas trouvée"
        elif sec == "non" and cv == "BONNE":
            ecart = "bon sans la donnée (à relire)"
        if ecart:
            ecarts[ecart] += 1
        fiches = len(tours.get("v2w", {}).get(qid, {}).get("sources") or [])
        L.append(f"| {qid} | {it['famille']} | {it['turns'][0][:70]} | {sec} | {cv} | "
                 f"{v['references'] if v else '?'} / {v['couverture'] if v else '?'} | {fiches} | "
                 f"{classe(g) if g else '?'} | {g['references'] if g else '?'} / {g['couverture'] if g else '?'} | {ecart} |")
    L += ["", "## Écarts entre à sec et réel", "", *[f"- {k} : {n}" for k, n in ecarts.items()], "",
          "## Commentaires du juge sur Claire (v2w), réponses faibles", ""]
    for qid in banc:
        v = verdicts.get("v2w", {}).get(qid)
        if v and classe(v) == "FAIBLE":
            L.append(f"- {qid} (cause : {v.get('cause_echec')}) : {v.get('commentaire')}"
                     + (f" Erreur : {v.get('erreur_detail')}" if v.get("erreur_factuelle") else ""))
    texte = "\n".join(L) + "\n"
    (d / "RAPPORT.md").write_text(texte, encoding="utf-8")
    return texte


if __name__ == "__main__":
    print(main(sys.argv[1]))
