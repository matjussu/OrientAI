"""Domaines du graphe (src/collect/graphe_domaines.py), marche M1 : contrôles, sabotages, cas témoins.

Contrat débouchés v1.3, section 16 ; ordre 2026-10-03-1255. Chaque sabotage casse une garantie dans une copie de la
base construite et le contrôle qui la garde doit rougir ; la base propre doit être verte.
"""
from __future__ import annotations

import csv
import hashlib
import shutil
import sqlite3
import sys
from pathlib import Path

import pytest

from src.collect import graphe_debouches as gd
from src.collect import graphe_domaines as gdom

RACINE = Path(__file__).resolve().parents[1]
VRAIE_BASE = RACINE / "data/processed/base_etape_c.sqlite"
sys.path.insert(0, str(RACINE / "docs/domaines"))
import extraire_nsf  # noqa: E402


def _base_domaines() -> bool:
    if not VRAIE_BASE.exists():
        return False
    with sqlite3.connect(f"file:{VRAIE_BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM noeud WHERE type_noeud = 'domaine' LIMIT 1").fetchone() is not None


SANS_BASE = pytest.mark.skipif(not _base_domaines(), reason="base de l'étape C avec domaines non construite")

CIBLES = {
    "rangement_sans_principal": {"T-PRINCIPAL"}, "rangement_double_un_principal": {"T-PRINCIPAL"},
    "rangement_supplementaire_hors_perimetre": {"T-PRINCIPAL-SUPPLEMENTAIRE"},             # lot 4 (Matteo 11815)
    "rangement_cycle": {"T-HIERARCHIE"}, "rangement_orphelin": {"T-HIERARCHIE"},
    "rangement_sans_affichage": {"T-AFFICHAGE"}, "rangement_secondaire_egal": {"T-SECONDAIRE"},
    "rangement_nature": {"T-NATURES"},
    # Lot 1 éco-gestion (ordre 2026-10-22-1450) : les mêmes contrôles sur une fiche ou un poste du domaine.
    "rangement_eco_sans_principal": {"T-PRINCIPAL"}, "rangement_eco_orphelin": {"T-HIERARCHIE"},
    "rangement_eco_sans_affichage": {"T-AFFICHAGE"},
    "rangement_relu_sans_regle": {"T-REGLE-RELUE"},
}


def lecture(chemin: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{chemin}?mode=ro", uri=True)


def test_chaque_sabotage_de_rangement_a_sa_cible():
    assert set(CIBLES) == {n for n in gd.SABOTAGES if n.startswith("rangement_")}


@SANS_BASE
def test_base_propre_verte():
    assert gdom.controler(lecture(VRAIE_BASE)) == {}


@SANS_BASE
@pytest.mark.parametrize("nom", sorted(CIBLES))
def test_sabotage_rougit_sa_cible(nom, tmp_path):
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(VRAIE_BASE, copie)
    con = sqlite3.connect(copie)
    avant = con.total_changes
    gd.saboter(con, nom)
    assert con.total_changes > avant, f"{nom} : sabotage sans effet, il ne prouverait rien"
    fautes, _ = gd.controler(con, gd.References.charger())
    con.close()
    assert CIBLES[nom] <= set(fautes), f"{nom} : rouges {sorted(fautes)}, attendus {sorted(CIBLES[nom])}"


@SANS_BASE
@pytest.mark.parametrize("nature, role", [("rangee_dans", None), ("releve_de", "principal"),
                                          ("rangee_dans", "tertiaire")])
def test_role_garanti_par_le_schema(nature, role, tmp_path):
    # Garantie structurelle (contrat 16.4) : le CHECK de `lien` refuse un rôle hors rangement et un rangement sans rôle.
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(VRAIE_BASE, copie)
    con = sqlite3.connect(copie)
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO lien (de, vers, nature, statut, regle_id, regle_version, role) VALUES "
                    "('psup:35342', 'dom:nsf:grp:331', ?, 'propose', 'domaine_par_type', 'test', ?)", (nature, role))


def _empreinte_lecture(con: sqlite3.Connection) -> str:
    h = hashlib.sha256()
    for vue in ("valeur_lue", "insertion_lue", "fait_expose"):
        for r in con.execute(f"SELECT * FROM {vue} ORDER BY 1, 2, 3"):
            h.update(repr(tuple(r)).encode())
    return h.hexdigest()


@SANS_BASE
def test_les_vues_ne_lisent_pas_les_domaines(tmp_path):
    # M1 = ajout que rien ne lit : retirer tous les noeuds et liens de domaine ne change aucune ligne des vues.
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(VRAIE_BASE, copie)
    con = sqlite3.connect(copie)
    avant = _empreinte_lecture(con)
    n = con.execute("DELETE FROM lien WHERE nature IN ('rangee_dans', 'sous_domaine_de', 'affiche_comme')").rowcount
    con.execute("DELETE FROM noeud WHERE type_noeud = 'domaine'")
    assert n > 5000
    assert _empreinte_lecture(con) == avant
    # Témoin : l'empreinte des vues voit bien un changement de lien releve_de.
    con.execute("DELETE FROM lien WHERE rowid = (SELECT min(rowid) FROM lien WHERE nature = 'releve_de' "
                "AND statut = 'exact_code' AND vers LIKE 'de:%')")
    assert _empreinte_lecture(con) != avant


def _rangements(fid: str) -> list[tuple]:
    con = lecture(VRAIE_BASE)
    return con.execute("SELECT role, vers, statut FROM lien WHERE de = ? AND nature = 'rangee_dans' "
                       "ORDER BY role, ordre, vers", (fid,)).fetchall()


@SANS_BASE
def test_licence_eco_gestion_parcours_informatique():
    # Exemple de Matteo (11283) : principal Économie et gestion (secteur SISE 62), Informatique en secondaire.
    assert _rangements("psup:35342") == [("principal", "dom:sise:sect:62", "exact_code"),
                                         ("secondaire", "dom:sise:sect:14", "valide")]


@SANS_BASE
def test_licence_de_maths_avec_de_l_info():
    # Matteo (11290) : une licence de maths avec de l'info en plus reste une licence de maths.
    r = _rangements("psup:11638")
    assert r[0] == ("principal", "dom:sise:sect:01", "exact_code")
    assert ("secondaire", "dom:sise:sect:14", "valide") in r


@SANS_BASE
def test_double_licence_deux_principaux_au_meme_rang():
    con = lecture(VRAIE_BASE)
    # Même niveau (deux principaux), `ordre` dans l'ordre de l'intitulé (Matteo 11313) : « Droit, Informatique » puis
    # « Informatique / Droit ».
    for fid, attendu in (("psup:28912", [("dom:sise:sect:36", 1), ("dom:sise:sect:14", 2)]),
                         ("psup:47244", [("dom:sise:sect:14", 1), ("dom:sise:sect:36", 2)])):
        r = con.execute("SELECT vers, ordre FROM lien WHERE de = ? AND nature = 'rangee_dans' AND role = 'principal' "
                        "ORDER BY ordre", (fid,)).fetchall()
        assert r == attendu
        attributs = con.execute("SELECT attributs_json FROM noeud WHERE noeud_id = ?", (fid,)).fetchone()[0]
        assert '"double_diplome": true' in attributs


@SANS_BASE
def test_las_principal_sante_majeure_en_secondaire():
    con = lecture(VRAIE_BASE)
    fid = con.execute("SELECT id FROM formation WHERE type = 'las' AND specialite = 'majeure Droit' ORDER BY id").fetchone()[0]
    r = _rangements(fid)
    assert r[0] == ("principal", "dom:nsf:grp:331", "valide")
    assert ("secondaire", "dom:sise:sect:36", "exact_code") in r


@SANS_BASE
def test_doubles_licences_couvre_exactement_les_intitules_de_double():
    con = lecture(VRAIE_BASE)
    attendus = {fid for fid, intitule in con.execute("SELECT id, intitule FROM formation WHERE type = 'licence'")
                if gdom.EST_DOUBLE.search(intitule or "")}
    with (RACINE / "data/reference/domaines/doubles_licences.csv").open(encoding="utf-8") as fh:
        lignes = list(csv.DictReader(fh, delimiter=";"))
    # 58 + 62 du lot 1 éco-gestion, relues ; lot L3 (B182) : 258 doubles des licences entrées par leur mention, écrits par
    # docs/domaines/doubles_licences.py sur la base L3 du 27/10 (137 double_licence, 121 a_relire), proposés.
    # Lot L4 : 258 relus en 13655 (validés) ; 2 doubles neufs entrés par les mentions tranchées (Sciences et technologies /
    # Musicologie), à relire (relecture L4).
    # Train 1 (catalogue 2026, lu dans la base, mesuré le 17/11) : la table garde les lignes des doubles sorties du
    # catalogue (17, toutes dans ses sorties) ; aucune double de la base ne lui manque ; 380 -> 423 doubles en base
    # (60 lignes neuves relues, docs/catalogue/train1).
    from src.collect.session_catalogue import fiches_du_catalogue
    sorties = (fiches_du_catalogue(con) or {"sorties": set()})["sorties"]
    table = {r["id"] for r in lignes}
    assert attendus <= table and table - attendus <= sorties and len(attendus) == 423
    # Relecture L4, section 6 bis (13712, 28/10) : les 2 doubles neufs classés double_licence, validés ; plus aucune ligne
    # à relire. Table relue le 29/10 (base P2 7bcdbbe0b031, B246) : 243 double_licence, 137 licence_plus_autre.
    assert {r["classe"] for r in lignes} == {"double_licence", "licence_plus_autre"}
    # Train 1 (B445, 17/11) : + 60 lignes des doubles neuves du catalogue 2026, classées par Claudette 2 sur le critère de
    # Matteo 13655 (délégation de Jarvis du 16/11), validées ; table de 440 lignes, toutes validées.
    assert sum(r["statut"] == "valide" for r in lignes) == 120 + 258 + 2 + 60 == len(lignes)


def test_nsf_extraite_aux_comptes_du_decret():
    with (RACINE / "data/reference/domaines/nsf.csv").open(encoding="utf-8") as fh:
        lignes = list(csv.DictReader(fh, delimiter=";"))
    assert extraire_nsf.verifier(lignes) == []
    # Témoin : un groupe en moins ou un parent cassé fait échouer la vérification.
    assert extraire_nsf.verifier([r for r in lignes if r["code"] != "326"])
    assert extraire_nsf.verifier([{**r, "parent": "99"} if r["code"] == "331" else r for r in lignes])


# ── Marche M2 : lecture des domaines (vue rangement_lu, bloc `domaines`) ──────────────────────────────────────
def _vue_presente() -> bool:
    if not VRAIE_BASE.exists():
        return False
    with lecture(VRAIE_BASE) as con:
        return con.execute("SELECT 1 FROM sqlite_master WHERE name = 'rangement_lu'").fetchone() is not None


SANS_VUE = pytest.mark.skipif(not _vue_presente(), reason="base sans la vue rangement_lu (marche M2)")


@SANS_VUE
def test_bloc_domaines_des_cas_de_matteo():
    from src.api import domaines
    d = domaines.lire(lecture(VRAIE_BASE), ["psup:35342", "psup:11638", "psup:28912", "psup:31236"])
    assert d["psup:35342"] == {"principaux": [{"cle": "eco_gestion", "libelle": "Économie et gestion"}],
                               "secondaires": [{"cle": "info", "libelle": "Informatique"}], "double_diplome": False}
    assert [p["cle"] for p in d["psup:11638"]["principaux"]] == ["maths"]
    # Ordre de l'intitulé (Matteo 11313) : « Licence Droit, Informatique ».
    assert [p["cle"] for p in d["psup:28912"]["principaux"]] == ["droit", "info"] and d["psup:28912"]["double_diplome"]
    # CY Tech (Matteo 11302) : Sciences de l'ingénieur, puis Mathématique et informatique affiché Maths et Informatique.
    assert [p["cle"] for p in d["psup:31236"]["principaux"]] == ["ingenieur"]
    assert {s["cle"] for s in d["psup:31236"]["secondaires"]} == {"maths", "info"}


@SANS_VUE
def test_aucun_secondaire_ne_repete_un_principal():
    from src.api import domaines
    con = lecture(VRAIE_BASE)
    ids = [r[0] for r in con.execute("SELECT id FROM formation")]
    blocs = domaines.lire(con, ids)
    # Lot L1 (27/10) : les BTS entrés par leur groupe NSF (domaine_regle « NSF:... ») n'ont pas de bloc tant que leur
    # ligne de bts_nsf.csv n'est pas validée (relecture groupée de Matteo) ; toute autre fiche en a un. Avant le lot :
    # 6 530 fiches, toutes avec un bloc (base 83e045a43393).
    # Relectures 13645 : tous les groupes des BTS sont validés, chaque BTS a son bloc. Lot L3 : n'en ont pas, et elles
    # seules, les fiches dont le rangement attend la relecture (doubles diplômes B182, CPGE littéraires), c'est-à-dire
    # les lignes « propose » de l3_perimetre.csv (394 le 27/10, base L3 4993962823f9).
    # Lot L4 : et les fiches du lot L4, dont le rangement attend la relecture groupée (l4_perimetre.csv, toutes proposées
    # le 27/10).
    # Relecture P2 (13739, B263) : les fiches au « domaine non précisé » (statut « sans_domaine ») n'ont pas de bloc non
    # plus, par décision (étiquette interne, jamais montrée). Base P2 (7bcdbbe0b031, 29/10, B246) : 286 fiches sans bloc
    # = 46 « propose » + 240 « sans_domaine » (FCIL 102, titres pro 80, autre 46, DSP 7, DEUST 5).
    a_relire = set()
    for liste in ("l3_perimetre.csv", "l4_perimetre.csv"):
        with (RACINE / "data/reference/domaines" / liste).open(encoding="utf-8") as fh:
            a_relire |= {x["id"] for x in csv.DictReader(fh, delimiter=";")
                         if x["statut_affichage"] in ("propose", "sans_domaine")}
    # Sauf une fiche qu'un principal supplémentaire validé affiche déjà (13655 : la licence Sciences et technologies est
    # aussi en maths, doubles neufs compris) : filières lues dans la table, jamais tapées.
    with (RACINE / "data/reference/domaines/principal_supplementaire.csv").open(encoding="utf-8") as fh:
        sup = [x["filiere"] for x in csv.DictReader(fh, delimiter=";") if x["statut"] == "valide"]
    a_relire -= {r[0] for r in con.execute("SELECT id FROM formation WHERE filiere IN (%s)" % ",".join("?" * len(sup)), sup)}
    # Lot Dauphine, v2t (conception B et B330, accords de Jarvis du 30/10) : les fiches nées d'un site d'université sont
    # rangées dans la branche dom:site, dont l'affichage reste « propose » ; elles n'ont pas de bloc, par décision. Base
    # 0942519dcc0e (30/10) : 130 fiches, lues dans la base.
    a_relire |= {r[0] for r in con.execute("SELECT id FROM formation WHERE espace = 'univ' AND id NOT LIKE 'univ:e%'")}
    # Train V3b (19/11) : les fiches neuves d'école sont rangées par les règles V3B-NSF validées (Matteo 15782) et ont leur
    # bloc ; seules les 10 au domaine non calculé (domaine_regle V3B-AUCUN, base finale 6c6761484548) n'en ont pas.
    ecoles_sans = {r[0] for r in con.execute("SELECT id FROM formation WHERE id LIKE 'univ:e%' AND domaine_regle = 'V3B-AUCUN'")}
    assert len(ecoles_sans) == 10
    a_relire |= ecoles_sans
    # Train 1 (catalogue 2026, lu dans la base, mesuré le 17/11) : les fiches des listes sorties du catalogue ne sont plus
    # en base (59) ; les neuves dont le rangement n'est pas validé n'ont pas de bloc, comme les lignes « propose » et
    # « sans_domaine » des listes (292 : titres pro 124, CS 89, BPJEPS 34, FCIL 24, IEP 10 en groupe NSF 128 non
    # validé, DEJEPS 5, et 6 autres, règles SPEC de domaine_regle).
    from src.collect.session_catalogue import fiches_du_catalogue
    cat = fiches_du_catalogue(con) or {"sorties": set(), "neuves": set()}
    sans_bloc = {i for i, b in blocs.items() if not b}
    assert len(blocs) == len(ids) and sans_bloc - cat["neuves"] == a_relire - cat["sorties"]
    assert all(r.startswith("SPEC:") for (r,) in con.execute(
        "SELECT domaine_regle FROM formation WHERE id IN (%s)" % ",".join("?" * len(sans_bloc - a_relire)),
        sorted(sans_bloc - a_relire)))
    for b in blocs.values():
        if b:
            assert not {p["cle"] for p in b["principaux"]} & {s["cle"] for s in b["secondaires"]}


@SANS_VUE
@pytest.mark.parametrize("geste", [
    "UPDATE lien SET statut = 'propose', relu_par = NULL, relu_le = NULL WHERE nature = 'affiche_comme' "
    "AND de = 'dom:sise:disc:02'",
    "UPDATE noeud SET attributs_json = json_set(attributs_json, '$.statut', 'a_valider_par_matteo') "
    "WHERE noeud_id = 'dom:aff:eco_gestion'",
    "UPDATE lien SET statut = 'propose' WHERE de = 'psup:35342' AND nature = 'rangee_dans' AND role = 'principal'",
])
def test_p5_un_rangement_non_relu_ne_s_affiche_pas(geste, tmp_path):
    # Témoin positif d'abord : la base propre affiche Économie et gestion pour psup:35342.
    from src.api import domaines
    assert domaines.lire(lecture(VRAIE_BASE), ["psup:35342"])["psup:35342"]["principaux"][0]["cle"] == "eco_gestion"
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(VRAIE_BASE, copie)
    con = sqlite3.connect(copie)
    assert con.execute(geste).rowcount > 0, "geste sans effet : il ne prouverait rien"
    con.commit()
    # Principal non relu : plus de bloc, le front garde l'affichage d'avant (champ `domaine`).
    assert domaines.lire(con, ["psup:35342"])["psup:35342"] is None


@SANS_VUE
def test_trame_et_fiches_portent_le_bloc():
    from src.api import fiches, forme
    con = lecture(VRAIE_BASE)
    r = fiches.lire(con, ["psup:28912", "psup:35342"])
    assert [f["domaines"]["principaux"][0]["cle"] for f in r["fiches"]] == ["droit", "eco_gestion"]
    t = forme.formations({"designees": ["psup:28912"], "valeurs_designees": []}, con)
    f = t["blocs"][0]["formations"][0]
    assert f["domaine"] == "informatique" and f["domaines"]["double_diplome"] is True
