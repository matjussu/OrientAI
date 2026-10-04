"""F3 bis : applique la règle amendée (docs/debouches/fil_maths/CONTRAT-F2.md, 6.2 à 6.4, écrite avant le passage,
commits 685aa1e9 et 6563267a) au parcours Q1 et aux données F3, puis assemble RAPPORT.md au format du 03/10. Aucun
appel au modèle ; lecture seule de la base F1 locale.

    .venv/bin/python results/demo/2026-10-04-f3bis/decider.py
"""
from __future__ import annotations

import importlib.util
import json
import sqlite3
from pathlib import Path

ICI = Path(__file__).resolve().parent
F3 = ICI.parent / "2026-10-04-f3"
RACINE = ICI.parents[2]
BASE = RACINE / "data/processed/base_etape_c.sqlite"
RESERVE = "insertion des masters non éprouvée par le modèle ; rendu prouvé à l'octet sur 172 masters"


def _module(chemin: Path, nom: str):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


f3 = _module(F3 / "decider.py", "decider_f3")
r0310 = _module(ICI.parent / "2026-10-03" / "rapport.py", "rapport_0310")
fin, etapes, designees = f3.fin, f3.etapes, f3.designees


def appels(t):
    return (fin(t).get("fil") or {}).get("appels") or []


def lit_les_maths(t) -> list[str]:
    """(a) : chercher_formations ou trouver_formation dont les arguments portent « maths » (domaines) ou « math »."""
    out = []
    for a in appels(t):
        args = a.get("arguments") if isinstance(a.get("arguments"), dict) else {}
        if a.get("nom") not in ("chercher_formations", "trouver_formation") or a.get("erreur"):
            continue
        if "maths" in (args.get("domaines") or []) or "math" in json.dumps(
                {k: args.get(k) for k in ("filieres", "intitule_contient", "texte")}, ensure_ascii=False).lower():
            out.append(f"{a['nom']} {json.dumps(args, ensure_ascii=False)}")
    return out


def main() -> int:
    rep = json.loads((ICI / "reponses.json").read_text(encoding="utf-8"))
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    if con.execute("SELECT 1 FROM sqlite_master WHERE name = 'rangement_lu'").fetchone() is None:
        raise SystemExit("base F1 absente : le critère (b) ne se lit pas sans elle")

    def lyon_maths(i: str) -> bool:
        return con.execute("""SELECT 1 FROM formation f JOIN lieu l ON l.id = f.id JOIN rangement_lu r ON r.id = f.id
            WHERE f.id = ? AND l.code_departement = '69' AND r.role = 'principal' AND r.cle = 'maths'""",
                           (i,)).fetchone() is not None

    parcours = {}
    for conv in rep["conversations"]:
        m1, m2 = conv["tours"][0], conv["tours"][1] if len(conv["tours"]) > 1 else None
        g = lambda t: {k: v for k, v in {**(fin(t).get("garanties") or {}),  # noqa: E731
                                           "suites": (fin(t).get("fil") or {}).get("garantie_suites")}.items()}
        if m2 is None:
            parcours[conv["id"]] = {"message_2": "absent"}
            continue
        ids = designees(m2)
        reels = [i for i in ids if con.execute("SELECT 1 FROM formation WHERE id = ?", (i,)).fetchone()]
        detail = {"a_lecture_maths": lit_les_maths(m2), "designees": ids,
                  "b_lyon_rangees_maths": [i for i in reels if lyon_maths(i)],
                  "c_garanties": g(m2), "d_appels_en_erreur": [e["outil"] for e in etapes(m2) if e.get("erreur")],
                  "message_1_garanties": g(m1), "message_1_outils": [e["outil"] for e in etapes(m1)]}
        detail["vert"] = bool(detail["a_lecture_maths"] and detail["b_lyon_rangees_maths"]
                              and all(v is True for v in detail["c_garanties"].values())
                              and not detail["d_appels_en_erreur"])
        parcours[conv["id"]] = detail
    ok_q1 = len(parcours) == 3 and all(v.get("vert") for v in parcours.values())

    # 6.2 : Q2 et Q3 réévalués sur les données F3, sans nouveau passage.
    q23 = {}
    for p in (1, 2, 3):
        r = json.loads((F3 / f"reponses_passe{p}.json").read_text(encoding="utf-8"))
        for q, t in f3.tours(r):
            if q in ("Q2", "Q3"):
                q23[f"p{p} {q}.{t['message']}"] = {
                    "suites_appele": any(e["outil"] == "suites" for e in etapes(t)),
                    "garantie_suites": (fin(t).get("fil") or {}).get("garantie_suites")}
    ok_q23 = all(v["suites_appele"] and v["garantie_suites"] is True for v in q23.values())

    d3 = json.loads((F3 / "decision.json").read_text(encoding="utf-8"))["criteres"]
    inchanges = {k: d3[k]["verdict"] for k in ("2_suites_adossees", "4_hors_maths_inchange", "6_c4_hors_maths")}
    go = ok_q1 and ok_q23 and all(v is True for v in inchanges.values())
    decision = {"date": "2026-10-04", "version": "v2g", "regle": "CONTRAT-F2 6.2 à 6.4 (commits 685aa1e9, 6563267a)",
                "reserve": RESERVE, "instance": rep.get("health_avant"), "cout_reel_usd": rep["cout_total_usd"],
                "parcours_q1": {"verdict": ok_q1, "passes": parcours},
                "q2_q3_amende_sur_f3": {"verdict": ok_q23, "tours": q23},
                "criteres_f3_inchanges": inchanges,
                "insertion_masters": "NON ÉPROUVÉ (réserve, ne bloque pas le verdict calculé ; Matteo tranche au go F4)",
                "go_f4": go,
                "verdict": f"RÉSERVE : {RESERVE}. " + ("Verdict calculé : go F4, sous cette réserve, à trancher par Matteo."
                                                       if go else "Verdict calculé : PAS de go F4.")}
    (ICI / "decision.json").write_text(json.dumps(decision, ensure_ascii=False, indent=1), encoding="utf-8")

    out = ["# Re-banc F3 bis : parcours Q1 en deux messages, et règle amendée (04/10/2026)", "",
           f"**{decision['verdict']}**", "",
           "Ordre 2026-10-04-1848 ; règle amendée par Matteo le 04/10 vers 18h45, écrite et commitée avant le passage "
           "(`docs/debouches/fil_maths/CONTRAT-F2.md`, 6.2 à 6.4). Verdict F3 d'origine conservé : "
           "`results/demo/2026-10-04-f3/`. Calcul : `decider.py` -> `decision.json`.", "",
           f"- Instance : {json.dumps(rep.get('health_avant'), ensure_ascii=False)}",
           f"- Coût réel : {rep['cout_total_usd']} USD (garde 0,55, plafond 0,6) ; arrêt : {rep.get('arret') or 'aucun'}", "",
           "| critère | verdict | ce qui l'établit |", "|---|---|---|",
           f"| Parcours Q1, message 2 (6.3), 3 passes sur 3 | {ok_q1} | "
           + "; ".join(f"{k} : (a) {len(v.get('a_lecture_maths', []))} appel(s), (b) {v.get('b_lyon_rangees_maths')}, "
                       f"(c) {v.get('c_garanties')}, (d) {v.get('d_appels_en_erreur')}" for k, v in parcours.items()) + " |",
           f"| Q2 et Q3 amendés (6.2), données F3 | {ok_q23} | "
           + "; ".join(f"{k} suites {v['suites_appele']} C4 {v['garantie_suites']}" for k, v in q23.items()) + " |",
           f"| Critères F3 inchangés (2, 4, 6) | {all(v is True for v in inchanges.values())} | {json.dumps(inchanges)} |",
           f"| Insertion des masters | NON ÉPROUVÉ | réserve : {RESERVE} |", ""]
    for conv in rep["conversations"]:
        out += [f"## {conv['id']}", ""]
        for t in conv["tours"]:
            lignes = r0310.tour_md(t)
            i = next(i for i, x in enumerate(lignes) if x.startswith("Appels d'outils"))
            fil = fin(t).get("fil") or {}
            appels_txt = "; ".join(f"`{a.get('nom')}` {json.dumps(a.get('arguments'), ensure_ascii=False)}"
                                   for a in fil.get("appels") or [])
            out += lignes[:i] + [f"- v2g : garantie des suites {fil.get('garantie_suites')} ; c4_declenche "
                                 f"{fil.get('c4_declenche')} ; c4_seul {fil.get('c4_seul')}",
                                 f"- Appels avec arguments : {appels_txt or 'aucun'}", ""] + lignes[i:]
    (ICI / "RAPPORT.md").write_text("\n".join(out), encoding="utf-8")
    print(json.dumps({"parcours_q1": ok_q1, "q2_q3": ok_q23, "inchanges": inchanges}, ensure_ascii=False))
    print(decision["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
