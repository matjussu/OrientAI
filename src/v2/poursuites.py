"""Poursuites d'études citées par l'Onisep, lues pour une fiche (vague 2, GO de Jarvis du 16/11, Matteo : « le manque n°1
des étudiants »). Conception : docs/catalogue/CONCEPTION-V2-poursuites-onisep.md, section 4.

Les liens `poursuite_onisep` (src/collect/graphe_poursuites_onisep.py) vont d'un diplôme national à un autre. Une fiche
les atteint par son lien `releve_de` vers son diplôme national. Le rendu attribue à l'Onisep, dit « au niveau national »
et « sans garantie d'admission », et ne dit jamais qu'un établissement les propose (`poursuite_site` reste le seul
rendu « selon l'université »). Rien quand la base n'a aucun lien de cette nature : le moteur reste à l'octet sur une
base d'avant la vague 2.

Levier de falsification (jamais en usage normal) : ORIENTIA_SABOTAGE_V2=poursuites_sans_attribution retire
l'attribution et la réserve ; le test de rendu doit rougir.
"""
from __future__ import annotations

import os
import sqlite3

SOURCE = "onisep_ideo_fiches_formations"
NATURE = "poursuite_onisep"
EN_TETE = "Poursuites d'études citées par l'Onisep après ce diplôme"
RESERVE = "au niveau national ; aucune n'est une garantie d'admission"


def lire(con: sqlite3.Connection, fid: str, statuts: tuple, licences: tuple) -> list[dict]:
    """Une entrée par poursuite : diplôme de départ, libellé Onisep verbatim de l'arrivée, nœud d'arrivée, nombre de
    fiches de la base reliées à l'arrivée."""
    ps, pl = ", ".join("?" * len(statuts)), ", ".join("?" * len(licences))
    lignes = con.execute(
        f"SELECT d.libelle, l.vers, l.preuve FROM lien r JOIN lien l ON l.de = r.vers AND l.nature = ? "
        f"JOIN noeud d ON d.noeud_id = r.vers JOIN source s ON s.source_id = l.source_id "
        f"WHERE r.de = ? AND r.nature = 'releve_de' AND r.statut IN ({ps}) AND l.statut IN ({ps}) "
        f"AND s.licence_statut IN ({pl}) ORDER BY d.libelle, l.preuve",
        (NATURE, fid, *statuts, *statuts, *licences)).fetchall()
    out = []
    for depart, vers, preuve in lignes:
        texte = (preuve or "").split(" : ", 1)[-1]
        n = con.execute(f"SELECT count(DISTINCT r.de) FROM lien r JOIN formation f ON f.id = r.de "
                        f"WHERE r.vers = ? AND r.nature = 'releve_de' AND r.statut IN ({ps})", (vers, *statuts)).fetchone()[0]
        out.append({"depart": depart, "vers": vers, "libelle": texte, "fiches": n})
    return out


def rendre(poursuites: list[dict], detail: bool, renvoi: str) -> list[str]:
    if not poursuites:
        return []
    sans = os.environ.get("ORIENTIA_SABOTAGE_V2") == "poursuites_sans_attribution"
    tete = "Poursuites d'études possibles" if sans else EN_TETE
    reserve = "" if sans else f" ({RESERVE}, {renvoi})"
    if not detail:
        return [f"- {tete} : {len(poursuites)}{reserve} ; la liste avec lire_fiche detail=true"]
    par_depart: dict[str, list[dict]] = {}
    for p in poursuites:
        par_depart.setdefault(p["depart"], []).append(p)
    lignes = []
    for depart, ps in par_depart.items():
        items = " ; ".join(f"{p['libelle']} ({p['fiches']} fiche{'s' if p['fiches'] > 1 else ''} en base)"
                           if p["fiches"] else p["libelle"] for p in ps)
        lignes.append(f"- {tete} ({depart}){reserve} : {items}")
    return lignes
