"""B725 (ordre 2026-11-30-0820) : un prix écrit sur une ligne de bloc d'école est déclaré au vérificateur, avec son
unité et l'id de sa ligne. Les trois blocs : `bloc_ecoles`, `bloc_d4` (licence et master), part réservée de B589
(`bloc_ecoles_de_la_liste`). Mesure d'origine : banc du 24/11, Q08, 0 prix adossé sur 3 ; rejeu sans modèle du 30/11
(docs/couverture/train-2026-12-01/RAPPORT.md, section B725). Base de travail par `V3B_BASE_TRAVAIL`, comme
`test_ecoles_moteur.py` ; sauté sans elle. Levier `prix_blocs_non_declares` : rien n'est déclaré, le contrôle rougit."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pytest

BASE = os.environ.get("V3B_BASE_TRAVAIL")
avec_base = pytest.mark.skipif(not BASE or not Path(BASE).is_file(), reason="V3B_BASE_TRAVAIL absente (aucune construction)")

# (bloc, outil, arguments) : un appel par bloc ; la tête du bloc est lue dans `ecoles`, jamais recopiée.
APPELS = [
    ("TETE_ECOLES", "chercher_formations", {"communes": ["Lyon"]}),
    ("TETE_BLOC_LICENCE", "chercher_formations", {"types": ["licence"], "communes": ["Cergy"],
                                                  "intitule_contient": "économie gestion"}),
    ("TETE_BLOC_MASTER", "chercher_masters", {"mention_contient": "management"}),
    ("TETE_FICHES_LISTE", "chercher_formations", {"limite": 20, "types": ["dn_made", "dna", "ecole_art"]}),
]
MONTANT = re.compile(r"(\d{1,3}(?:[\s  ]\d{3})*) euros")


@pytest.fixture(scope="module")
def outils():
    from src.eval.couverture.acces import outils_servis
    return outils_servis(BASE)


def jouer(o, nom, args):
    from src.v2.pipeline import EtatConversation
    return o.executer(nom, json.dumps(args, ensure_ascii=False), EtatConversation())


def lignes_du_bloc(texte: str, tete: str) -> list[str]:
    assert tete in texte, f"bloc absent : {tete[:40]}"
    out = []
    for ligne in texte.split(tete, 1)[1].split("\n")[1:]:
        if not ligne.startswith("- ["):
            break
        out.append(ligne)
    return out


def prix_non_declares(o, tete_nom: str, nom: str, args: dict) -> tuple[int, list]:
    """(nombre de montants écrits dans les prix du bloc, ceux qui ne sont pas déclarés pour l'id de leur ligne)."""
    from src.v2 import ecoles as ec
    r = jouer(o, nom, args)
    declares = {(v["id"], v["valeur"]) for v in r.valeurs if v["unite"] == "eur"}
    vus, manque = 0, []
    for ligne in lignes_du_bloc(r.texte, getattr(ec, tete_nom)):
        fid = ligne[3:ligne.index("]")]
        prix = ligne[ligne.index("prix"):] if "prix" in ligne else ""
        for m in MONTANT.finditer(prix):
            vus += 1
            n = float(re.sub(r"\s", "", m.group(1)))
            if (fid, n) not in declares:
                manque.append((fid, n))
    return vus, manque


@avec_base
@pytest.mark.parametrize("tete_nom,nom,args", APPELS, ids=[a[0] for a in APPELS])
def test_prix_des_blocs_declares(outils, monkeypatch, tete_nom, nom, args):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    vus, manque = prix_non_declares(outils, tete_nom, nom, args)
    assert vus >= 2, "aucun prix lu dans le bloc : le contrôle ne porterait sur rien"
    assert manque == []
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "prix_blocs_non_declares")
    vus_l, manque_l = prix_non_declares(outils, tete_nom, nom, args)
    assert vus_l == vus and len(manque_l) == vus


@avec_base
def test_libelle_suit_la_forme_du_prix(outils, monkeypatch):
    """Le libellé déclaré dit la période écrite : « par an » pour un prix moyen par an, « cursus » pour une fourchette,
    « 1re année » pour le prix de la seule 1re année. Fiches lues dans la base, une par forme."""
    from src.v2 import ecoles as ec
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    attendu = {"psup:26291": ["Prix par an, environ (selon l'Onisep)"],
               "psup:26203": ["Prix du cursus, borne basse (selon l'Onisep)", "Prix du cursus, borne haute (selon l'Onisep)"],
               "psup:12047": ["Prix de la 1re année (selon l'Onisep)"]}
    for fid, libs in attendu.items():
        assert [v["libelle"] for v in ec.valeurs_prix_court(outils, fid)] == libs
    assert [v["valeur"] for v in ec.valeurs_prix_court(outils, "psup:26203")] == [32600.0, 60400.0]
