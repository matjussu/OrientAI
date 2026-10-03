"""Bloc `domaines` d'une fiche (marche M2 des domaines, ordre 2026-10-03-1255 ; contrat débouchés v1.3, section 16 ;
contrat du panneau, trame v1.3).

Lu dans la vue `rangement_lu`, qui ne rend que les rangements `exact_code` ou `valide` affichés par un rattachement
relu (P5 appliqué aux domaines). Une formation sans principal affichable n'a pas de bloc : le front garde alors
l'affichage d'avant (champ `domaine`, 5 valeurs), sans régression. Aucun modèle n'est appelé ; le cerveau ne lit pas
ce bloc avant la marche M3.

Forme : {"principaux": [{"cle", "libelle"}], "secondaires": [{"cle", "libelle"}], "double_diplome": bool}. Un poste
officiel peut porter deux libellés (Matteo 11302 : Mathématique et informatique, affiché Maths et Informatique) ; un
libellé déjà montré par un principal n'est jamais répété en secondaire.
"""
from __future__ import annotations

import json
import sqlite3


def lire(con: sqlite3.Connection, ids: list[str]) -> dict[str, dict | None]:
    """{id: bloc ou None} pour chaque id demandé (None : aucun principal affichable)."""
    if not ids:
        return {}
    marques = ",".join("?" * len(ids))
    lignes: dict[str, list[tuple]] = {i: [] for i in ids}
    for id_, role, ordre, cle, libelle, rang in con.execute(
            f"SELECT id, role, ordre, cle, libelle, rang FROM rangement_lu WHERE id IN ({marques})", ids):
        lignes[id_].append((role, ordre, rang, cle, libelle))
    doubles = {i for i, a in con.execute(f"SELECT noeud_id, attributs_json FROM noeud WHERE noeud_id IN ({marques})",
                                         ids) if a and json.loads(a).get("double_diplome")}
    out: dict[str, dict | None] = {}
    for id_, ls in lignes.items():
        principaux = _uniques(sorted((o, r, c, li) for role, o, r, c, li in ls if role == "principal"))
        if not principaux:
            out[id_] = None
            continue
        vus = {p["cle"] for p in principaux}
        secondaires = [s for s in _uniques(sorted((o, r, c, li) for role, o, r, c, li in ls if role == "secondaire"))
                       if s["cle"] not in vus]
        out[id_] = {"principaux": principaux, "secondaires": secondaires, "double_diplome": id_ in doubles}
    return out


def _uniques(lignes: list[tuple]) -> list[dict]:
    vus, out = set(), []
    for _, _, cle, libelle in lignes:
        if cle not in vus:
            vus.add(cle)
            out.append({"cle": cle, "libelle": libelle})
    return out
