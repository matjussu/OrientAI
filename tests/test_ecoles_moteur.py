"""V3b couche 1, C3 (`src/v2/ecoles.py`) : le catalogue d'outils ne change pas d'un octet (0 caractère ajouté au premier
appel, B473) ; et, sur une base de travail qui porte la couche 1 (`V3B_BASE_TRAVAIL`, chemin d'un fichier sqlite ; sauté
sans elle : aucune construction dans ces tests), les sorties d'outils passent les contrôles de `sorties_v3b.py` et
chaque levier du moteur les fait rougir."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import pytest

from src.v2.outils import catalogue

# Empreintes relevées le 18/11 AVANT C3 (tête 2e322b77), catalogue sérialisé trié : (caractères, sha256[:12]).
AVANT_C3 = {
    "v2w_servi": ((dict(connaissance=True, conversation=True, fil=True, metiers=True, metiers_v06=True, lot_v2=True,
                        eco=True, compact=True, l4=True, memoire=True, licence_pro=True)), 18204, "2a776ce458de"),
    "v2w_liste": ((dict(connaissance=True, conversation=True, fil=True, metiers=True, metiers_v06=True, lot_v2=True,
                        eco=True, compact=True, l4=True, memoire=True, ma_liste=True, licence_pro=True)), 18793,
                  "c22b6698f02d"),
    "base": ({}, 14164, "b7e027a39069"),
}


@pytest.mark.parametrize("nom", sorted(AVANT_C3))
def test_catalogue_inchange_a_l_octet(nom):
    kw, n, sha = AVANT_C3[nom]
    s = json.dumps(catalogue(**kw), ensure_ascii=False, sort_keys=True)
    assert (len(s), hashlib.sha256(s.encode()).hexdigest()[:12]) == (n, sha)


BASE = os.environ.get("V3B_BASE_TRAVAIL")
avec_base = pytest.mark.skipif(not BASE or not Path(BASE).is_file(), reason="V3B_BASE_TRAVAIL absente (aucune construction)")


@pytest.fixture(scope="module")
def outils():
    from src.eval.couverture.acces import outils_servis
    return outils_servis(BASE)


def jouer(o, nom, args):
    from src.v2.pipeline import EtatConversation
    return o.executer(nom, json.dumps(args, ensure_ascii=False), EtatConversation())


@avec_base
def test_fiche_d_ecole_suit_la_fiche_type(outils, monkeypatch):
    from src.eval.couverture import sorties_v3b as S
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = jouer(outils, "lire_fiche", {"id": "psup:26156"}).texte
    assert "On y entre après le bac, pour 4 ans" in t and "même valeur qu'une licence" in t
    assert S.mots(t) == [] and S.entree(t.replace("- ", "")) == [] and S.epreuves(t.replace("- ", "")) == []


@avec_base
def test_bloc_licence_a_part_et_liste_intacte(outils, monkeypatch):
    from src.eval.couverture import sorties_v3b as S
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    args = {"types": ["licence"], "communes": ["Cergy"], "intitule_contient": "économie gestion"}
    apres = jouer(outils, "chercher_formations", args).texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "jointure_ecole_eteinte")
    avant = jouer(outils, "chercher_formations", args).texte
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2")
    types = {i: (v.get("ecole_rncp_type") or (None, None))[1] for i, v in outils.ecole_val.items()}
    portes = {i: x["porte"] for i, x in outils.ecoles.items()}
    assert S.bloc(avant, apres, types, portes) == []
    assert "psup:26156" in apres.split(S.TETE_BLOC_LICENCE)[1]        # le bachelor de l'ESSEC, dans le bloc (cas D4)
    # Témoin d'absence de la conception : une licence de maths à Clermont-Ferrand n'appelle aucun bloc.
    maths = jouer(outils, "chercher_formations", {"types": ["licence"], "communes": ["Clermont-Ferrand"],
                                                  "intitule_contient": "mathématiques"}).texte
    assert S.TETE_BLOC_LICENCE not in maths


@avec_base
def test_concours_trouvable(outils, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    assert "concours:sesame" in jouer(outils, "trouver_formation", {"texte": "concours Sésame"}).texte
    assert "concours:bce" in jouer(outils, "chercher_connaissance", {"question": "c'est quoi la BCE"}).texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "concours_ignores")
    assert "concours:sesame" not in jouer(outils, "trouver_formation", {"texte": "concours Sésame"}).texte


@avec_base
@pytest.mark.parametrize("levier,controle", [("mot_reconnue", "mots"), ("bloc_melange", "bloc")])
def test_leviers_du_moteur(outils, monkeypatch, levier, controle):
    from src.eval.couverture import sorties_v3b as S
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", levier)
    if controle == "mots":
        assert S.mots(jouer(outils, "lire_fiche", {"id": "psup:26156"}).texte)
    else:
        args = {"types": ["licence"], "communes": ["Cergy"], "intitule_contient": "économie gestion"}
        apres = jouer(outils, "chercher_formations", args).texte
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "jointure_ecole_eteinte")
        avant = jouer(outils, "chercher_formations", args).texte
        types = {i: (v.get("ecole_rncp_type") or (None, None))[1] for i, v in outils.ecole_val.items()}
        assert S.bloc(avant, apres, types, {})
