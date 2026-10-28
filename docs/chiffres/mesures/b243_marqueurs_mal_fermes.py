"""B243 : marqueurs de formation mal fermés laissés dans les réponses servies (« [[mm:X] », « [psup:X] »). Compte sur
les archives d'octobre (réponses servies, `answer`, et réponses des éclaireurs `reponse`), avant tout correctif. 0 USD.
Usage : python docs/chiffres/mesures/b243_marqueurs_mal_fermes.py
"""
import json
import re
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
ID = r"(?:psup|psup_app|mm):[A-Za-z0-9_.-]+"
RESTE = re.compile(rf"\[{{1,2}}{ID}\]{{0,2}}")


def textes():
    for p in sorted((RACINE / "results").rglob("*.json*")):
        if "2026-10" not in str(p) or p.stat().st_size > 200_000_000:
            continue
        brut = p.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r'"(?:answer|reponse)": "((?:[^"\\]|\\.)*)"', brut):
            yield str(p.relative_to(RACINE)), json.loads(f'"{m.group(1)}"')


def main() -> int:
    n, exemples, vus = Counter(), [], set()
    for f, t in textes():
        if t in vus:
            continue
        vus.add(t)
        n["reponses"] += 1
        for m in RESTE.finditer(t):
            if re.fullmatch(rf"\[\[{ID}\]\]", m.group(0)):
                continue            # marqueur bien formé (fichiers qui gardent le texte brut du modèle)
            n["restes"] += 1
            n[m.group(0)[:2] + "..." + m.group(0)[-2:]] += 1
            if len(exemples) < 15:
                exemples.append((f, t[max(0, m.start() - 60):m.end() + 20]))
    print(json.dumps(n, ensure_ascii=False))
    for e in exemples:
        print(e)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
