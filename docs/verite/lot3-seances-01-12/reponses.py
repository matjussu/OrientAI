"""Extrait, pour les 9 séances du 01/12, le texte de chaque réponse de Claire tel que le pont l'a lu à l'écran
(du texte de la question jusqu'au champ de saisie), sans doublon. Usage : python3 reponses.py > reponses.json"""
import json
from pathlib import Path
SORTIE = Path.home() / "projets/clairiere/ref/seance-simulee-2026-12-01/sortie"
ELEVES = ["emma", "hugo", "ines", "karim", "lea", "manon", "sarah", "theo", "yanis"]


def reponses(eleve: str) -> list[dict]:
    out = []
    for l in (SORTIE / eleve / "journal.jsonl").open(encoding="utf-8"):
        d = json.loads(l)
        if d.get("qui") != "pont" or d.get("geste") != "question":
            continue
        r = d.get("resultat") or {}
        t, q = r.get("texte") or "", (d.get("arg") or "").strip()
        i = t.rfind(q[:60]) if q else -1
        if i < 0:
            continue
        corps = t[i + len(q):]
        fin = corps.find("[champ :")
        out.append({"eleve": eleve, "t": d["t"], "question": q, "duree_s": r.get("duree_s"),
                    "reponse": (corps[:fin] if fin >= 0 else corps).strip(), "attente": r.get("attente") or []})
    return out


if __name__ == "__main__":
    print(json.dumps([x for e in ELEVES for x in reponses(e)], ensure_ascii=False, indent=1))
