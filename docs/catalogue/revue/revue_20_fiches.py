"""Revue humaine de 20 fiches avant le train 1 (Matteo 15569 ; format de Jarvis du 17/11) : messages Telegram.

Usage : PYTHONPATH=. python docs/catalogue/revue/revue_20_fiches.py <base> <ids.json de session_catalogue> <sortie.txt> [graine]

Tirage stratifié par famille, inchangé depuis la première version (graine 15569 par défaut : le numéro de la demande de
Matteo ; mêmes populations, même ordre, donc mêmes fiches) : licences pro 4, M2 sans ancre 3, neuves du catalogue 2026 3,
chiffres non publiés 2, doubles diplômes 3, poursuites Onisep 3, métiers 2.

Par fiche, en français simple et SANS troncature : ce que c'est (nom, lieu), CE QUI EST NEUF dans sa famille (les lignes
de lire_fiche en détail, ou de metiers, qui portent la nouveauté, nettoyées des renvois [[...]], S1 et « portée »), la
source en clair, l'identifiant. Les sources de l'outil metiers sont ses enregistrements [[f-...]] (Onisep), pas une ligne
« Sources : » : la première version les lisait mal et écrivait « aucune source citée » (revue de Jarvis du 17/11).
4 messages au plus, coupés entre deux fiches. Matteo répond « ok » ou par numéros.
"""
from __future__ import annotations

import json
import random
import re
import sqlite3
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(ICI))
from revue_affichage import familles  # noqa: E402
from src.v2.outils import Outils  # noqa: E402

QUOTAS = {"licences_pro": 4, "m2_sans_ancre": 3, "neuves_catalogue_2026": 3, "chiffres_non_publies": 2,
          "doubles_diplomes": 3, "poursuites_onisep": 3, "metiers": 2}
TITRES = {"licences_pro": "Licence pro", "m2_sans_ancre": "Master, 2e année seule dans ma base",
          "neuves_catalogue_2026": "Nouvelle au catalogue 2026", "chiffres_non_publies": "Sans chiffres publiés",
          "doubles_diplomes": "Double diplôme", "poursuites_onisep": "Poursuites citées par l'Onisep", "metiers": "Métier"}
# Lignes qui portent la nouveauté de chaque famille (début de ligne de lire_fiche en détail).
NEUF = {"licences_pro": ("Insertion (InserSup", "Inscrits"), "m2_sans_ancre": ("Inscrits", "Insertion (InserSup"),
        "neuves_catalogue_2026": ("Candidats ayant postulé", "Places"),
        "chiffres_non_publies": ("Candidats ayant postulé", "Places"),
        "doubles_diplomes": ("Coût", "Droits", "Frais"), "poursuites_onisep": ("Poursuites",)}
# Mots en clair ajoutés à une fiche pour Matteo (décision de Jarvis du 17/11, critère 13655 des doubles licences).
NOTES = {"psup:35165": "En clair : une licence de chimie avec un programme de droit (Parcoursup la range en mention "
                       "Chimie, une seule mention nommée), pas une double licence mal lue."}
SOURCES = {"licences_pro": "ministère de l'Enseignement supérieur (SIES : InserSup, inscrits SISE)",
           "m2_sans_ancre": "ministère de l'Enseignement supérieur (SIES : inscrits SISE)",
           "neuves_catalogue_2026": "catalogue Parcoursup 2026", "chiffres_non_publies": "catalogue Parcoursup 2026",
           "doubles_diplomes": "Parcoursup et barème des droits d'inscription", "poursuites_onisep": "Onisep",
           "metiers": "Onisep (fiche métier)"}


def nettoyer(ligne: str) -> str:
    ligne = re.sub(r"\[\[[a-z]-[0-9a-f]+\]\]\s*", "", ligne)
    ligne = re.sub(r",? ?portée [a-z_]+", "", ligne)
    ligne = re.sub(r", S\d+\)", ")", ligne)
    ligne = re.sub(r" ?\(S\d+\)", "", ligne)
    return ligne.lstrip("- ").strip()


def lignes_neuves(texte: str, debuts: tuple[str, ...]) -> list[str]:
    out = []
    for d in debuts:
        for y in texte.split("\n"):
            if nettoyer(y).startswith(d) and nettoyer(y) not in out:
                out.append(nettoyer(y))
    return out


def court(ligne: str) -> str:
    """Une ligne de lire_fiche en français court : sans sa définition, et pour un chiffre absent sur plusieurs sessions,
    la session la plus récente seule (les suivantes disent la même absence)."""
    nd = re.search(r"Ne dit pas : (.*?)\.?$", ligne)
    ligne = re.split(r"\. Définition : ", ligne)[0]
    ligne = re.sub(r" ; non disponible \(session 20\d\d[^)]*\)", "", ligne)
    ligne = re.sub(r"\(InserSup, promotion ([\d,]+), [^)]*\)", lambda m: f"(InserSup, promotion {m.group(1).replace(',', '-')})",
                   ligne)
    if ligne.startswith("Inscrits") and nd:
        ligne += f" ; Claire précise que ce chiffre ne dit pas : {nd.group(1)[0].lower()}{nd.group(1)[1:]}"
    return ligne


def entree_metier(t: str) -> list[str]:
    out = []
    for y in (nettoyer(z) for z in t.split("\n")):
        if y.startswith("niveau d'accès"):
            out.append("Niveau pour exercer : " + y.split(" : ", 1)[1].split(" (")[0])
        elif y.startswith("Formation minimale"):
            out.append("Formations minimales : " + y.split(" : ", 1)[1].rstrip(" ;:").replace(" ; liste limitée", ""))
        elif y.startswith("Salaire :") or y.startswith("salaire du débutant"):
            out.append("Salaire : " + (y.split(" : ", 1)[1] if y.startswith("salaire") else "pas de chiffre officiel"))
        elif y.startswith("intégrer le marché du travail"):
            out.append("Marché du travail : texte de l'Onisep cité tel quel, non daté par la source")
    return out


def entree(o, con, fam: str, x: str) -> tuple[str, list[str]]:
    if fam == "metiers":
        return f"{x} (métier)", entree_metier(o.executer("metiers", {"metier": x}).texte)
    detail = o.executer("lire_fiche", {"id": x, "detail": True}).texte
    nom = re.sub(r"^\[fiche [^]]+\] ", "", detail.split("\n")[0])
    nom = re.sub(r" \| fiche officielle : \S+", "", nom)
    neuf = [court(y) for y in lignes_neuves(detail, NEUF[fam])]
    if fam == "doubles_diplomes":
        r = con.execute("SELECT specialite FROM formation WHERE id = ?", (x,)).fetchone()
        if r and r[0]:
            neuf.insert(0, f"Mentions lues par nous : {r[0].removeprefix('mentions ')}")
    return nom, neuf


def main(base: Path, ids_json: Path, sortie: Path, graine: int) -> int:
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    fams = familles(con, json.loads(ids_json.read_text(encoding="utf-8")), random.Random(0))   # populations seules
    o = Outils(chemin_base=base, conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_perimetre()
    o.activer_licence_pro()
    rng = random.Random(graine)
    blocs, n = [f"Revue de 20 fiches avant le train 1 (tirage par famille, graine {graine}). Réponds « ok » ou les "
                "numéros qui posent problème."], 0
    for fam, q in QUOTAS.items():
        for x in rng.sample(sorted(fams[fam]["ids"]), q):
            n += 1
            nom, neuf = entree(o, con, fam, x)
            corps = ([NOTES[x]] if x in NOTES else []) + (neuf or ["(rien de neuf affiché pour cette fiche)"])
            blocs.append(f"{n}. [{TITRES[fam]}] {nom}\n" + "\n".join(f"   {y}" for y in corps)
                         + f"\n   Source : {SOURCES[fam]}\n   ({x})")
    messages, courant = [], ""
    for b in blocs:
        if courant and len(courant) + len(b) + 2 > 3900:
            messages.append(courant)
            courant = ""
        courant = f"{courant}\n\n{b}" if courant else b
    messages.append(courant)
    messages = [f"({i}/{len(messages)}) {m}" for i, m in enumerate(messages, 1)]
    sortie.write_text("\n\n=====\n\n".join(messages) + "\n", encoding="utf-8")
    print(len(messages), "messages", [len(m) for m in messages])
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 15569))
