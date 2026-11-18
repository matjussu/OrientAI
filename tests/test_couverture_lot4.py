"""Couverture, lot 4 (ordre 2026-10-08-0820, `docs/couverture/CONCEPTION-lot-4.md`, section 4) : BTS SIO, BTS CIEL,
BUT Informatique, R&T et Science des données vers leurs options et parcours, puis leurs métiers ; CIEL A rangé aussi en
info (Matteo 11815, 11817).

Identifiants relevés par requête sur la base construite le 08/10 (psup:3053 : IUT de La Rochelle, parcours A et C lus
dans la cartographie ; psup:35520 : aucun parcours publié ; psup:10118 : BTS SIO ; psup:10053 : CIEL A ; psup:10056 :
CIEL B ; psup:10137 : BUT SD avec VCOD ; psup:33625 : certificat de spécialisation SNO). Matteo a validé la table (11824) et les
liens (11821) : la base porte l'état relu ; le témoin « sans relecture » remet la table `propose` sur une COPIE (même
procédé que tests/test_couverture_lots12.py).
"""
from __future__ import annotations

import csv
import os
import shutil
import sqlite3
from pathlib import Path

import pytest

from src.collect import correspondance_lot4 as c4
from src.collect import graphe_debouches as gd
from src.collect import graphe_metiers as gm
from src.v2 import metiers as mt

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
REF = RACINE / "data/reference/metiers"
CIEL_A = "Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux"
PARCOURS_B = "dn:but:INFORMATIQUE PARCOURS DEPLOIEMENT D APPLICATIONS COMMUNICANTES ET SECURISEES"


def _base_lot4() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM lien WHERE regle_id = ? LIMIT 1", (gm.REGLE_LOT4,)).fetchone() is not None


SANS_BASE = pytest.mark.skipif(not _base_lot4(), reason="base du lot 4 non construite (METIERS_BASE)")


def lecture(p: Path = BASE) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{p}?mode=ro", uri=True)


def _lire_domaines(nom: str) -> list[dict]:
    with (RACINE / "data/reference/domaines" / nom).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def _lire(nom: str) -> list[dict]:
    with (REF / nom).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def copie(tmp_path: Path, *, sans_relecture: bool = False, sabotage: str | None = None) -> sqlite3.Connection:
    """Copie de la base ; `sans_relecture` remet la table du lot 4 `propose` (l'état d'avant 11824) ; `sabotage` : un
    levier de graphe_metiers."""
    c = tmp_path / f"base_{int(sans_relecture)}_{sabotage}.sqlite"
    shutil.copyfile(BASE, c)
    with sqlite3.connect(c) as con:
        if sans_relecture:
            n = con.execute("UPDATE lien SET statut = 'propose', relu_par = NULL, relu_le = NULL WHERE regle_id = ? "
                            "AND statut = 'valide'", (gm.REGLE_LOT4,)).rowcount
            assert n, "retrait à vide"
            con.execute("UPDATE lien SET statut = 'propose', relu_par = NULL, relu_le = NULL WHERE nature = "
                        "'accessible_avec' AND statut = 'valide' AND de IN (SELECT vers FROM lien WHERE regle_id = ?)",
                        (gm.REGLE_LOT4,))
        if sabotage:
            gd.saboter(con, sabotage)
    return lecture(c)


def fiche(con, fid: str) -> str:
    par_id = {i: {"intitule": t} for i, t in con.execute("SELECT id, intitule FROM formation")}
    return mt.depuis_formation_v06(con, par_id, fid, None)[0]


def metier(con, nom: str) -> str:
    return mt.vers_parcours_v06(con, mt.table_noms(con), nom, None)[0]


# ── Références ─────────────────────────────────────────────────────────────────────────────
def test_table_relue_11824_et_decisions_11821():
    # B16 : lignes cs à part ; lot 1 éco-gestion : ses 14 lignes (BUT éco, DCG), relues en 13393, à part aussi.
    eco = [x for x in _lire("correspondance_for_lot4.csv") if x["message"] == "13393"]
    assert len(eco) == 14 and {(x["statut"], x["relu_par"]) for x in eco} == {("valide", "Matteo")}
    # Train P2 (B225) : 71 lignes des formations spécifiques du lot L4, proposées le 28/10 (b225_ecrire_table.py).
    p2 = [x for x in _lire("correspondance_for_lot4.csv") if x["note"].startswith("B225")]
    assert len(p2) == 71 and {(x["statut"], x["message"]) for x in p2} == {("valide", "13739")}   # Matteo 13739
    autres = [x for x in _lire("correspondance_for_lot4.csv") if x["niveau"] != "cs" and x["message"] != "13393"
              and not x["note"].startswith("B225")]
    table = [x for x in autres if x["message"] == "11824"]
    assert len(table) == 15 and {(x["statut"], x["relu_par"], x["message"]) for x in table} == {("valide", "Matteo", "11824")}
    # Lot L1 (27/10) : les BTS entrés par groupe NSF, validés par la relecture groupée de Matteo (13645) ; lot L3 : 18
    # lignes neuves, proposées, pour les BTS des 27 groupes donnés et des groupes 343 et 345 (table régénérée le 27/10).
    l1 = [x for x in autres if x["message"] == "13645"]
    assert len(l1) == 71 and {(x["niveau"], x["statut"]) for x in l1} == {("bts", "valide")}
    # et 54 lignes de BUT entrés par leur mention (« *MENTION », 23 filières, 535 fiches), proposées aussi.
    l3 = [x for x in autres if x["message"] == "13655"]
    # Lot L4 : les 72 lignes du lot L3 validées par Matteo en 13655 (recopie docs/couverture/l4/recopier_relecture_13655.py).
    assert len(l3) == 18 + 54 and {(x["niveau"], x["statut"]) for x in l3} == {("bts", "valide"), ("but", "valide")}
    # Et les 4 parcours de BUT Carrières sociales entrés par 13655, proposés par la table régénérée sur la base L4.
    l4 = [x for x in autres if x["message"] not in ("11824", "13645", "13655")]
    assert len(l4) == 4 and {(x["niveau"], x["statut"]) for x in l4} == {("but", "propose")}
    assert all(x["filiere"].startswith("Carrières sociales") for x in l4)
    assert sum(x["niveau"] == "but" for x in l3) == 54
    noeuds = {x["noeud"] for x in table}
    d = [x for x in _lire("liens_metiers_decides.csv") if x["mention_noeud"] in noeuds]
    assert len(d) == 80 and sum(x["statut"] == "valide" for x in d) == 46 and {x["message"] for x in d} == {"11821"}
    assert [(x["de"], x["vers"], x["statut"]) for x in _lire("liens_metiers_ajoutes.csv")] == [
        ("dn:but:SCIENCE DES DONNEES PARCOURS VISUALISATION CONCEPTION D OUTILS DECISIONNELS", "met:MET.7930", "valide"),
        ("dn:but:SCIENCE DES DONNEES PARCOURS VISUALISATION CONCEPTION D OUTILS DECISIONNELS", "met:MET.613", "valide")]


@SANS_BASE
def test_table_extraite_a_jour():
    # Train P2 : les lignes B225 viennent de docs/couverture/p2/b225_ecrire_table.py, pas de ce script ; M6c (18/11) : de
    # docs/catalogue/revue/relecture-prod/mesures/M6c_ecrire_table.py.
    assert [{k: str(v) for k, v in x.items()} for x in c4.construire(BASE)] == [
        x for x in _lire("correspondance_for_lot4.csv") if not x["note"].startswith(("B225", "M6c"))]


def test_elements_fl_ne_coupent_pas_un_parcours_a_virgules():
    fl = ("BUT - Administration, gestion et exploitation des données,BUT - Réalisation d'applications : conception, "
          "développement, validation,BUT - Informatique")
    assert sorted(gm.elements_fl(fl).values()) == [
        "BUT - Administration, gestion et exploitation des données", "BUT - Informatique",
        "BUT - Réalisation d'applications : conception, développement, validation"]
    # « Pilotage de Projets Réseaux » (cartographie) = « pilotage de projets de réseaux » (Onisep) : mots vides retirés.
    assert gm.mots_parcours("Pilotage de Projets Réseaux") == gm.mots_parcours("pilotage de projets de réseaux")


# ── Rangement du CIEL A (R1) ───────────────────────────────────────────────────────────────
@SANS_BASE
def test_ciel_a_seul_a_un_principal_supplementaire():
    con = lecture()
    sup = {r[0] for r in con.execute("SELECT de FROM lien WHERE regle_id = 'domaine_principal_supplementaire'")}
    ciel = {r[0] for r in con.execute("SELECT id FROM formation WHERE filiere = ?", (CIEL_A,))}
    # Relecture L3 (13655, recopiée par le lot L4) : la licence Sciences et technologies a aussi un second principal (maths).
    # Les filières sont lues dans la table, jamais tapées ; sur une base d'avant L4, la licence n'est pas en base.
    filieres = [x["filiere"] for x in _lire_domaines("principal_supplementaire.csv")]
    toutes = {r[0] for r in con.execute("SELECT id FROM formation WHERE filiere IN (%s)" % ",".join("?" * len(filieres)),
                                        filieres)}
    # Relecture L4, section 6 bis (13712) : une double relue garde ses deux principaux, sans le principal supplémentaire de
    # sa filière. Base P2 (7bcdbbe0b031, 29/10) : les 2 doubles Sciences et technologies / Musicologie.
    doubles = {x["id"] for x in _lire_domaines("doubles_licences.csv") if x["statut"] == "valide"}
    # Train 1 (catalogue 2026, 17/11) : psup:19206 est sortie du catalogue 2026 ; la table garde sa ligne.
    assert sorted(toutes & doubles) == ["psup:28459"]
    assert len(ciel) == 297 and ciel <= toutes and sup == toutes - doubles
    for (cles,) in con.execute("SELECT group_concat(cle) FROM (SELECT id, cle FROM rangement_lu WHERE role = "
                               "'principal' AND id IN (SELECT id FROM formation WHERE filiere = ?) ORDER BY id, ordre) "
                               "GROUP BY id", (CIEL_A,)):
        assert cles == "ingenieur,info"


@SANS_BASE
def test_recherche_info_rend_le_ciel_a_pas_le_ciel_b():
    from src.base_c import outils as bc
    b = bc.Base.ouvrir(BASE)
    ids = {r["id"] for r in bc.chercher_formations(b, domaines=["info"], intitule_contient="Option A : Informatique "
                                                   "et réseaux", limite=50)["resultats"]}
    assert ids and all(i in {r[0] for r in lecture().execute("SELECT id FROM formation WHERE filiere = ?", (CIEL_A,))}
                       for i in ids)
    assert bc.chercher_formations(b, domaines=["info"], intitule_contient="Option B : Electronique",
                                  limite=50)["nb_resultats"] == 0


# ── Fiche vers options, parcours et métiers ────────────────────────────────────────────────
@SANS_BASE
def test_chaque_fiche_du_lot_atteint_un_metier():
    con = lecture()
    # B16 : les certificats (noeuds dn:cs:) passent par la même règle ; ils ont leurs comptes dans test_couverture_b16_b17.
    # Lot 1 éco-gestion : ses BUT et DCG passent par la même table ; le compte du lot 4 reste celui de l'informatique.
    # Relectures 13645 : les BTS du lot L1, relus, passent aussi par la table ; le compte reste celui des lignes 11824.
    info = [x["noeud"] for x in _lire("correspondance_for_lot4.csv") if x["message"] == "11824"]
    hors_eco = ("AND l.de IN (SELECT id FROM formation WHERE domaine <> 'eco_gestion') AND l.vers IN (%s)"
                % ",".join(repr(n) for n in info))
    fiches = {r[0] for r in con.execute("SELECT DISTINCT de FROM lien_lu l WHERE regle_id = ? AND vers NOT LIKE 'dn:cs:%' "
                                        + hors_eco, (gm.REGLE_LOT4,))}
    avec = {r[0] for r in con.execute("SELECT DISTINCT l.de FROM lien_lu l JOIN metier_lu m ON m.de = l.vers WHERE "
                                      "l.regle_id = ? AND l.vers NOT LIKE 'dn:cs:%' " + hors_eco, (gm.REGLE_LOT4,))}
    par = dict(con.execute("SELECT filiere, count(*) FROM formation WHERE id IN (%s) GROUP BY filiere"
                           % ",".join("?" * len(avec)), sorted(avec)).fetchall())
    # Train 1 (catalogue 2026, mesuré le 17/11 contre la base v2t) : 977 -> 976 (99 fiches sorties, 98 neuves) ; SIO 417
    # -> 409, CIEL A 297, CIEL B 162 -> 170, BUT info, R&T et science des données 101 -> 100.
    assert len(fiches) == len(avec) == 976
    assert par["Services informatiques aux organisations"] == 409 and par[CIEL_A] == 297
    assert par["Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux"] == 170
    assert par["Informatique"] + par["Réseaux et télécommunications"] + par["Science des données"] == 100


@SANS_BASE
def test_la_rochelle_n_atteint_que_ses_parcours_a_et_c(tmp_path):
    t = fiche(lecture(), "psup:3053")
    assert mt.V06_PARCOURS_LUS in t
    assert "parcours réalisation d'applications" in t and "parcours administration, gestion" in t
    assert "parcours déploiement" not in t and "parcours intégration" not in t and "hacker" not in t
    # Falsification : psup:3053 relié au parcours B (levier metier_lot4_parcours_non_ouvert) le montre.
    assert "parcours déploiement" in fiche(copie(tmp_path, sabotage="metier_lot4_parcours_non_ouvert"), "psup:3053")


@SANS_BASE
def test_but_sans_parcours_publie_le_dit():
    t = fiche(lecture(), "psup:35520")
    assert mt.V06_PARCOURS_NON_PUBLIES in t and t.count(":\nFormation minimale (Onisep)") == 4


@SANS_BASE
def test_sio_montre_les_deux_options():
    t = fiche(lecture(), "psup:10118")
    assert mt.V06_OPTION_NON_DITE in t and "option A solutions d'infrastructure" in t and "option B solutions logicielles" in t


@SANS_BASE
def test_ciel_a_n_atteint_aucun_metier_de_l_option_b(tmp_path):
    t = fiche(lecture(), "psup:10053")
    assert "technicien/ne télécoms et réseaux" in t and "technicien/ne d'essais" not in t and "option B" not in t
    # Falsification : la première fiche CIEL A reliée au noeud B (levier metier_lot4_autre_option) le montre.
    con = copie(tmp_path, sabotage="metier_lot4_autre_option")
    de = con.execute("SELECT de FROM lien WHERE vers LIKE '%OPTION B ELECTRONIQUE%' AND de IN (SELECT id FROM formation "
                     "WHERE filiere = ?) ORDER BY de", (CIEL_A,)).fetchone()[0]
    assert "technicien/ne d'essais" in fiche(con, de)


@SANS_BASE
def test_certificat_de_specialisation_non_rattache():
    # Lot 4 : le CS n'est pas un BTS (B2). Depuis B16, il relève de son propre certificat, jamais d'un noeud de BTS.
    con = lecture()
    assert [r[0] for r in con.execute("SELECT vers FROM lien WHERE de = 'psup:33625' AND regle_id = ?",
                                      (gm.REGLE_LOT4,))] == ["dn:cs:SERVICES NUMERIQUES AUX ORGANISATIONS"]


@SANS_BASE
def test_ajout_du_programme_national_sous_sa_tete():
    con = lecture()
    t = fiche(con, "psup:10137")
    tete = t.index(mt.V06_AJOUTS)
    assert "data analyst" in t[tete:] and "data manager" in t[tete:]
    m = metier(con, "data analyst (analyste de données)")
    assert "visualisation, conception d'outils décisionnels" in m[m.index(mt.V06_AJOUTS):]
    assert "visualisation" not in m[:m.index(mt.V06_AJOUTS)]       # jamais présenté comme formation minimale


@SANS_BASE
def test_sans_relecture_de_la_table_rien_du_lot_n_est_lisible(tmp_path):
    con = copie(tmp_path, sans_relecture=True)
    noeuds = [x["noeud"] for x in _lire("correspondance_for_lot4.csv")]
    assert not con.execute("SELECT 1 FROM metier_lu WHERE de IN (%s)" % ",".join("?" * len(noeuds)), noeuds).fetchone()
    assert mt.pas_relie(con) in fiche(con, "psup:3053")


@SANS_BASE
def test_chaque_option_et_parcours_garde_un_metier_et_les_rejetes_sont_injoignables():
    con = lecture()
    # Relectures 13645 : un BTS du lot L1 peut rester sans métier, et le dit (R1 retire tous ses métiers, ou Onisep n'en
    # cite aucun) ; ce sont exactement les lignes de la relecture où les métiers retirés sont tous les métiers. Les
    # autres lignes relues gardent un métier.
    relecture = {x["formation_onisep"].split()[0]: x for x in csv.DictReader((RACINE / "docs/couverture/l1/relecture/4_metiers_par_specialite.csv").open(encoding="utf-8"), delimiter=";")}
    relues = [x for x in _lire("correspondance_for_lot4.csv") if x["statut"] == "valide"]
    # Train 1 (catalogue 2026, 17/11) : une ligne relue dont le diplôme n'a plus de noeud en base (toutes ses formations
    # sorties du catalogue : titres pro « Responsable en logistique AFTRAL » et « Chef de projets digitaux », DEUST
    # « Production, contrôles et qualité des produits de santé ») n'a plus de métier à porter.
    presents = {r[0] for r in con.execute("SELECT noeud_id FROM noeud")}
    sans = {x["noeud"] for x in relues if x["noeud"] in presents
            and not con.execute("SELECT 1 FROM metier_lu WHERE de = ?", (x["noeud"],)).fetchone()}
    attendus = {x["noeud"] for x in relues if x["message"] == "13645"
                and relecture[x["FOR"]]["metiers"] == relecture[x["FOR"]]["sous_bac2"]}
    # Relecture L3 (13655, recopiée par le lot L4) : même règle, lue dans la section 5 de la relecture L3 par diplôme.
    relecture_l3 = {x["diplome"]: x for x in csv.DictReader((RACINE / "docs/couverture/l3/relecture/5_metiers.csv").open(
        encoding="utf-8"), delimiter=";")}
    attendus |= {x["noeud"] for x in relues if x["message"] == "13655"
                 and relecture_l3[x["libelle_for"]]["metiers"] == relecture_l3[x["libelle_for"]]["sous_bac2"]}
    # Train P2 (13739) : même règle, lue dans le décompte par diplôme de la relecture P2 (tiré de la base P2 passe 2) ;
    # seulement quand la base porte ces diplômes (base construite après la recopie).
    relecture_p2 = {x["noeud"]: x for x in csv.DictReader((RACINE / "docs/couverture/p2/relecture/"
                                                            "2b_b225_metiers_par_diplome.csv").open(encoding="utf-8"), delimiter=";")}
    if con.execute("SELECT 1 FROM noeud WHERE noeud_id LIKE 'dn:efts:%'").fetchone():
        attendus |= {x["noeud"] for x in relues if x["message"] == "13739"
                     and relecture_p2[x["noeud"]]["metiers"] == relecture_p2[x["noeud"]]["sous_bac2"]}
    else:
        sans -= {x["noeud"] for x in relues if x["message"] == "13739"}
    # Train 1 : les attendus dont le diplôme n'a plus de noeud (DEJEPS tennis, titre pro « Responsable en développement
    # commercial et marketing ECORIS », sortis du catalogue 2026) sortent aussi de la comparaison.
    # M6c (Matteo 15720, base de contrôle du 18/11) : les 4 CS reliés n'ont encore que des liens métier au statut « propose » (9, B546) : sans métier montré
    # tant qu'ils ne sont pas relus.
    attendus |= {x["noeud"] for x in relues if x["message"] == "15720"}
    attendus &= presents
    assert attendus and sans == attendus
    # Injoignables depuis les noeuds du lot 4 (informatique) ; depuis le lot 1 éco-gestion, MET.489 est atteint par une
    # mention éco relue en 13393, ce qui ne dit rien de ce rejet.
    info = [x["noeud"] for x in relues if x["message"] == "11824"]    # ni l'éco (13393) ni les BTS relus en 13645
    lus = {r[0] for r in con.execute("SELECT DISTINCT metier FROM metier_lu WHERE de IN (%s)" % ",".join("?" * len(info)),
                                     info)}
    for m in ("met:MET.404", "met:MET.489", "met:MET.520", "met:MET.543", "met:MET.7994"):
        assert con.execute("SELECT 1 FROM noeud WHERE noeud_id = ?", (m,)).fetchone() and m not in lus


@SANS_BASE
def test_aucun_taux_d_insertion_sur_une_option_ou_un_parcours():
    # Garantie structurelle : le lot 4 n'écrit aucun fait d'insertion ; vérifiée ici par lecture de la base.
    con = lecture()
    noeuds = [x["noeud"] for x in _lire("correspondance_for_lot4.csv")]
    assert not con.execute("SELECT 1 FROM fait WHERE portee IN (%s)" % ",".join("?" * len(noeuds)), noeuds).fetchone()


def test_c5_lit_un_but_comme_un_but_de_sa_mention():
    # Mesure du 08/10 (G3 cas 2) : la forme « BUT SCIENCE DES DONNEES » masquait la mention.
    assert mt.mention_normee("BUT science des données parcours exploration et modélisation statistique") == \
        "SCIENCE DES DONNEES"
    assert mt.mention_normee("BTS services informatiques aux organisations option A solutions d'infrastructure, "
                             "systèmes et réseaux") == "SERVICES INFORMATIQUES AUX ORGANISATIONS"
    assert mt.mention_normee("BTS diététique et nutrition") == "BTS DIETETIQUE ET NUTRITION"     # lot 2 inchangé


def _c5_data_analyst(chemin: Path) -> list:
    import json
    from src.v2.outils import Outils
    from src.v2.pipeline import EtatConversation, Pipeline, noter_resultat

    class Filtre:
        def classify(self, *a, **k):
            raise AssertionError("non appelé")
    o = Outils(chemin_base=str(chemin), conversation=True, fil=True)
    o.activer_metiers()
    p = Pipeline(client=None, outils=o, classifieur=Filtre(), connaissance=False, conversation=True, fil=True,
                 metiers=True)
    etat = EtatConversation()
    noter_resultat("metiers", o.executer("metiers", json.dumps({"metier": "data analyst (analyste de données)"}), etat),
                   etat, fil=True, metiers=True)
    return p._c5("Selon l'Onisep, le métier de data analyst est accessible avec un BUT Science des données, qui en est "
                 "une formation minimale.", etat)["couples_non_rendus"]


@SANS_BASE
def test_c5_couple_but_rendu_accepte_non_rendu_releve(tmp_path):
    assert _c5_data_analyst(BASE) == []
    copie(tmp_path, sans_relecture=True)
    assert [x["diplome"] for x in _c5_data_analyst(tmp_path / "base_1_None.sqlite")] == ["but science des donnees"]


# ── Correctif 2 du rebanc (Matteo 11831) : une option ou un parcours nommé dans metiers ─────────────────────────────
OPTION_B = "BTS CIEL option B électronique et réseaux"
METIERS_B = ("domoticien/ne", "technicien/ne d'essais", "technicien/ne intégrateur/trice électronique")
METIER_PROPRE_A = "administrateur/trice de réseaux"


def mention(con, m: str) -> str:
    return mt.depuis_formation_v06(con, {}, None, m)[0]


@SANS_BASE
@pytest.mark.parametrize("m", [OPTION_B, "BTS CIEL option électronique et réseaux", "BTS CIEL électronique et réseaux",
                               "BTS cybersécurité informatique et réseaux électronique option électronique et réseaux"])
def test_option_b_nommee_rend_ses_seuls_metiers(m):
    t = mention(lecture(), m)
    assert all(x in t for x in METIERS_B) and METIER_PROPRE_A not in t


@SANS_BASE
def test_option_nommee_levier_toutes_les_options(monkeypatch):
    # Falsification (K4) : sous le levier, l'option nommée est ignorée et le métier propre à l'option A revient.
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "lot4_option_ignoree")
    assert METIER_PROPRE_A in mention(lecture(), OPTION_B)


@SANS_BASE
@pytest.mark.parametrize("m, attendus", [("BTS CIEL", 2), ("BTS SIO", 2), ("BUT Informatique", 4), ("BUT R&T", 5),
                                          ("BUT SD parcours visualisation, conception d'outils décisionnels", 1)])
def test_diplome_seul_rend_toutes_ses_options(m, attendus):
    t = mention(lecture(), m)
    assert t.count(":\nFormation minimale (Onisep)") == attendus


@SANS_BASE
@pytest.mark.parametrize("m", ["BTS CIEL électronique", "BTS CIEL option électronique et systèmes communicants",
                               "BUT Informatique parcours cybersécurité"])
def test_option_partielle_ou_inconnue_refusee_avec_la_liste(m):
    from src.base_c import outils as bc
    with pytest.raises(bc.FiltreInvalide, match="ses options et parcours"):
        mention(lecture(), m)


@SANS_BASE
def test_licence_et_diplome_de_sante_inchanges():
    con = lecture()
    assert mt._mentions_demandees(con, "licence Mathématiques")[0] == ["dn:licence:MATHEMATIQUES"]
    assert mt._mentions_demandees(con, "BTS diététique et nutrition")[0] == ["dn:bts:DIETETIQUE ET NUTRITION"]
