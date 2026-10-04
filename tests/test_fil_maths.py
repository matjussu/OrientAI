"""Fil des maths, marche F1 (src/collect/graphe_fil_maths.py) : contrôles, sabotages, source, alias.

Contrat débouchés v1.5, section 17 ; ordre 2026-10-04-1315. Chaque sabotage casse une garantie dans une copie de la
base construite et le contrôle qui la garde doit rougir (version fautive) ; la base propre doit être verte (version
corrigée).
"""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import sqlite3
from pathlib import Path

import pytest

from src.collect import graphe_debouches as gd
from src.collect import graphe_fil_maths as fil
from src.collect.insertion import norme_libelle

RACINE = Path(__file__).resolve().parents[1]
VRAIE_BASE = RACINE / "data/processed/base_etape_c.sqlite"


def _base_fil() -> bool:
    if not VRAIE_BASE.exists():
        return False
    with sqlite3.connect(f"file:{VRAIE_BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM lien WHERE nature = 'compatible_reglementaire' LIMIT 1").fetchone() is not None


SANS_BASE = pytest.mark.skipif(not _base_fil(), reason="base de l'étape C avec le fil des maths non construite")

CIBLES = {
    "fil_statut": {"T-FIL-STATUT"},
    "fil_licence": {"T-FIL-LICENCE"},
    "fil_relecteur": {"T-RELECTEUR"},
    "fil_hors_texte": {"T-FIL-TEXTE"},
    "fil_relu_sans_regle": {"T-FIL-RELUE"},
    "fil_niveau": {"T-FIL-NIVEAU"},
}


def lecture(chemin: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{chemin}?mode=ro", uri=True)


def test_chaque_sabotage_du_fil_a_sa_cible():
    assert set(CIBLES) == {n for n in gd.SABOTAGES if n.startswith("fil_")}


@SANS_BASE
def test_base_propre_verte():
    assert fil.controler(lecture(VRAIE_BASE)) == {}


@SANS_BASE
@pytest.mark.parametrize("nom", sorted(CIBLES))
def test_sabotage_rougit_sa_cible(nom, tmp_path):
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(VRAIE_BASE, copie)
    con = sqlite3.connect(copie)
    avant = con.total_changes
    gd.saboter(con, nom)
    assert con.total_changes > avant or nom in ("fil_statut",), f"{nom} : sabotage sans effet, il ne prouverait rien"
    fautes, _ = gd.controler(con, gd.References.charger())
    con.close()
    assert CIBLES[nom] <= set(fautes), f"{nom} : rouges {sorted(fautes)}, attendus {sorted(CIBLES[nom])}"


@SANS_BASE
def test_vue_cache_les_liens_propose_et_la_source_non_etablie(tmp_path):
    # P5 et licence : la vue filtre ; le contrôle (T-FIL-STATUT, T-FIL-LICENCE) n'est pas le seul rempart.
    con = lecture(VRAIE_BASE)
    assert con.execute("SELECT count(*) FROM lien_lu lu JOIN lien l ON l.de = lu.de AND l.vers = lu.vers "
                       "AND l.nature = lu.nature WHERE l.statut = 'propose'").fetchone()[0] == 0
    caches = con.execute("SELECT count(*) FROM lien WHERE regle_id = 'compat_annexe_2026_alias' "
                         "AND statut = 'propose'").fetchone()[0]
    assert caches > 0, "aucun lien propose dans le fil : le filtre ne serait pas éprouvé"
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(VRAIE_BASE, copie)
    c = sqlite3.connect(copie)
    n = c.execute("SELECT count(*) FROM lien_lu WHERE source_id = ?", (fil.SOURCE_ANNEXE,)).fetchone()[0]
    c.execute("UPDATE source SET licence_statut = 'non_etablie' WHERE source_id = ?", (fil.SOURCE_ANNEXE,))
    assert n > 0
    assert c.execute("SELECT count(*) FROM lien_lu WHERE source_id = ?", (fil.SOURCE_ANNEXE,)).fetchone()[0] == 0


@SANS_BASE
def test_licence_mathematiques_vers_ses_masters():
    # Témoin positif de la donnée (F0) : la paire Mathématiques -> Mathématiques et applications est lue ; MIASHS,
    # écrite autrement dans le bloc Mathématiques, n'atteint la vue qu'après relecture de l'alias.
    con = lecture(VRAIE_BASE)
    vers = {r[0] for r in con.execute("SELECT libelle_vers FROM lien_lu WHERE de = 'dn:licence:MATHEMATIQUES'")}
    assert "Mathématiques et applications" in vers and "Science des données" in vers
    assert "Droit public" not in vers
    assert len(vers) == 24
    statut = con.execute("SELECT statut FROM lien WHERE de = 'dn:licence:MATHEMATIQUES' AND vers = ?",
                         (fil.id_mention("master", "Mathématiques et informatique appliquées aux sciences humaines "
                                                   "et sociales - MIASHS"),)).fetchone()
    assert statut == ("propose",)


@SANS_BASE
def test_insertion_des_masters_reste_invisible():
    con = lecture(VRAIE_BASE)
    assert con.execute("SELECT count(*) FROM lien WHERE regle_id = 'paysage_mention_master'").fetchone()[0] == 172
    assert con.execute("SELECT count(*) FROM insertion_lue i JOIN formation f ON f.id = i.id "
                       "WHERE f.type = 'master'").fetchone()[0] == 0
    raisons = {r[0] for r in con.execute("SELECT v.raison FROM valeur v JOIN formation f ON f.id = v.id "
                                         "WHERE f.type = 'master' AND v.champ = 'insertion'")}
    assert raisons == {"insertion des masters non collectée (l'étape B-1 couvre le post-bac)"}


def test_extraction_versionnee_porte_ses_temoins():
    refs = fil.ReferencesFil.charger()      # vérifie aussi le sha du PDF et du CSV contre releves.json
    assert len(refs.paires) == 4609
    paires = {(p["licence"], p["master"]) for p in refs.paires}
    assert len(paires) == 4541
    assert ("Mathématiques", "Mathématiques et applications") in paires
    assert ("Mathématiques", "Droit public") not in paires
    assert sum(1 for p in refs.paires if p["licence"] == "Mathématiques") == 26


def test_alias_sans_ressemblance_et_present_dans_le_texte():
    refs = fil.ReferencesFil.charger()
    graphies = {p["master"] for p in refs.paires}
    for graphie, a in refs.alias.items():
        assert graphie in graphies, f"alias d'une graphie absente de l'annexe : {graphie!r}"
        assert a["mention"] in graphies, f"alias vers une mention absente de l'annexe : {a['mention']!r}"
        assert norme_libelle(graphie) != norme_libelle(a["mention"]), f"alias inutile : {graphie!r}"
        assert a["statut"] in ("propose", "valide", "rejete")
        assert (a["statut"] == "valide") == bool(a["relu_par"]), "un alias valide porte son relecteur, et lui seul"


def test_regles_relues_ne_sont_valides_qu_avec_relecteur():
    with (RACINE / "data/reference/debouches/regles_relues_fil.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            assert r["statut"] in ("propose", "valide")
            if r["statut"] == "valide":
                assert r["relu_par"] and r["relu_le"]


class _Graphe:
    def __init__(self, liens: dict, faits: dict) -> None:
        self.lien, self.fait = liens, faits


def test_resume_master_suit_ses_liens_rendus():
    # Chemin de la validation (la règle passée « valide » par Matteo) : la valeur insertion du master suit ses liens.
    f = fil.FilMaths.__new__(fil.FilMaths)
    lien = {"regle_id": "paysage_mention_master", "statut": "propose", "vers": "de:insersup:P:1"}
    f.g = _Graphe({("mm:1", "de:insersup:P:1", "releve_de"): lien}, {"x": {"portee": "de:insersup:P:1", "millesime": "2024"}})
    avant = [{"id": "mm:1", "champ": "insertion", "statut": "non_disponible", "raison": "r", "valeur_num": None}]
    assert f.resumes(avant) == avant
    lien["statut"] = "valide"
    apres = f.resumes(avant)[0]
    assert apres["statut"] == "disponible" and apres["valeur_num"] == 1 and apres["millesime"] == "promotion 2024"


def test_perimetre_suit_la_regle_de_la_vue():
    class G:
        noeud = {"dom:aff:maths": {"attributs_json": json.dumps({"statut": "valide"})}}
        lien = {("dom:sise:sect:25", "dom:sise:disc:x", "sous_domaine_de"): {"statut": "exact_code"},
                ("dom:sise:disc:x", "dom:aff:maths", "affiche_comme"): {"statut": "exact_code"},
                ("dom:sise:sect:26", "dom:aff:maths", "affiche_comme"): {"statut": "propose"},
                ("psup:1", "dom:sise:sect:25", "rangee_dans"): {"statut": "exact_code", "role": "principal"},
                ("psup:2", "dom:sise:sect:26", "rangee_dans"): {"statut": "exact_code", "role": "principal"},
                ("psup:3", "dom:sise:sect:25", "rangee_dans"): {"statut": "exact_code", "role": "secondaire"},
                ("psup:4", "dom:sise:sect:25", "rangee_dans"): {"statut": "propose", "role": "principal"}}
    assert fil.perimetre(G()) == {"psup:1"}
    G.noeud = {"dom:aff:maths": {"attributs_json": json.dumps({"statut": "propose"})}}
    assert fil.perimetre(G()) == set()


def test_pdf_archive_est_celui_du_releve():
    releves = json.loads((RACINE / "data/reference/debouches/sources/releves.json").read_text(encoding="utf-8"))
    pdf = RACINE / "data/reference/debouches/sources/bo_esr_2026_29_annexe_compat_licence_master.pdf"
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == releves[pdf.name]["sha256"]
    assert pdf.stat().st_size == 1864759


def _valider_masters(con: sqlite3.Connection) -> int:
    return con.execute("UPDATE lien SET statut = 'valide', relu_par = 'test', relu_le = '2026-10-04' "
                       "WHERE regle_id = 'paysage_mention_master'").rowcount


@SANS_BASE
def test_masters_valides_gardent_t_domaine(tmp_path):
    # Question F1-1 : les masters restent sous T-DOMAINE. Valider la règle sans les deux lignes de concordance bloque la
    # construction (fail closed) ; avec elles, T-DOMAINE passe.
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(VRAIE_BASE, copie)
    con = sqlite3.connect(copie)
    assert _valider_masters(con) == 172
    fautes, _ = gd.controler(con, gd.References.charger())
    assert "T-DOMAINE" in fautes
    bloques = con.execute("""SELECT count(DISTINCT l.de) FROM lien l JOIN formation fm ON fm.id = l.de
        JOIN fait f ON f.portee = l.vers WHERE l.regle_id = 'paysage_mention_master' AND f.courant = 1
        AND NOT EXISTS (SELECT 1 FROM compatibilite_domaine d WHERE d.systeme || ':' || d.discipline = f.domaine_portee
        AND d.domaine = fm.domaine)""").fetchone()[0]
    assert bloques == 30
    con.executemany("INSERT INTO compatibilite_domaine VALUES ('insersup_sectdis', ?, ?, 'concorde', 'test')",
                    [("Mathématiques appliquées et sciences sociales", "sciences_fondamentales"),
                     ("Mathématique et informatique", "informatique")])
    fautes, _ = gd.controler(con, gd.References.charger())
    assert "T-DOMAINE" not in fautes and "T-COHERENCE" not in fautes


@SANS_BASE
def test_master_valide_vers_une_autre_mention_rougit_t_coherence(tmp_path):
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(VRAIE_BASE, copie)
    con = sqlite3.connect(copie)
    de, vers = con.execute("SELECT de, vers FROM lien WHERE regle_id = 'paysage_mention_master' ORDER BY de").fetchone()
    autre = con.execute("SELECT vers FROM lien WHERE regle_id = 'paysage_mention_master' AND vers <> ? ORDER BY vers",
                        (vers,)).fetchone()[0]
    con.execute("UPDATE lien SET statut = 'valide', relu_par = 'test', relu_le = '2026-10-04', vers = ? "
                "WHERE de = ? AND vers = ?", (autre, de, vers))
    fautes, _ = gd.controler(con, gd.References.charger())
    assert "T-COHERENCE" in fautes
