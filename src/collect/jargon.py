"""M19 de la relecture de la prod (docs/catalogue/revue/relecture-prod/M19.md) : aucun texte que la base montre au
modèle ne parle de notre collecte.

Mesure du 18/11 sur la base servie 0cf2d76283bc (train 1), en lecture seule : 9 définitions de champ et 11 raisons
d'absence portaient un mot de notre cuisine (« table insertion_ligne », « jeu Parcoursup », « page publique non relevée »,
« étape B-1 », « UAI », « cartographie », « mesure du 17/11 », « ordre 2026-10-10-0815 », « panel », « collectées ») ;
la plus répandue, « page publique non relevée », sur 29 826 fiches. Claire les recopiait, et l'élève lisait « la
formation n'a pas de page » là où nous n'avions pas lu la page.

Le contrôle T-JARGON (`controler`) lit dans la base écrite les colonnes que le moteur montre : `champ` (libellé,
définition, « ne dit pas »), `valeur.raison`, `lien.raison_affichee`, `alternance_lien.precision`. Il ne lit pas
`compatibilite_domaine.note` ni `indicateur.definition` : aucun code de `src/v2` ni de `src/api` ne les lit (grep du
18/11). Les mots sont pris en mots entiers : « tableau », « comptable » ou « enjeu » passent. « relevé le <date> » des
millésimes n'est pas visé : c'est une date, pas un état de la collecte (la colonne `millesime` n'est pas lue ici)."""
from __future__ import annotations

import re
import sqlite3

# Un motif par mot interne ; le nom sert au message de la faute.
MOTS = {
    "table": r"\btables?\b",
    "insertion_ligne": r"insertion_ligne",
    "jeu": r"\bjeux?\b",
    "non relevé": r"\bnon relevée?s?\b",
    "au relevé": r"\bau relevé\b",
    "étape B": r"\bétape B",
    "UAI": r"\bUAI\b",
    "cartographie": r"\bcartographie\b",
    "mesure du": r"\bmesure du\b",
    "mesuré le": r"\bmesurée?s? (?:le|du|sur)\b",
    "sondé le": r"\bsondée?s? le\b",
    "ordre": r"\bordre \d{4}-",
    "lot": r"\blot [A-Z0-9]",
    "collecté": r"\bcollectée?s?\b",
    "panel": r"\bpanel\b",
}
_MOTIF = re.compile("|".join(f"(?P<m{i}>{m})" for i, m in enumerate(MOTS.values())), re.I)
_NOMS = list(MOTS)

# (table, colonne) que le moteur montre ; la table champ est lue sur ses trois colonnes de texte.
COLONNES = (("champ", "libelle"), ("champ", "definition"), ("champ", "ne_dit_pas"), ("valeur", "raison"),
            ("lien", "raison_affichee"), ("alternance_lien", "precision"))


def mots_internes(texte: str | None) -> list[str]:
    """Les mots internes que porte `texte` (vide s'il n'en porte aucun)."""
    if not texte:
        return []
    return sorted({_NOMS[int(k[1:])] for m in _MOTIF.finditer(texte) for k, v in m.groupdict().items() if v})


def controler(con: sqlite3.Connection) -> dict[str, list[tuple]]:
    """T-JARGON : une faute par texte distinct qui porte un mot interne, avec son nombre de lignes. Une base sans aucune
    ligne dans ces colonnes est une faute aussi : une preuve sur zéro texte ne prouve rien."""
    fautes, vus = [], 0
    tables = {t for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view')")}
    for table, col in COLONNES:
        if table not in tables:
            continue
        for texte, n in con.execute(f"SELECT {col}, count(*) FROM {table} WHERE {col} IS NOT NULL GROUP BY {col}"):
            vus += 1
            mots = mots_internes(texte)
            if mots:
                fautes.append((f"{table}.{col}", ", ".join(mots), n, texte[:160]))
    if not vus:
        fautes.append(("*", "aucun texte montré au modèle n'a été lu"))
    return {"T-JARGON": fautes} if fautes else {}


def saboter(con: sqlite3.Connection) -> None:
    """Levier `ORIENTIA_SABOTAGE_C=jargon_affiche` : une raison d'absence remise à son texte d'avant M19, sur une seule
    ligne ; T-JARGON doit refuser la base."""
    rowid = con.execute("SELECT rowid FROM valeur WHERE raison IS NOT NULL ORDER BY rowid LIMIT 1").fetchone()[0]
    con.execute("UPDATE valeur SET raison = 'page publique non relevée' WHERE rowid = ?", (rowid,))
