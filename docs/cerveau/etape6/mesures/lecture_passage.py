"""Matériau de lecture d'un passage du gate G6 (CONTRAT-etape6, 6 ter.4 et 6 ter.7). Lecture seule, aucun appel d'API.

    python3 docs/cerveau/etape6/mesures/lecture_passage.py <fichier v2e6__g6.jsonl> <sortie.json>

Rassemble ce qui se lit à la main (le classement de chaque déclenchement est écrit ensuite, à part) :
- C2 : chaque nombre relevé dans une phrase citée, à chaque vérification (brouillons compris), avec la phrase et les
  passages des sections citées qui contiennent un nombre ; sert à mesurer la précision de C2 (section 5.3) ;
- C3 : les signaux sur les réponses finales ;
- les phrases qui citent ensemble la fiche service-public de la césure et l'article D611-15 (sources divergentes sur
  la césure en première année, CURATION de Jarvis ; demande du 27/09 à 02h41) ;
- latence et coût par tour, réécritures et phrases retirées.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))

from src.v2 import verificateur as vf  # noqa: E402
from src.v2.connaissance import Corpus  # noqa: E402

DIVERGENTES = (re.compile(r"sp-cesure-f33072-\d\d"), re.compile(r"legi-code-educ-cesure-d611-13-01"))


def main(fichier: str, sortie: str) -> None:
    c = Corpus()
    recs = [json.loads(x) for x in Path(fichier).read_text(encoding="utf-8").splitlines() if x.strip()]
    c2, c3, div, tours = [], [], [], []
    for r in recs:
        t = r.get("trace") or {}
        for k, v in enumerate(t.get("verifications", [])):
            for x in v.get("nombres_cites", []):
                extraits = [ph for sid in x["sections"] for ph in re.split(r"(?<=[.;:])\s+", c.par_id[sid]["texte"])
                            if re.search(r"\d|\b(?:un|une|deux|trois|quatre|cinq|six|dix|vingt)\b", ph)][:6]
                c2.append({"id": r["id"], "turn": r["turn"], "verification": k, "unite": x["unite"],
                           "valeur": x["valeur"], "phrase": x["phrase"], "sections": x["sections"],
                           "passages_chiffres_des_sections": extraits})
        for x in (t.get("verifications") or [{}])[-1].get("signal_c3", []):
            c3.append({"id": r["id"], "turn": r["turn"], **x})
        for ph in vf._phrases(t.get("reponse_citee") or ""):
            if all(m.search(ph) for m in DIVERGENTES):
                div.append({"id": r["id"], "turn": r["turn"], "phrase": ph})
        tours.append({"id": r["id"], "turn": r["turn"], "latence_s": r.get("latency_s"), "cout_usd": r.get("cout_usd"),
                      "brouillons": len(t.get("brouillons", [])), "phrases_retirees": t.get("phrases_retirees", []),
                      "secours": t.get("secours"), "repli_lexical": t.get("repli_lexical"),
                      "garantie_adosses": t.get("garantie_adosses"), "garantie_citations": t.get("garantie_citations"),
                      "erreur": r.get("error")})
    lat = sorted(x["latence_s"] for x in tours if x["latence_s"] is not None)
    out = {"fichier": fichier, "tours": len(tours), "cout_usd": round(sum(x["cout_usd"] or 0 for x in tours), 4),
           "latence_mediane_s": lat[len(lat) // 2] if lat else None, "latence_max_s": lat[-1] if lat else None,
           "reecritures": sum(x["brouillons"] > 1 for x in tours), "secours": [x for x in tours if x["secours"]],
           "c2_declenchements": c2, "c3_signaux_finaux": c3, "citations_des_sources_divergentes": div,
           "par_tour": tours}
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in out.items() if k != "par_tour"},
                     ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
