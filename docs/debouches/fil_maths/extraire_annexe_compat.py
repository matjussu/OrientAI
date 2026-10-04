"""Paires (mention de licence, mention de master) de l'annexe de l'arrêté du 29 juin 2026 (fil des maths, F1).

    <venv jetable>/bin/pip install pdfplumber==0.11.4
    <venv jetable>/bin/python docs/debouches/fil_maths/extraire_annexe_compat.py

Outil de RELEVÉ, pas de construction : pdfplumber n'est pas une dépendance du projet. La construction de la base lit
seulement le CSV écrit ici (`data/reference/debouches/sources/compat_licence_master_2026.csv`), dont le sha est dans
`sources/releves.json` à côté de celui du PDF.

Entrée : le PDF de l'annexe, BO ESR n° 29 du 16/07/2026 (arrêté du 29/06/2026, NOR ESRS2616441A), téléchargé le
03/10/2026 depuis https://www.enseignementsup-recherche.gouv.fr/sites/default/files/ensup441_annexe.ok_.pdf.pdf ; sha
vérifié ci-dessous. Rapport de relevé : `~/projets/_orientai-ref/fil-maths/f0/RAPPORT-F0.md` (hors dépôt).

Méthode, par position (mesure du 03/10 : `extract_tables` de pdfplumber rend 3 361 lignes à une seule colonne sur
4 611, inutilisable). Le PDF dessine ses bordures en rectangles pleins :
- un filet horizontal qui part de la marge gauche (x0 < 30) traverse les deux colonnes : il sépare deux licences ;
- un filet horizontal qui part de la colonne de droite (x0 ~ 120) sépare deux masters ;
- la colonne de gauche s'arrête à x ~ 119,5.
Une licence coupée par un saut de page n'a pas de filet pleine largeur en haut de la page suivante : ses masters
continuent la dernière licence de la page précédente.

Contrôles bloquants : sha du PDF ; ligne de master vide ; bloc sans nom ; mot hors grille ; témoin positif
(Mathématiques -> Mathématiques et applications) ; témoin négatif (Mathématiques -> Droit public). Second instrument
(03/10) : `pdftotext -layout` rend les mêmes 26 lignes du bloc Mathématiques, page 52, dans le même ordre.

Sortie : une ligne par ligne du PDF, doublons du texte compris (le texte officiel écrit parfois deux fois la même
paire, et « Science politique » y forme deux blocs) ; colonnes licence, master (libellés tels qu'imprimés, coupures
de ligne rejointes par une espace), page, rang (ordre dans le PDF).
"""
from __future__ import annotations

import csv
import hashlib
from pathlib import Path

import pdfplumber

RACINE = Path(__file__).resolve().parents[3]
SOURCES = RACINE / "data/reference/debouches/sources"
PDF = SOURCES / "bo_esr_2026_29_annexe_compat_licence_master.pdf"
SORTIE = SOURCES / "compat_licence_master_2026.csv"
SHA_PDF = "91567a64e36ade1af9db2b79e79ba2e9cd99f9f56a6166aa1d1a62fd539add00"
X_COLONNE = 119.5        # filet vertical entre les deux colonnes (mesuré : 119,5 à 120,2 sur les pages 1 et 3)
X_PLEINE_LARGEUR = 30.0  # un filet qui commence avant ce x traverse la colonne des licences
ENTETES = {"ANNEXE", "Mention licence", "Liste des mentions de master compatibles"}


class Echec(RuntimeError):
    pass


def texte(mots: list[dict]) -> str:
    return " ".join(m["text"] for m in sorted(mots, key=lambda m: (round(m["top"]), m["x0"]))).strip()


def lire() -> list[dict]:
    if hashlib.sha256(PDF.read_bytes()).hexdigest() != SHA_PDF:
        raise Echec("PDF différent de celui relevé le 03/10")
    blocs: list[tuple[str, list[tuple[str, int]]]] = []
    nom: str | None = None
    masters: list[tuple[str, int]] = []

    def fermer() -> None:
        nonlocal nom, masters
        if masters or nom:
            if not nom:
                raise Echec(f"bloc sans nom de licence, masters : {masters[:3]}")
            if not masters:
                raise Echec(f"licence sans master : {nom}")
            blocs.append((nom, masters))
        nom, masters = None, []

    with pdfplumber.open(PDF) as pdf:
        for n, page in enumerate(pdf.pages, start=1):
            f = sorted((r for r in page.rects if (r["bottom"] - r["top"]) < 2 and (r["x1"] - r["x0"]) > 400),
                       key=lambda r: r["top"])
            if len(f) < 2:
                raise Echec(f"page {n} : moins de deux filets")
            mots = page.extract_words()
            utilises: set[int] = set()
            for haut, bas in zip(f, f[1:]):
                # Intervalle semi-ouvert [haut du filet, haut du filet suivant) : un mot dont le centre tombe SUR un
                # filet appartient à la ligne du dessous (mesure du 03/10 : « Cinéma et audiovisuel », page 7, centre
                # à y=539,2 dans le filet 538,9-539,6, était perdu avec l'intervalle entre filets).
                y0, y1 = haut["top"], bas["top"]
                if haut["x0"] < X_PLEINE_LARGEUR:
                    fermer()
                dans = [i for i, m in enumerate(mots) if y0 <= (m["top"] + m["bottom"]) / 2 < y1]
                utilises.update(dans)
                tg = texte([mots[i] for i in dans if mots[i]["x1"] <= X_COLONNE + 1])
                td = texte([mots[i] for i in dans if mots[i]["x0"] >= X_COLONNE])
                if tg in ENTETES or td in ENTETES or tg.startswith(("ANNEXE", "LISTE")):
                    continue
                if not td:
                    raise Echec(f"page {n} : ligne de master vide entre y={y0:.1f} et {y1:.1f} (gauche : {tg!r})")
                masters.append((td, n))
                if tg:
                    nom = f"{nom} {tg}" if nom else tg
            hors = [mots[i]["text"] for i in range(len(mots)) if i not in utilises
                    and f[0]["top"] <= mots[i]["top"] <= f[-1]["bottom"]]
            if hors:
                raise Echec(f"page {n} : mots hors intervalles : {hors[:5]}")
        fermer()
    lignes = []
    for licence, ms in blocs:
        for master, page in ms:
            lignes.append({"licence": licence, "master": master, "page": page, "rang": len(lignes) + 1})
    paires = {(x["licence"], x["master"]) for x in lignes}
    if ("Mathématiques", "Mathématiques et applications") not in paires:
        raise Echec("témoin positif absent : Mathématiques -> Mathématiques et applications")
    if ("Mathématiques", "Droit public") in paires:
        raise Echec("témoin négatif présent : Mathématiques -> Droit public")
    return lignes


def main() -> None:
    lignes = lire()
    with SORTIE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["licence", "master", "page", "rang"], delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    print(f"{SORTIE.relative_to(RACINE)} : {len(lignes)} lignes, {len({(x['licence'], x['master']) for x in lignes})} "
          f"paires distinctes, {len({x['licence'] for x in lignes})} licences ; sha256 "
          f"{hashlib.sha256(SORTIE.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
