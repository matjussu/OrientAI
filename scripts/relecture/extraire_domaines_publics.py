"""Les domaines des liens que Claire peut citer, extraits de ses propres sources (ordre 2026-11-13-0921, règle 13 iii :
une liste s'extrait de sa source par un script, jamais tapée).

Un lien vers l'un de ces domaines n'est pas un identifiant de l'élève : le caviardage le garde (`src/relecture/caviardage.py`,
`lien_public`). Les réseaux sociaux sont exclus, même s'ils apparaissaient un jour dans une source : un lien de profil
y désigne une personne.

Sources lues : le corpus des procédures (`data/procedures/`), les chaînes de `src/v2/*.json`, et la base C servie
(`source.url`, `formation.lien_officiel`). Domaine = les deux derniers niveaux du nom d'hôte (`www.onisep.fr` -> `onisep.fr`).

Usage : python -m scripts.relecture.extraire_domaines_publics [--base data/processed/base_etape_c.sqlite]
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import re
import sqlite3
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "src/relecture/domaines_publics.json"
SOCIAUX = frozenset(("youtube.com", "youtu.be", "facebook.com", "instagram.com", "linkedin.com", "tiktok.com", "twitter.com",
                     "x.com", "snapchat.com", "discord.gg", "discord.com", "twitch.tv", "github.com", "medium.com"))
HOTE = re.compile(r"https?://([A-Za-z0-9.-]+)")


def domaine(hote: str) -> str:
    return ".".join(hote.lower().rstrip(".").split(".")[-2:])


def extraire(base: Path) -> tuple[list[str], dict]:
    fichiers = sorted(set(glob.glob(str(RACINE / "data/procedures/**/*.json*"), recursive=True)
                          + glob.glob(str(RACINE / "src/v2/*.json"))))
    if not fichiers:
        raise SystemExit("aucune source lue")       # une liste extraite de zéro fichier ne prouve rien (règle 9)
    domaines: set[str] = set()
    for f in fichiers:
        domaines |= {domaine(h) for h in HOTE.findall(Path(f).read_text(encoding="utf-8"))}
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    for table, col in (("source", "url"), ("formation", "lien_officiel")):
        for (u,) in con.execute(f"SELECT {col} FROM {table} WHERE {col} IS NOT NULL"):
            domaines |= {domaine(h) for h in HOTE.findall(u)}
    domaines -= SOCIAUX
    # La base se désigne par son empreinte de fichier (celle de /health, `base_sha_fichier`), pas par son chemin local.
    entrees = {"fichiers_lus": len(fichiers), "base_sha_fichier": hashlib.sha256(base.read_bytes()).hexdigest()[:12]}
    return sorted(d for d in domaines if "." in d), entrees


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=str(RACINE / "data/processed/base_etape_c.sqlite"))
    a = ap.parse_args()
    domaines, entrees = extraire(Path(a.base))
    SORTIE.write_text(json.dumps({"_": "Domaines des liens que Claire peut citer, extraits de ses sources par "
                                       "scripts/relecture/extraire_domaines_publics.py ; réseaux sociaux exclus. Ne pas éditer à la main.",
                                  "entrees": entrees, "domaines": domaines}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(domaines), "domaines ->", SORTIE.relative_to(RACINE))


if __name__ == "__main__":
    main()
