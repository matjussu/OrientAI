"""Relevé des mots des réponses de Claire absents d'un lexique français tiré des textes officiels du dépôt
(fiches Onisep textualisées, pages de procédure, libellés et textes de la base servie, consigne v12, phrases
d'attente). Un mot absent n'est pas une faute : c'est un candidat, revu à la main dans RAPPORT.md, section 5.
Usage : python3 fautes.py reponses.json > fautes_candidats.json"""
import json, re, sqlite3, sys, collections
from pathlib import Path

MOTEUR = Path.home() / "projets/clairiere/moteur"
BASE = Path.home() / "projets/clairiere/ref/train-verite-2026-12-01/base/base_etape_c.sqlite"
MOT = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿœŒ]+(?:['’-][A-Za-zÀ-ÖØ-öø-ÿœŒ]+)*")


def mots(texte: str) -> list[str]:
    return [m.lower() for m in MOT.findall(texte)]


def lexique() -> set[str]:
    lex: set[str] = set()
    for dossier in (MOTEUR / "data/textualized", MOTEUR / "data/procedures/copies"):
        for p in dossier.glob("*"):
            if p.is_file():
                lex.update(mots(p.read_text(encoding="utf-8", errors="ignore")))
    # Textes du dépôt écrits à la main (docs en français), hors ce lot (qui cite les fautes relevées), et
    # messages des élèves joués (Mistral Large 4, Vibe) : un mot qu'ils écrivent aussi est un mot courant.
    for p in (Path(__file__).resolve().parents[2]).rglob("*.md"):
        if "verite" not in p.parts and "archive" not in p.parts:
            lex.update(mots(p.read_text(encoding="utf-8", errors="ignore")))
    sortie = Path.home() / "projets/clairiere/ref/seance-simulee-2026-12-01/sortie"
    for e in ("emma", "hugo", "ines", "karim", "lea", "manon", "sarah", "theo", "yanis"):
        for l in (sortie / e / "journal.jsonl").open(encoding="utf-8"):
            d = json.loads(l)
            if d.get("qui") not in ("pont", "seance", "animateur"):
                lex.update(mots(d.get("texte") or ""))
    for p in (MOTEUR / "docs/cerveau/v2").glob("prompt_conseiller_v12.txt"):
        lex.update(mots(p.read_text(encoding="utf-8")))
    con = sqlite3.connect(BASE)
    for table, cols in (("formation", None), ("valeur", ["valeur_texte"]), ("champ", ["libelle"]),
                        ("noeud", ["libelle"]), ("commune", ["nom"])):
        noms = cols or [c[1] for c in con.execute(f"PRAGMA table_info({table})") if c[2].upper() == "TEXT"]
        for c in noms:
            for (v,) in con.execute(f"SELECT {c} FROM {table} WHERE {c} IS NOT NULL"):
                lex.update(mots(str(v)))
    return lex


def decouper(m: str) -> list[str]:
    return [x for x in re.split(r"['’-]", m) if x]


if __name__ == "__main__":
    R = json.load(open(sys.argv[1], encoding="utf-8"))
    lex = lexique()
    vus = collections.defaultdict(list)
    for r in R:
        for m in mots(r["reponse"]):
            if m in lex or all(x in lex for x in decouper(m)) or len(m) < 3:
                continue
            i = r["reponse"].lower().find(m)
            vus[m].append({"eleve": r["eleve"], "t": r["t"], "contexte": r["reponse"][max(0, i - 50): i + 50]})
    print(json.dumps({"lexique": len(lex), "candidats": {m: v for m, v in sorted(vus.items())}},
                     ensure_ascii=False, indent=1))
