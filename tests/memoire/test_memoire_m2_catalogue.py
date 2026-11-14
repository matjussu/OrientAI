"""Lot M2, catalogues de la v2w (CONTRAT-memoire v1.4, 5.5.5 ; PLAN-MOTEUR 4 bis) : deux catalogues, l'un et l'autre
figés ; `ma_liste` seulement mémoire allumée et liste lue (M-L5). Aucun modèle, aucune base."""
from __future__ import annotations

import hashlib
import json

import pytest

from src.v2 import outils as o
from src.v2.pipeline import EtatConversation, Pipeline

PARAMS_V2V = dict(connaissance=True, conversation=True, fil=True, metiers=True, metiers_v06=True, lot_v2=True, eco=True,
                  compact=True, l4=True)


def _sha(cat) -> str:
    return hashlib.sha256(json.dumps(cat, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def test_catalogue_v2v_inchange_a_l_octet():
    # Relevé le 14/11 sur `git archive` de 711e7e97 (avant le code du lot M2) : même empreinte sur l'arbre du lot.
    assert _sha(o.catalogue(**PARAMS_V2V)) == "a16c3b6a84c3c6feac8036ce9859b88ffa4fad9a2cb117161807728b5b0e2faf"


def test_catalogue_v2w_change_le_seul_schema_du_profil():
    avant = {f["function"]["name"]: f for f in o.catalogue(**PARAMS_V2V)}
    apres = {f["function"]["name"]: f for f in o.catalogue(**PARAMS_V2V, memoire=True)}
    assert list(avant) == list(apres)
    assert [n for n in avant if avant[n] != apres[n]] == ["mettre_a_jour_profil"]
    props = apres["mettre_a_jour_profil"]["function"]["parameters"]["properties"]
    assert {"projet", "voeux", "oublier"} <= set(props)


def test_catalogue_v2w_avec_liste_ajoute_ma_liste_a_la_fin():
    sans = o.catalogue(**PARAMS_V2V, memoire=True)
    avec = o.catalogue(**PARAMS_V2V, memoire=True, ma_liste=True)
    assert avec[:-1] == sans and avec[-1]["function"]["name"] == "ma_liste"
    assert o.catalogue(**PARAMS_V2V, ma_liste=True) == o.catalogue(**PARAMS_V2V)     # sans mémoire, jamais


class _Outils:
    """Le strict nécessaire de `Outils` pour ouvrir la mémoire d'un tour, sans base."""
    conversation = fil = metiers_actif = metiers_v06 = lot_v2 = l4 = memoire = True
    perimetre = None
    par_id: dict = {}


def _pipeline() -> Pipeline:
    return Pipeline(client=None, outils=_Outils(), classifieur=object(), connaissance=True, conversation=True, fil=True,
                    metiers=True, sources_par_lien=True, routeur_v2j=True, compact=True, memoire=True)


@pytest.mark.parametrize("memoire, offert", [
    ({"v": 1, "allumee": True, "liste": ["psup:8343"]}, True),
    ({"v": 1, "allumee": False, "reprise": None}, False),          # M-L5 : mémoire éteinte, l'outil n'est pas offert
    ({"v": 1, "allumee": True}, False),                            # liste non lue
    ({}, False),                                                    # sans mémoire (sans compte, interrupteur coupé)
])
def test_m_l5_ma_liste_offerte_seulement_memoire_allumee_et_liste_lue(memoire, offert, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_MEMOIRE", raising=False)
    p, etat = _pipeline(), EtatConversation()
    p._ouvrir_memoire("ajoute-la à ma liste", etat, {k: v for k, v in memoire.items() if v is not None})
    noms = [f["function"]["name"] for f in p._catalogue_tour]
    assert ("ma_liste" in noms) is offert and etat.tour_memoire.liste_offerte is offert


def test_levier_liste_sans_garde_rougit_m_l5(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", "liste_sans_garde")
    p, etat = _pipeline(), EtatConversation()
    p._ouvrir_memoire("ajoute-la à ma liste", etat, {"v": 1, "allumee": False})
    assert "ma_liste" in [f["function"]["name"] for f in p._catalogue_tour]


def test_memoire_exige_des_outils_actives():
    class Sans(_Outils):
        memoire = False
    with pytest.raises(ValueError, match="activer_memoire"):
        Pipeline(client=None, outils=Sans(), classifieur=object(), connaissance=True, conversation=True, memoire=True)


def test_b407_un_chiffre_dit_avant_une_perte_d_etat_reste_celui_de_l_eleve():
    """B407 : après une perte d'état, les messages de l'élève repris par l'historique comptent pour le vérificateur.
    Témoin rouge : la v2v (memoire=False) ne les compte pas. Jamais les messages de Claire."""
    from src.v2.verificateur import chiffres_eleve
    etat = EtatConversation()
    etat.historique = [{"role": "user", "content": "je vise une formation de 120 places au plus"},
                       {"role": "assistant", "content": "il y a 999 places"}]
    etat.messages_eleve = ["et à Lyon ?"]
    v2w = chiffres_eleve(_pipeline()._textes_eleve(etat))
    p_v2v = _pipeline()
    p_v2v.memoire = False
    assert (120.0, "places") in v2w and (999.0, "places") not in v2w
    assert (120.0, "places") not in chiffres_eleve(p_v2v._textes_eleve(etat))


def test_b401_sans_objet_le_verificateur_ne_controle_ni_moyenne_ni_distance():
    """Mesure du 14/11 qui retire B401 : ces formes ne sont pas des chiffres contrôlés. Si `chiffres` en lit un jour, ce
    test rougit, et les valeurs de la mémoire devront entrer dans `_textes_eleve`."""
    from src.v2.verificateur import chiffres
    for phrase in ("Avec tes 14 de moyenne, tu peux viser", "à 80 km de chez toi", "14/20 de moyenne", "avec 16 en maths"):
        assert chiffres(phrase) == [], phrase


@pytest.mark.parametrize("memoire", [
    {"resumes": [], "en_attente": [], "liste": []},
    {"resumes": [{"date": "2026-11-03", "texte": "Cherchait une licence de droit à Lille."}], "en_attente": [], "liste": []},
    {"resumes": [{"date": "2026-11-12", "texte": "Hésitait entre deux BTS."}, {"date": "2026-11-01", "texte": "Visait Toulouse."}],
     "en_attente": [("commune", "Lyon", "Bordeaux"), ("interets", "médecine", "(retiré)")], "liste": [("BUT GEA, IUT Rennes", "psup:1")]},
])
def test_le_gabarit_d_exemple_du_bloc_n_est_jamais_servi(memoire):
    """Demande de Jarvis (re lot-done M2) : la 2e ligne validée porte un EXEMPLE (« 12 novembre : Cherchait un BUT
    informatique près de Lyon [...] ; 5 novembre : ... »). Seul son début est un gabarit ; les vrais résumés le remplacent."""
    from src.v2 import prompt
    texte = prompt.systeme({"commune": "Lyon"}, "v11", "P", memoire=memoire)
    for fuite in ("BUT informatique près de Lyon", "hésitait avec un BTS SIO", "5 novembre : ...", "{profil JSON}", "{champ}",
                  "{avant}", "{valeur}"):
        assert fuite not in texte, fuite
    if memoire["resumes"]:
        assert "Ses dernières conversations avec toi, résumées : " in texte
        assert all(r["texte"] in texte for r in memoire["resumes"])
    else:
        assert "Ses dernières conversations" not in texte
    assert ("En attente de sa réponse" in texte) is bool(memoire["en_attente"])


def test_consigne_v11_servie_sans_exemple_ni_emplacement():
    from src.v2 import prompt
    assert "BUT informatique près de Lyon" not in prompt.TEXTES["v11"]
    assert prompt.systeme({}, "v11", "P", memoire={"resumes": [], "en_attente": [], "liste": []}).count("Ce que tu sais de l'élève") == 1
