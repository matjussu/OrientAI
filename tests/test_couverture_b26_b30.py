"""B26 et B30 (ordre 2026-10-08-1755, go de Matteo 11929), critères `docs/couverture/outils/CRITERE-b26-b30.md`.

M1 (B30) : lire_fiche dit la nature, le niveau et la durée du diplôme d'une fiche CS. M2 (B26) : type calculé « cs »,
v2i seulement. M3 (B26) : une recherche typée sans « cs » qui nomme la filière d'un CS dit combien de fiches CS la
portent. M4 (B26) : trouver_formation applique la règle « CS nommé » de B.1. Chaque garantie a son levier
(ORIENTIA_SABOTAGE_V2) et le test qui doit rougir sous lui.

Comptes relevés sur la base 943d7a1d9d2d (`docs/couverture/outils/mesures/etat_autre_943d.json`) : 82 CS, 43
cybersécurité, 39 services numériques aux organisations. psup:40058 (CS cybersécurité), psup:33625 (CS SNO),
psup:10118 (BTS SIO).
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
from pathlib import Path

import pytest

from src.v2 import outils as o
from src.v2.outils import TYPES_PHRASE   # B810 : pipeline ne le réexporte plus

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
SNO = "Services numériques aux organisations"
PAS_DES_LYCEES = "ce ne sont pas des lycées"


def _base_cs() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM noeud WHERE noeud_id = 'dn:cs:CYBERSECURITE'").fetchone() is not None


pytestmark = pytest.mark.skipif(not _base_cs(), reason="base B16 (noeuds dn:cs:) absente (METIERS_BASE)")


@pytest.fixture(scope="module")
def v2i():
    x = o.Outils(chemin_base=BASE, conversation=True, fil=True)
    x.activer_metiers(v06=True)
    return x


@pytest.fixture(scope="module")
def v2h():
    x = o.Outils(chemin_base=BASE, conversation=True, fil=True)
    x.activer_metiers(v06=False)
    return x


@pytest.fixture
def levier(monkeypatch):
    return lambda nom: monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", nom)


def _compte(texte: str) -> int:
    return int(re.search(r"(\d+) formation\(s\) trouvée\(s\)", texte).group(1))


def _ids(texte: str) -> list[str]:
    return re.findall(r"^- \[([^\]]+)\]", texte, re.M)


def lire(x, **a):
    return x.executer("lire_fiche", a).texte


def chercher(x, **a):
    return x.executer("chercher_formations", a).texte


def trouver(x, **a):
    return x.executer("trouver_formation", a).texte


# ── M1 (B30) : nature, niveau et durée dans lire_fiche ────────────────────────────────────
def test_m1_lire_fiche_dit_la_duree_des_deux_cs(v2i):
    sno = lire(v2i, id="psup:33625")
    assert ("- Diplôme : CS services numériques aux organisations (certificat de spécialisation ; Diplôme national ou "
            "diplôme d'État ; années d'études après le bac : 1 an ; durée habituelle : 1 an (la plus fréquente ; quelques "
            "formations de ce diplôme ont une autre durée) ; Onisep, Idéo-Actions)") in sno.splitlines()   # M12b/c, 17/11
    assert "durée : 1 an ; Onisep" in lire(v2i, id="psup:40058", detail=True)
    assert lire(v2i, ids=["psup:33625", "psup:10118"]).count("- Diplôme :") == 1


def test_m1_les_cs_et_eux_seuls(v2i):
    # B16 : 82 CS (Cybersécurité 43, services numériques aux organisations 39). Base P2 (7bcdbbe0b031, 29/10, B246) : 568, les CS du lot L4 en plus
    # (24 filières ; `lister_valeurs` les somme à 568, la condition SQL du type calculé aussi).
    # Train 1 (catalogue 2026, mesuré le 17/11 contre la base v2t, filière par filière) : 568 -> 619 CS, Cybersécurité 43 -> 50 (2 sorties, 9 neuves), SNO 39 -> 37 (7 sorties, 5 neuves) ; 24 filières, inchangées.
    # M6c (Matteo 15720, 18/11, mesuré sur 0cf2d76283bc) : 619 -> 1 061, les CS entrent aussi par leur intitulé Parcoursup ;
    # une fiche reliée à un diplôme CS le dit, une fiche entrée par l'intitulé seul n'a pas de ligne Diplôme inventée.
    assert len(v2i.cs_filiere) == 1061
    from src.base_c.outils import TYPES_CALCULES
    lies = {i for (i,) in v2i.base.con.execute(f"SELECT f.id FROM formation f WHERE {TYPES_CALCULES['cs']}")}
    assert lies < set(v2i.cs_filiere)
    assert all("- Diplôme : CS " in lire(v2i, id=i) for i in lies)
    assert all("- Diplôme :" not in lire(v2i, id=i) for i in set(v2i.cs_filiere) - lies)
    assert "- Diplôme :" not in lire(v2i, id="psup:10118", detail=True)


def test_m1_levier_et_v2h(v2i, v2h, levier):
    assert "- Diplôme :" not in lire(v2h, id="psup:33625")
    levier("fiche_sans_nature")
    assert "- Diplôme :" not in lire(v2i, id="psup:33625")


# ── M2 (B26) : type calculé « cs », v2i seulement ─────────────────────────────────────────
def test_m2_type_cs_filtre_toutes_les_fiches(v2i):
    assert _compte(chercher(v2i, types=["cs"], limite=1)) == len(v2i.cs_filiere) == 1061  # M6c (test_m1)
    assert _compte(chercher(v2i, types=["cs"], filieres=["Cybersécurité"], limite=1)) == 50
    t = chercher(v2i, types=["cs"], intitule_contient="services numériques aux organisations", limite=50)
    assert _compte(t) == 37 and all(i in v2i.cs_filiere for i in _ids(t))
    t = trouver(v2i, texte="services numériques aux organisations", types=["cs"])
    assert len(_ids(t)) == 10 and all(i in v2i.cs_filiere for i in _ids(t))


def test_m2_lister_valeurs(v2i):
    assert "cs (1061)" in v2i.executer("lister_valeurs", {"champ": "type"}).texte  # M6c (test_m1)
    t = v2i.executer("lister_valeurs", {"champ": "filiere", "types": ["cs"]}).texte
    # M6c (Matteo 15720, base de contrôle du 18/11) : 58 filières de CS dont les comptes font les 1 061 fiches (les entrées par l'intitulé comprises ; 28 avant
    # la correction de lister_valeurs, sous le levier cs_par_lien_seul) ; les deux de B16 gardent leurs comptes.
    assert "Cybersécurité (50)" in t and f"{SNO} (37)" in t and len(re.findall(r" \(\d+\)", t)) == 58
    assert sum(int(n) for n in re.findall(r" \((\d+)\)", t)) == 1061


def test_m2_autre_reste_refuse_et_libelle_d_etape():
    assert TYPES_PHRASE["cs"] == "certificats de spécialisation"
    assert "cs" not in o.TypeFormation.__args__ and "autre" not in o.TypeFormationCs.__args__


def test_m2_levier_et_v2h(v2i, v2h, levier):
    assert v2h.executer("chercher_formations", {"types": ["cs"]}).erreur == "parametres_invalides"
    assert v2i.executer("chercher_formations", {"types": ["autre"]}).erreur == "parametres_invalides"
    levier("cs_non_filtrable")
    assert v2i.executer("chercher_formations", {"types": ["cs"]}).erreur == "parametres_invalides"


def test_m2_catalogue_v2i_change_seulement_par_cs():
    avant = {t["function"]["name"]: t for t in o.catalogue(True, True, True, True, False)}
    apres = {t["function"]["name"]: t for t in o.catalogue(True, True, True, True, True)}
    assert list(avant) == list(apres)
    differents = sorted(n for n in apres if json.dumps(avant[n], sort_keys=True) != json.dumps(apres[n], sort_keys=True))
    # metiers : v0.6 ; suites : lot prépas (D2, Matteo 11993), étendu aux prépas en v2i seulement
    assert differents == ["chercher_formations", "lister_valeurs", "metiers", "suites", "trouver_formation"]
    for n in ("chercher_formations", "lister_valeurs", "trouver_formation"):
        a, b = avant[n]["function"], apres[n]["function"]
        assert a["description"] == b["description"] and a["parameters"]["title"] == b["parameters"]["title"]
        tb = b["parameters"]["properties"]["types"]
        assert "cs" in json.dumps(tb) and "certificats de spécialisation" in tb["description"]


# ── M3 (B26) : la filière d'un CS nommée dans une recherche typée sans « cs » ──────────────
def test_m3_d2_dit_les_fiches_et_leur_unite(v2i):
    t = chercher(v2i, intitule_contient="services numériques aux organisations", types=["bts"], limite=5)
    assert _compte(t) == 0
    # Lot ménage, M3 (09/10) : sur un résultat vide, la ligne passe avant la consigne d'élargir ; elle n'est plus la
    # dernière (critère C11 de docs/couverture/menage/CRITERE-menage.md).
    ligne = next(x for x in t.splitlines() if x.startswith("Certificats de spécialisation :"))
    assert ligne.startswith(f"Certificats de spécialisation : 37 fiche(s) de la filière « {SNO} »")   # 39 sur la v2t
    assert PAS_DES_LYCEES in ligne and "« cs »" in ligne


def test_m3_cybersecurite_seul_et_trouver(v2i):
    assert "50 fiche(s) de la filière « Cybersécurité »" in chercher(v2i, intitule_contient="cybersécurité",
                                                                      types=["titre_pro"])
    assert f"37 fiche(s) de la filière « {SNO} »" in trouver(v2i, texte="services numériques aux organisations",
                                                             types=["bts"])


def test_m3_respecte_les_autres_filtres_et_se_tait_sinon(v2i):
    t = chercher(v2i, filieres=[SNO], types=["bts"], communes=["Chennevières-sur-Marne"])
    assert "1 fiche(s) de la filière" in t
    assert "Certificats de spécialisation" not in chercher(v2i, intitule_contient="informatique", types=["bts"])
    assert "Certificats de spécialisation :" not in chercher(v2i, intitule_contient="cybersécurité", types=["cs"])
    assert "Certificats de spécialisation :" not in chercher(v2i, intitule_contient="cybersécurité")


def test_m3_levier(v2i, levier):
    levier("cs_voisin_tu")
    t = chercher(v2i, intitule_contient="services numériques aux organisations", types=["bts"], limite=5)
    assert "Certificats de spécialisation :" not in t


# ── M4 (B26) : « CS X » dans trouver_formation ────────────────────────────────────────────
def test_m4_cs_cybersecurite_ne_rend_que_des_cs(v2i):
    ids = _ids(trouver(v2i, texte="CS cybersécurité"))
    assert len(ids) == 10 and all(v2i.cs_filiere.get(i) == "Cybersécurité" for i in ids)


def test_m4_un_texte_qui_ne_nomme_pas_un_cs_n_est_pas_touche(v2i, v2h):
    for texte in ("BTS SIO Niort", "cybersécurité", "CS SNO"):
        assert trouver(v2i, texte=texte) == trouver(v2h, texte=texte)


def test_m4_levier(v2i, levier):
    levier("cs_trouver_ignore")
    assert any(i.startswith("mm:") for i in _ids(trouver(v2i, texte="CS cybersécurité")))
