"""B16 et B17 (ordre 2026-10-08-1350, conception `docs/couverture/b16_b17/CONCEPTION-b16-b17.md`, critères section 4).

B16 : les 82 certificats de spécialisation d'informatique reliés à leur diplôme (lignes C1 et C2 de
`correspondance_for_lot4.csv`, relues par Matteo en 11874) puis à leurs métiers (L1 à L3, relus en 11869) ; l'outil
`metiers` dit ce qu'est le diplôme par la donnée d'Idéo-Actions (certificat de spécialisation, niveau de sortie bac + 1).

B17 : l'insertion d'une fiche BTS CIEL sans taux CIEL dans son lycée vient du BTS systèmes numériques de même UAI et de
même option, nommé comme prédécesseur ; le vérificateur exige que la phrase nomme le SN.

Identifiants relevés par requête sur la base construite le 08/10 : psup:40058 (CS cybersécurité, LPO Aragon-Picasso),
psup:33625 (CS services numériques aux organisations), psup:10118 (BTS SIO).
"""
from __future__ import annotations

import csv
import os
import shutil
import sqlite3
from pathlib import Path

import pytest

from src.collect import graphe_debouches as gd
from src.collect import graphe_metiers as gm
from src.collect.insertion import CIEL, RATTACHEMENT_PREDECESSEUR, CalculInsertion
from src.collect.valeur_sourcee import Referentiel
from src.v2 import metiers as mt
from src.v2 import verificateur as vf

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
REF = RACINE / "data/reference/metiers"
EXTRAIT = REF / "sources/legifrance_JORFTEXT000047226070_ciel_art4_art5_annexe6.txt"
CS_CYBER, CS_SNO = "dn:cs:CYBERSECURITE", "dn:cs:SERVICES NUMERIQUES AUX ORGANISATIONS"
CIEL_FILIERE = "Cybersécurité, Informatique et réseaux, ELectronique - Option"


def _base_b16() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM noeud WHERE noeud_id = ?", (CS_CYBER,)).fetchone() is not None


SANS_BASE = pytest.mark.skipif(not _base_b16(), reason="base B16/B17 non construite (METIERS_BASE)")


def lecture(p: Path = BASE) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{p}?mode=ro", uri=True)


def fiche(con, fid: str) -> str:
    par_id = {i: {"intitule": t} for i, t in con.execute("SELECT id, intitule FROM formation")}
    return mt.depuis_formation_v06(con, par_id, fid, None)[0]


def _lire(nom: str) -> list[dict]:
    with (REF / nom).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


# ── Références ─────────────────────────────────────────────────────────────────────────────
def test_c1_c2_relues_11874_et_l1_l3_relus_11869():
    # Train P2 (B225) : les CS du lot L4 proposés le 28/10 ont leur propre compte (test_couverture_lot4).
    # M6c (Matteo 15720, 18/11) : les CS reliés par la relecture de la prod ont leur propre compte (test_relecture_prod_*).
    cs = [x for x in _lire("correspondance_for_lot4.csv") if x["niveau"] == "cs" and not x["note"].startswith(("B225", "M6c"))]
    assert [(x["noeud"], x["FOR"], x["mode"], x["statut"], x["message"]) for x in cs] == [
        (CS_CYBER, "FOR.8513", "diplome", "valide", "11874"), (CS_SNO, "FOR.6826", "diplome", "valide", "11874")]
    d = sorted((x["mention_noeud"], x["metier"], x["statut"], x["message"]) for x in _lire("liens_metiers_decides.csv")
               if x["mention_noeud"].startswith("dn:cs:") and x["message"] != "13739")   # P2 : CS du lot L4 à part
    assert d == [(CS_CYBER, "met:MET.298", "valide", "11869"), (CS_CYBER, "met:MET.554", "valide", "11869"),
                 (CS_SNO, "met:MET.554", "valide", "11869")]


def test_extrait_de_l_arrete_porte_les_options_a_vers_a_et_b_vers_b():
    t = EXTRAIT.read_text(encoding="utf-8")
    assert "dernière session du brevet de technicien supérieur « systèmes numériques »" in t and "a lieu en 2024" in t
    assert ("BTS « Systèmes Numériques » Option A : informatique et réseaux créé par l'arrêté du 15 novembre 2013 "
            "modifié BTS « Cybersécurité, Informatique et réseaux, Electronique » Option A : informatique et réseaux") in t
    assert ("BTS « Systèmes Numériques » option B : électronique et communication créé par l'arrêté du 15 novembre 2013 "
            "modifié BTS « Cybersécurité, Informatique et réseaux, Electronique » Option B : électronique et réseaux") in t


# ── B16 ────────────────────────────────────────────────────────────────────────────────────
@SANS_BASE
def test_m_82_certificats_sur_82_avec_un_metier():
    con = lecture()
    # Lot L4 : la garantie porte sur les CS d'avant le lot ; les CS entrés par le lot (domaine_regle « SPEC: ») n'ont encore
    # aucun métier (B225, relecture) : aucun ne doit en recevoir sans ligne relue.
    cs = {r[0] for r in con.execute("SELECT id FROM formation WHERE intitule LIKE 'Certificat de Spécialisation%' "
                                    "AND coalesce(domaine_regle, '') NOT LIKE 'SPEC:%'")}
    avec = {r[0] for r in con.execute("SELECT DISTINCT l.de FROM lien_lu l JOIN metier_lu m ON m.de = l.vers "
                                      "WHERE l.nature = 'releve_de' AND l.vers LIKE 'dn:cs:%'")}
    du_lot = {r[0] for r in con.execute("SELECT id FROM formation WHERE intitule LIKE 'Certificat de Spécialisation%' "
                                        "AND domaine_regle LIKE 'SPEC:%'")}
    # Train 1 (catalogue 2026, mesuré le 17/11 contre la base v2t) : 82 -> 87 CS d'avant le lot L4 (9 sorties, 14 neuves).
    assert len(cs) == 87 and avec == cs and not (avec & du_lot)


@SANS_BASE
def test_aucun_certificat_ne_releve_d_un_bts():
    con = lecture()
    assert con.execute("SELECT count(*) FROM lien l JOIN formation f ON f.id = l.de WHERE l.nature = 'releve_de' "
                       "AND f.intitule LIKE 'Certificat de Spécialisation%' AND l.vers LIKE 'dn:bts:%'").fetchone()[0] == 0


@SANS_BASE
def test_cs_cybersecurite_atteint_ses_deux_metiers_et_dit_ce_qu_il_est():
    t = fiche(lecture(), "psup:40058")
    assert "installateur/trice en télécoms" in t and "technicien/ne de maintenance en informatique" in t
    assert "certificat de spécialisation" in t and "années d'études après le bac : 1 an" in t and "Idéo-Actions" in t
    assert "BTS" not in t


@SANS_BASE
def test_cs_sno_atteint_seulement_la_maintenance_et_dit_sa_duree():
    t = fiche(lecture(), "psup:33625")
    assert "technicien/ne de maintenance en informatique" in t and "installateur" not in t
    assert "durée habituelle : 1 an (la plus fréquente" in t      # M12b (relecture de la prod) : plus la répartition


@SANS_BASE
def test_sortie_sio_ne_dit_rien_d_un_certificat():
    assert "certificat de spécialisation" not in fiche(lecture(), "psup:10118")


@SANS_BASE
def test_levier_cs_sans_nature_fait_taire_la_nature(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "cs_sans_nature")
    t = fiche(lecture(), "psup:40058")
    # Lot prépas (B36) : la ligne d'accès cite le décret qui renomme la mention complémentaire en « certificat de
    # spécialisation » ; ce levier fait taire la NATURE (son marqueur : le niveau de sortie), pas l'accès (cs_sans_acces).
    assert "installateur/trice en télécoms" in t and "années d'études après le bac" not in t   # M12c : nouveau marqueur


@SANS_BASE
def test_levier_cs_relie_au_bts_rougit_t_lot4_releve(tmp_path):
    c = tmp_path / "base.sqlite"
    shutil.copyfile(BASE, c)
    with sqlite3.connect(c) as con:
        assert "T-LOT4-RELEVE" not in gm.controler(con)
        gd.saboter(con, "metier_cs_relie_au_bts")
        assert "T-LOT4-RELEVE" in gm.controler(con)


# ── B17 : rattachement (données synthétiques, la règle seule) ─────────────────────────────
def _calcul(lignes: list[dict]) -> CalculInsertion:
    return CalculInsertion(insersup=[], inserjeunes=lignes, paysage_par_formation={}, referentiel=Referentiel())


def _ij(libelle: str, emploi: str = "", poursuite: str = "", uai: str = "0000001A") -> dict:
    return {"annee": "cumul 2023-2024", "uai": uai, "libelle": "Lycée Test", "libelle_formation": libelle,
            "code_formation_mefstat11": "32221099999", "taux_emploi_6_mois": emploi, "taux_emploi_12_mois": "",
            "taux_poursuite_etudes": poursuite}


SN_A = "systemes numeriques option a : informatique et reseaux"
SN_B = "systemes numeriques option b : electronique et communications"
CIEL_A_IJ = "cybersecurite, informatique et reseaux, electronique, option a informatique et reseaux"


def _fiche_ciel(option: str = "A") -> dict:
    lib = {"A": "Informatique et réseaux", "B": "Electronique et réseaux"}[option]
    return {"fili_code": "BTS", "cod_uai": "0000001A", "filiere_detaillee": f"{CIEL_FILIERE} {option} : {lib}"}


def test_ciel_sans_taux_recoit_le_sn_de_son_option_nomme_predecesseur():
    r = _calcul([_ij(SN_A, emploi="61"), _ij(SN_B, emploi="80")]).calculer(_fiche_ciel("A"))
    assert r["statut"] == "disponible" and r.get("rattachement") == RATTACHEMENT_PREDECESSEUR
    (ligne,) = r["valeur"]["lignes"]
    assert ligne["indicateurs"]["taux_emploi_6m"] == 61.0
    assert ligne["perimetre"]["diplome"].startswith("BTS systemes numeriques option a")
    assert "prédécesseur du BTS CIEL option A" in ligne["perimetre"]["diplome"]
    assert ligne["perimetre"]["predecesseur"].startswith("prédécesseur du BTS CIEL option A")


def test_ciel_jamais_l_autre_option():
    r = _calcul([_ij(SN_B, emploi="80")]).calculer(_fiche_ciel("A"))
    assert r["statut"] == "non_disponible" and "prédécesseur" in r["raison"]


def test_ciel_avec_son_propre_taux_garde_sa_ligne():
    r = _calcul([_ij(CIEL_A_IJ, emploi="70"), _ij(SN_A, emploi="61")]).calculer(_fiche_ciel("A"))
    (ligne,) = r["valeur"]["lignes"]
    assert ligne["indicateurs"]["taux_emploi_6m"] == 70.0 and "predecesseur" not in ligne["perimetre"]


def test_sn_sans_taux_le_dit():
    r = _calcul([_ij(SN_A)]).calculer(_fiche_ciel("A"))
    assert r["statut"] == "non_disponible" and "ne diffuse aucun taux pour le BTS systèmes numériques" in r["raison"]


def test_bts_hors_ciel_inchange():
    sio = {"fili_code": "BTS", "cod_uai": "0000001A", "filiere_detaillee": "Services informatiques aux organisations"}
    r = _calcul([_ij("services informatiques aux organisations option a solutions d'infrastructure, systemes et reseaux",
                     emploi="50")]).calculer(sio)
    assert r["rattachement"] == "uai_specialite" and "predecesseur" not in r["valeur"]["lignes"][0]["perimetre"]
    assert CIEL == "CYBERSECURITE INFORMATIQUE ET RESEAUX ELECTRONIQUE"


# ── B17 : base construite ──────────────────────────────────────────────────────────────────
@SANS_BASE
def test_i_175_ciel_en_voie_scolaire_avec_un_taux_du_sn():
    con = lecture()
    rows = con.execute("SELECT f.id, f.filiere, f.apprentissage, i.diplome, i.taux_emploi_6m, i.taux_emploi_12m, "
                       "i.taux_poursuite_etudes FROM insertion_lue i JOIN formation f ON f.id = i.id "
                       "WHERE f.filiere LIKE ?", (CIEL_FILIERE + "%",)).fetchall()
    # Lot insertion : les CIEL en apprentissage ont désormais leur ligne CFA ; les comptes de B17 sont ceux de la voie
    # scolaire, inchangés (175, A 119, B 56).
    scolaires = [r for r in rows if not r[2]]
    fiches = {r[0] for r in scolaires if any(v is not None for v in r[4:])}
    par = {o: sum(1 for r in scolaires if r[0] in fiches and f"Option {o}" in r[1]) for o in "AB"}
    # Train 1 (catalogue 2026, mesuré le 17/11 contre la base v2t) : 175 -> 172, A 119 -> 118, B 56 -> 54 : psup:4499
    # (option A), psup:22030 et psup:22934 (option B) sortis du catalogue 2026 ; les CIEL neuves n'ont pas de ligne.
    assert len(fiches) == 172 and par == {"A": 118, "B": 54}
    assert all("systemes numeriques" in r[3] and "prédécesseur du BTS CIEL" in r[3] for r in scolaires)
    apprentis = {r[0] for r in rows if r[2] and any(v is not None for v in r[4:])}
    # Train 1 : 10 -> 9 CIEL en apprentissage avec un taux, psup_app:30347 sorti du catalogue 2026 (17/11).
    assert len(apprentis) == 9 and all("(en apprentissage, apprentis de ce CFA)" in r[3] for r in rows if r[2])


@SANS_BASE
def test_levier_option_croisee_rougit_t_b17_option(tmp_path):
    refs = gd.References.charger()
    c = tmp_path / "base.sqlite"
    shutil.copyfile(BASE, c)
    with sqlite3.connect(c) as con:
        assert "T-B17-OPTION" not in gd.controler(con, refs)[0]
        gd.saboter(con, "predecesseur_option_croisee")
        assert "T-B17-OPTION" in gd.controler(con, refs)[0]


# ── B17 : vérificateur ─────────────────────────────────────────────────────────────────────
VAL = [{"valeur": 61.0, "unite": "pct", "id": "psup:x", "cle": "insertion.taux_emploi_6m", "source_id": "inserjeunes_bts",
        "portee": "predecesseur", "libelle": "Insertion, taux d'emploi à 6 mois (InserJeunes, BTS systemes numeriques)"}]


def _mal(texte: str) -> list[dict]:
    v = vf.verifier(texte, VAL)
    return vf.mal_nommes(texte, v["adosses"], VAL)


def test_taux_du_sn_dit_du_ciel_est_mal_nomme():
    assert _mal("Au lycée Test, le BTS CIEL affiche 61 % d'emploi à 6 mois.")


def test_taux_du_sn_nomme_passe():
    assert not _mal("Le BTS systèmes numériques, qu'il remplace, affichait 61 % d'emploi à 6 mois.")
    assert not _mal("Son prédécesseur, le BTS SN, affichait 61 % d'emploi à 6 mois.")


def test_levier_predecesseur_laisse_passer(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "predecesseur_laisse_passer")
    assert not _mal("Au lycée Test, le BTS CIEL affiche 61 % d'emploi à 6 mois.")


def test_un_taux_ordinaire_n_est_pas_concerne():
    val = [{**VAL[0], "portee": None}]
    v = vf.verifier("Le BTS CIEL affiche 61 % d'emploi.", val)
    assert not vf.mal_nommes("Le BTS CIEL affiche 61 % d'emploi.", v["adosses"], val)


# ── B17, correctif (Matteo 11887) : le SN nommé dans l'introduction de la liste ou dans le paragraphe ───────────────
INTRO_SN = ("Ces chiffres concernent le BTS Systèmes numériques option A, le prédécesseur du BTS CIEL option A :\n"
            "- Taux d'emploi à 6 mois : 61 %\n- Poursuite d'études : 45 %")


def test_sn_nomme_dans_l_introduction_de_la_liste_passe():
    assert not _mal(INTRO_SN)
    assert not _mal("**Insertion**\n\nLe BTS SN, son prédécesseur, affichait :\n\n**Option A**\n- Taux d'emploi : 61 %")


def test_sn_nomme_dans_le_paragraphe_passe():
    assert not _mal("Pour le BTS SN de ce lycée, prédécesseur du CIEL, le taux d'emploi à 6 mois était de 61 %.")


def test_introduction_sans_sn_reste_relevee():
    assert _mal(INTRO_SN.replace("le BTS Systèmes numériques option A, le prédécesseur du BTS CIEL option A",
                                 "ce BTS"))


def test_levier_predecesseur_contexte_ligne(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "predecesseur_contexte_ligne")
    assert _mal(INTRO_SN)


# ── B17, suite du rebanc (Matteo 11894, CRITERE-suite-rebanc.md, A) : le SN nommé plus haut dans la section ─────────
SECTION_SN = ("## L'emploi après\n\nCes chiffres sont ceux du BTS Systèmes numériques, son prédécesseur :\n"
              "- Taux d'emploi à 12 mois : 59 %\n\nDonc oui, il y a de l'emploi : 61 % à 6 mois.")


def test_sn_nomme_plus_haut_dans_la_section_passe():
    assert not _mal(SECTION_SN)


def test_s5_sn_nomme_seulement_apres_le_chiffre_reste_releve():
    assert _mal("## Insertion\n\nLe BTS CIEL du lycée affiche 61 % d'emploi à 6 mois.\n\n"
                "Ces chiffres sont ceux du BTS SN, son prédécesseur.")


def test_s6_sn_nomme_seulement_dans_la_section_d_avant_reste_releve():
    assert _mal(SECTION_SN.replace("\n\nDonc oui", "\n\n## Comparaison\n\nDonc oui"))


def test_s7_levier_predecesseur_portee_paragraphe(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "predecesseur_portee_paragraphe")
    assert _mal(SECTION_SN)


# Arbitrage de Jarvis (après la mesure de S3) : une ligne qui commence en gras et finit par « : » ouvre une section.
GRAS_DEUX_POINTS = ("**Ce qu'il faut savoir**\n\nCes chiffres sont ceux du BTS Systèmes numériques, pas du BTS CIEL.\n\n"
                    "**Comparaison avec l'option A du même lycée** (même source){fin}\n\n"
                    "| | Option A | Option B |\n|---|---|---|\n| Taux d'emploi à 6 mois | 50 % | 61 % |")


def test_a_gras_puis_deux_points_ouvre_une_section():
    assert _mal(GRAS_DEUX_POINTS.format(fin=" :"))


def test_b_gras_sans_deux_points_final_ne_coupe_pas_la_section():
    assert not _mal(GRAS_DEUX_POINTS.format(fin=", sur la même période."))


# ── B16, suite du rebanc (Matteo 11894, CRITERE-suite-rebanc.md, B.1) : un CS demandé par son nom ──────────────────
REFUS_AVANT = ("précise le niveau et la mention, ex. « master Actuariat » ou « licence Mathématiques », ou le diplôme de "
               "santé, ex. « BTS diététique et nutrition »")


def _depuis_mention(mention: str):
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    par_id = {fid: {"intitule": i} for fid, i in con.execute("SELECT id, intitule FROM formation")}
    return con, mt.depuis_formation_v06(con, par_id, None, mention)


@SANS_BASE
def test_b1a_certificat_de_specialisation_par_son_nom():
    con, (texte, _, _) = _depuis_mention("certificat de spécialisation cybersécurité")
    assert mt.cs_demande(con, "certificat de spécialisation cybersécurité")[0] == ["dn:cs:CYBERSECURITE"]
    assert [m for m, _ in mt._metiers_de(con, "dn:cs:CYBERSECURITE")] == ["met:MET.298", "met:MET.554"]
    assert "installateur/trice en télécoms" in texte and "technicien/ne de maintenance en informatique" in texte
    assert "années d'études après le bac : 1 an" in texte


@SANS_BASE
def test_b1b_cs_par_son_sigle():
    con, (texte, _, _) = _depuis_mention("CS services numériques aux organisations")
    assert mt.cs_demande(con, "CS services numériques aux organisations")[0] == [
        "dn:cs:SERVICES NUMERIQUES AUX ORGANISATIONS"]
    assert "technicien/ne de maintenance en informatique" in texte
    assert "durée habituelle : 1 an (la plus fréquente" in texte   # M12b (relecture de la prod)


@SANS_BASE
def test_b1c_cs_inconnu_refuse_avec_la_liste():
    with pytest.raises(Exception, match=r"CS cybersécurité.*CS services numériques aux organisations"):
        _depuis_mention("certificat de spécialisation cuisine")


@SANS_BASE
def test_b1_sigle_en_minuscules_ou_plus_long_n_est_pas_un_cs():
    for m in ("cs cybersécurité", "CSS cybersécurité"):
        with pytest.raises(Exception, match="précise le niveau"):
            _depuis_mention(m)


@SANS_BASE
def test_b1e_levier_cs_mention_ignoree(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "cs_mention_ignoree")
    with pytest.raises(Exception) as e:
        _depuis_mention("certificat de spécialisation cybersécurité")
    # Lot ménage, T3 (09/10) : le refus générique porte depuis la liste des diplômes proches ; l'objet du levier reste
    # que la règle CS est ignorée et que la demande retombe sur ce refus.
    assert str(e.value).startswith(REFUS_AVANT + " ; diplômes proches dans ma base : ")


# ── B16, suite du rebanc (Matteo 11894, CRITERE-suite-rebanc.md, B.2) : une recherche qui nomme un CS ────────────────
def _chercher(args: dict) -> str:
    import json as _json

    from src.v2.outils import Outils
    from src.v2.pipeline import EtatConversation
    o = Outils(chemin_base=str(BASE), conversation=True, fil=True)
    o.activer_metiers(v06=True)
    return o.executer("chercher_formations", _json.dumps(args, ensure_ascii=False), EtatConversation()).texte


@SANS_BASE
def test_b2a_recherche_d_un_cs_par_son_nom():
    t = _chercher({"intitule_contient": "certificat de spécialisation cybersécurité"})
    # Train 1 (catalogue 2026, 17/11) : 43 -> 50 (2 sorties, 9 neuves), dont 14 -> 18 en apprentissage.
    assert "50 formation(s) trouvée(s)" in t and '"filieres": ["Cybersécurité"]' in t
    assert "18 formation(s) trouvée(s)" in _chercher({"intitule_contient": "certificat de spécialisation cybersécurité",
                                                      "apprentissage": True})


@SANS_BASE
def test_b2b_recherche_d_un_cs_par_son_sigle():
    # Train 1 (catalogue 2026, 17/11) : 39 -> 37 (7 sorties, 5 neuves).
    assert "37 formation(s) trouvée(s)" in _chercher({"intitule_contient": "CS services numériques aux organisations"})


@SANS_BASE
def test_b2_une_filiere_donnee_n_est_jamais_remplacee():
    t = _chercher({"intitule_contient": "certificat de spécialisation cybersécurité", "filieres": ["Informatique"]})
    assert "certificat de spécialisation nommé" not in t


@SANS_BASE
def test_b2d_levier_cs_intitule_prefiltre(monkeypatch):
    """Lot ménage, T1 (09/10) : sans le plafond du pré-filtre, le nom complet passe aussi par la recherche par mots (43,
    sans la filière exacte) ; le 0 du nom complet sous ce levier venait du plafond, pas de l'absence de B.2. Ce que B.2
    apporte encore, mesuré le 09/10 : la filière exacte, et le sigle « CS » (0 sans B.2, 43 et 39 avec)."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "cs_intitule_prefiltre")
    assert '"filieres": ["Cybersécurité"]' not in _chercher({"intitule_contient": "certificat de spécialisation "
                                                                                  "cybersécurité"})
    assert "0 formation(s) trouvée(s)" in _chercher({"intitule_contient": "CS services numériques aux organisations"})


# ── Suite du rebanc (Matteo 11894, CRITERE-suite-rebanc.md, B.3) : RELIES tiré de la base ─────────────────────────────
@SANS_BASE
def test_b3a_la_phrase_nomme_ce_que_la_base_relie():
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    # Lot 1 éco-gestion : le DCG relié (13393) entre dans la phrase ; écart classé par T-ECO-ANCIENNES, règle écrite
    # avant (docs/domaines/eco_gestion/lot1/RAPPORT-lot1.md, section 5). Mesuré le 22/10 sur 83e045a43393 et 3bf1c42f6f27.
    # Base P2 (7bcdbbe0b031, 29/10, B246) : + les types du lot L4 reliés par B225 (13739) ; l'étape du CRPE (B201) n'y entre pas (B270).
    assert mt.phrase_relies(con) == ("des licences, des masters, des doctorats, des BUT, des BTS, des certificats de "
                                     "spécialisation, des diplômes de santé, le DCG, des diplômes du travail social, "
                                     "des DN MADE, des DNA, des DEUST, des DEJEPS, des titres professionnels et des "
                                     "licences professionnelles")
    # Vague métiers, L3 (Matteo 15603, 17/11) : + les licences pro reliées par la règle de niveau (mesuré sur base_vm4).
    # Train P2 (B225, 13739) : la phrase n'est plus montrée au modèle (jargon de base) ; elle reste calculée et vérifiée.
    assert mt.pas_relie(con) == mt.PAS_DE_METIERS_SOURCE and "relié" not in mt.PAS_DE_METIERS_SOURCE.split("ni de")[0]


@SANS_BASE
def test_b3c_un_type_relie_sans_libelle_fait_echouer_l_ouverture(tmp_path):
    c = tmp_path / "base.sqlite"
    shutil.copyfile(BASE, c)
    with sqlite3.connect(c) as con:
        mt.verifier_base(con)
        con.execute("UPDATE noeud SET type_formation = 'inconnu' WHERE noeud_id = 'dn:cs:CYBERSECURITE'")
        with pytest.raises(ValueError, match="inconnu"):
            mt.verifier_base(con)


@SANS_BASE
def test_b3d_levier_relies_fige(monkeypatch):
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "relies_fige")
    assert mt.phrase_relies(con) == mt.RELIES
