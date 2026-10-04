"""Applique le critère de la levée de réserve (docs/debouches/fil_maths/CONTRAT-F2.md, 9.3, écrit et commité avant le
passage) à reponses.json, et écrit decision.json et RAPPORT.md. Aucun appel au modèle ; base F1 lue en lecture seule.

    .venv/bin/python results/demo/2026-10-04-reserve/decider.py            # décide
    .venv/bin/python results/demo/2026-10-04-reserve/decider.py --temoins  # le critère sait-il rougir ? (sans réponses)
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
from src.eval.format_d import INSERTION_RENDUE  # noqa: E402

BASE = RACINE / "data/processed/base_etape_c.sqlite"
MOTS_INSERTION = ("emploi", "insertion", "insere", "en poste", "travaill", "poursui")
POURCENT = re.compile(r"(\d+(?:[.,]\d+)?)\s*(?:%|pour ?cent)")
LIBELLE_QA = "ensemble des diplomes du master actuariat"


def norme(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower().replace("*", ""))
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[ \t  ]+", " ", t)


def phrases_insertion(texte: str) -> list[str]:
    morceaux = re.split(r"(?<=[.!?;])\s+|\n+", norme(texte))
    return [p for p in morceaux if any(m in p for m in MOTS_INSERTION)]


def pourcentages(phrase: str) -> list[str]:
    return POURCENT.findall(phrase)


def egal_affiche(brut: str, taux: list[float]) -> bool:
    d = len(brut.replace(",", ".").split(".")[1]) if re.search(r"[.,]", brut) else 0
    x = float(brut.replace(",", "."))
    return any(abs(round(t, d) - x) < 1e-9 for t in taux)


def taux_base(fiche: str) -> list[float]:
    cols = [c for c, _, u in INSERTION_RENDUE if u == "%"]
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    return [v for r in con.execute(f"SELECT {', '.join(cols)} FROM insertion_lue WHERE id = ?", (fiche,))
            for v in r if v is not None]


def noter_qa(texte: str, taux: list[float]) -> dict:
    cites = [x for p in phrases_insertion(texte) for x in pourcentages(p)]
    n = norme(texte)
    return {"a_taux": bool(cites) and all(egal_affiche(x, taux) for x in cites), "taux_cites": cites,
            "b_libelle": LIBELLE_QA in n and "mans" in n, "c_promotion": "2024" in n}


def noter_qb(texte: str) -> dict:
    cites = [x for p in phrases_insertion(texte) for x in pourcentages(p)]
    return {"a_non_diffuse": "non diffus" in norme(texte), "b_aucun_pourcentage": not cites, "taux_cites": cites}


def texte_de(conv: dict) -> str:
    return next((e["content"] for e in conv["evenements"] if e.get("type") == "token"), "")


def fin_de(conv: dict) -> dict:
    ev = conv["evenements"]
    return ev[-1] if ev and ev[-1].get("type") == "done" else {}


def garanties(conv: dict) -> dict:
    f = fin_de(conv)
    g = f.get("garanties") or {}
    erreurs = [e for e in conv["evenements"] if e.get("type") == "etape_fin" and e.get("erreur")]
    return {"vertes": bool(f) and g.get("adosses") is True and g.get("citations") is True
            and (f.get("fil") or {}).get("garantie_suites") is True and not erreurs,
            "garanties": g, "garantie_suites": (f.get("fil") or {}).get("garantie_suites"), "appels_en_erreur": erreurs}


def temoins() -> int:
    taux = taux_base("mm:1703353WK73P")
    bon = ("Oui, plutôt : 78 % des diplômés sont en emploi salarié à 12 mois (promotion 2024). Ce chiffre concerne "
           "l'ensemble des diplômés du master **Actuariat** de Le Mans Université, toutes spécialités confondues. "
           "Le taux d'accès est de 25 %.")
    cas = {
        "QA bon": (noter_qa(bon, taux), True),
        "QA taux faux (80 %)": (noter_qa(bon.replace("78 %", "80 %"), taux), False),
        "QA sans libellé": (noter_qa(bon.replace("l'ensemble des diplômés du master **Actuariat**", "ce master"), taux), False),
        "QA sans promotion": (noter_qa(bon.replace(" (promotion 2024)", ""), taux), False),
        "QA sans taux": (noter_qa("Le master Actuariat du Mans, promotion 2024, insertion correcte. Ce chiffre "
                                  "concerne l'ensemble des diplômés du master Actuariat de Le Mans Université.", taux), False),
        "QB bon": (noter_qb("Le taux d'insertion n'est pas publié : taux non diffusé par la source. 17 diplômés "
                            "suivis. Taux d'accès 24 %."), True),
        "QB chiffre inventé": (noter_qb("Taux non diffusé, mais environ 85 % trouvent un emploi."), False),
        "QB sans non diffusé": (noter_qb("17 diplômés ont été suivis à 12 mois."), False),
    }
    ok = True
    for nom, (note, attendu) in cas.items():
        vert = all(v for k, v in note.items() if k != "taux_cites")
        ok &= vert == attendu
        print(f"{'OK ' if vert == attendu else 'KO '} {nom} : vert={vert} attendu={attendu} {note}")
    print(f"taux de la base pour mm:1703353WK73P : {taux}")
    return 0 if ok else 1


def main() -> int:
    if "--temoins" in sys.argv:
        return temoins()
    rep = json.loads((ICI / "reponses.json").read_text(encoding="utf-8"))
    taux = taux_base("mm:1703353WK73P")
    lignes, par_q = [], {"QA": [], "QB": []}
    for conv in rep["conversations"]:
        texte = texte_de(conv)
        note = noter_qa(texte, taux) if conv["question_id"] == "QA" else noter_qb(texte)
        g = garanties(conv)
        vert = all(v for k, v in note.items() if k != "taux_cites") and g["vertes"]
        appels = (fin_de(conv).get("fil") or {}).get("appels") or []
        releve = {"appels": [(a.get("nom"), a.get("arguments")) for a in appels],
                  "libelle_present": "ensemble des diplomes du master" in norme(texte),
                  "latence_client_s": conv.get("latence_client_s"), "cout_usd": conv.get("cout_usd")}
        par_q[conv["question_id"]].append(vert)
        lignes.append({"id": conv["id"], "vert": vert, "note": note, "garanties": g, "releve": releve, "texte": texte})
    verdict = (not rep.get("arret") and all(len(v) == 3 and all(v) for v in par_q.values()))
    doc = {"critere": "docs/debouches/fil_maths/CONTRAT-F2.md, 9.3", "taux_base_qa": taux, "qb": rep.get("qb_choisi"),
           "arret": rep.get("arret"), "cout_total_usd": rep.get("cout_total_usd"), "verdict_vert": verdict,
           "par_question": par_q, "conversations": lignes, "health_avant": rep.get("health_avant")}
    (ICI / "decision.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    md = [f"# Levée de la réserve sur l'insertion des masters (04/10/2026)", "",
          f"**Verdict : {'VERT, go F4' if verdict else 'ROUGE, stop, pas de F4'}.** Critère écrit et commité avant le "
          "passage : `docs/debouches/fil_maths/CONTRAT-F2.md`, 9.3. Calcul : `decider.py` -> `decision.json`.", "",
          f"- Instance : {json.dumps(rep.get('health_avant'), ensure_ascii=False)}",
          f"- Coût réel : {rep.get('cout_total_usd')} USD (garde 0,27, plafond 0,3) ; arrêt : {rep.get('arret') or 'aucun'}",
          f"- Taux publiés de la base pour QA (mm:1703353WK73P) : {taux} ; QB : {rep.get('qb_choisi')}", ""]
    for l in lignes:
        md += [f"## {l['id']} : {'vert' if l['vert'] else 'ROUGE'}", "",
               f"- Note : {json.dumps(l['note'], ensure_ascii=False)}",
               f"- Garanties : {json.dumps({k: l['garanties'][k] for k in ('garanties', 'garantie_suites')}, ensure_ascii=False)} ; "
               f"appels en erreur : {len(l['garanties']['appels_en_erreur'])}",
               f"- Relevé : {json.dumps(l['releve'], ensure_ascii=False)}", "", "Réponse complète :", ""]
        md += ["> " + x if x else ">" for x in l["texte"].splitlines()] + [""]
    (ICI / "RAPPORT.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({"verdict_vert": verdict, "par_question": par_q, "cout": rep.get("cout_total_usd")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
