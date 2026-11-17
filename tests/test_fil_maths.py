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
    "fil_relu_hors_perimetre": {"T-FIL-RELUE"},     # couverture, lot 1 (07/10) : validation bornée à son périmètre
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
def test_vue_cache_les_liens_rejetes_et_la_source_non_etablie(tmp_path):
    # P5 et licence : la vue filtre ; le contrôle (T-FIL-STATUT, T-FIL-LICENCE) n'est pas le seul rempart.
    # Depuis les décisions de Matteo (11360), plus aucun lien du fil n'est propose : les 6 secondes mentions retirées
    # (rejete, liens_fil_decides.csv) sont le témoin du filtre de statut sur la vraie base.
    con = lecture(VRAIE_BASE)
    assert con.execute("SELECT count(*) FROM lien_lu lu JOIN lien l ON l.de = lu.de AND l.vers = lu.vers "
                       "AND l.nature = lu.nature WHERE l.statut NOT IN ('exact_code', 'valide')").fetchone()[0] == 0
    caches = con.execute("SELECT count(*) FROM lien WHERE regle_id = 'seconde_mention_double_licence' "
                         "AND statut = 'rejete'").fetchone()[0]
    # 6 retirés par 11360 (maths) + 6 par 11784 (doubles info de Paris-Saclay, même motif) ; 36 lus pour les maths + 4
    # doubles info validées par 11784.
    assert caches == 12, "les liens retirés doivent exister en rejete : sinon le filtre ne serait pas éprouvé"
    assert con.execute("SELECT count(*) FROM lien_lu WHERE regle_id = 'seconde_mention_double_licence'").fetchone()[0] \
        == con.execute("SELECT count(*) FROM lien WHERE regle_id = 'seconde_mention_double_licence' "
                       "AND statut = 'valide'").fetchone()[0] == 231
    # Mesuré le 27/10 sur la base L4 a8cf265ea165, par relecteur : 36 (11360), 4 (11784), 49 (13393, doubles éco-gestion ;
    # 47 sur la base L3 : les 2 de plus sont les deux mentions de psup:28897, double Droit-Économie validée en 13655 et
    # rangée en éco-gestion, mesuré le 27/10), 126 (13655, doubles des domaines ouverts en L3). Base P2 (7bcdbbe0b031,
    # 29/10, B246) : 217, 128 au titre de 13655 : + psup:19206 et psup:28459 (doubles Sciences et technologies /
    # Musicologie, classés en 13712 ; la trace ne cite que la règle relue en 13655, B271).
    # Train 1 (catalogue 2026, mesuré le 17/11 contre la base v2t) : 231 = 217 - les liens de 10 doubles sorties du
    # catalogue 2026 (dont psup:19206) + ceux de 24 doubles neuves classées sur la règle de 13655 (B445).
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
    # écrite autrement dans le bloc Mathématiques, atteint la vue par son alias, validé par Matteo (11360).
    con = lecture(VRAIE_BASE)
    vers = {r[0] for r in con.execute("SELECT libelle_vers FROM lien_lu WHERE de = 'dn:licence:MATHEMATIQUES'")}
    assert "Mathématiques et applications" in vers and "Science des données" in vers
    assert "Droit public" not in vers
    assert len(vers) == 25
    statut = con.execute("SELECT statut, relu_par FROM lien WHERE de = 'dn:licence:MATHEMATIQUES' AND vers = ?",
                         (fil.id_mention("master", "Mathématiques et informatique appliquées aux sciences humaines "
                                                   "et sociales - MIASHS"),)).fetchone()
    assert statut == ("valide", "Matteo (11360)")


@SANS_BASE
def test_insertion_des_masters_rendue_par_ses_seuls_liens_valides():
    # Règle 11.5 validée sur les maths (11360, 172 masters) puis sur l'info (11784, 281 masters, ligne à part) : les
    # masters rattachés lisent leur insertion, et eux seuls parmi les masters ; chacun porte la relecture de SON périmètre.
    con = lecture(VRAIE_BASE)
    par = {qui: {r[0] for r in con.execute("SELECT de FROM lien WHERE regle_id = 'paysage_mention_master' AND statut = "
                                           "'valide' AND relu_par = ?", (qui,))}
           for qui in ("Matteo (11360)", "Matteo (11784)", "Matteo (13521)", "Matteo (13645)")}
    # Lot L2 (27/10) : 93 masters neufs rangés « Maths » par leur secteur SISE (pluridisciplinaire sciences fondamentales)
    # entrent dans le périmètre maths et lisent la relecture 11360 de ce périmètre : 172 + 93 = 265. Point soumis à Matteo
    # dans la relecture groupée du lot (la décision visait le périmètre, ces masters n'y étaient pas encore).
    # Relectures 13645 (27/10) : le secteur « Pluridisciplinaire sciences » (discipline SISE 33) est validé en Maths ; ses
    # 33 masters qui ont une ligne InserSup lisent à leur tour la relecture 11360 du périmètre : 265 + 33 = 298 (mesure du
    # 27/10, base L3 d9ea37d57361 contre P1 b820966e8e45 : 33 neufs, tous « MM:Pluridisciplinaire sciences », 0 perdu).
    assert len(par["Matteo (11360)"]) == 298 and len(par["Matteo (11784)"]) == 281
    # Éco-gestion (13521, 26/10) : 1 111 masters, mesurés sur la base 2389eda134b9 reconstruite avec la décision (1 829 liens).
    assert len(par["Matteo (13521)"]) == 1111, len(par["Matteo (13521)"])
    # Relectures 13645 (27/10) : insertion validée pour les domaines neufs du lot L2 ; 4 816 masters (6 844 liens), mesurés
    # sur la base L3 (canonique 4993962823f9) ; plus aucun rattachement proposé.
    assert len(par["Matteo (13645)"]) == 4816, len(par["Matteo (13645)"])
    rattaches = par["Matteo (11360)"] | par["Matteo (11784)"] | par["Matteo (13521)"] | par["Matteo (13645)"]
    lus = {r[0] for r in con.execute("SELECT DISTINCT i.id FROM insertion_lue i JOIN formation f ON f.id = i.id "
                                     "WHERE f.type = 'master'")}
    assert lus == rattaches
    raisons = {r[0] for r in con.execute("SELECT v.raison FROM valeur v JOIN formation f ON f.id = v.id "
                                         "WHERE f.type = 'master' AND v.champ = 'insertion' AND v.id NOT IN "
                                         "(SELECT de FROM lien WHERE regle_id = 'paysage_mention_master')")}
    # Lot insertion, D-1 de l'éclaireur (go de Matteo 12124) : la raison d'avant le graphe, que ce test exigeait, était
    # fausse ; les masters sans lien portent la cause mesurée (masters_sans_ligne_68ab218c61f8.json).
    assert raisons == {fil.RAISONS_MASTER["mention_absente"], fil.RAISONS_MASTER["etablissement_absent"]}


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


CONCORDANCES_F1_1 = [("Mathématiques appliquées et sciences sociales", "sciences_fondamentales"),
                     ("Mathématique et informatique", "informatique")]


@SANS_BASE
def test_masters_valides_gardent_t_domaine(tmp_path):
    # F1-1 option A (Matteo 11360) : les masters restent sous T-DOMAINE, deux lignes de concordance relues les laissent
    # passer. Témoin : sans ces deux lignes, les mêmes 30 masters rougissent T-DOMAINE (refus fermé).
    assert not gd.controler(lecture(VRAIE_BASE), gd.References.charger())[0]
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(VRAIE_BASE, copie)
    con = sqlite3.connect(copie)
    retirees = sum(con.execute("DELETE FROM compatibilite_domaine WHERE systeme = 'insersup_sectdis' AND discipline = ? "
                               "AND domaine = ?", d).rowcount for d in CONCORDANCES_F1_1)
    assert retirees == 2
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


@SANS_BASE
def test_decision_sur_un_lien_absent_rougit_t_fil_decide():
    # liens_fil_decides.csv (Matteo 11360) : une décision qui ne désigne aucun lien construit ne décide rien.
    con = lecture(VRAIE_BASE)
    refs = fil.ReferencesFil.charger()
    assert len(refs.decides) == 16 and "T-FIL-DECIDE" not in fil.controler(con, refs)   # 6 de 11360, 10 de 11784
    refs.decides[("psup:28849", fil.id_mention("licence", "Droit"), "seconde_mention_double_licence")] = {
        "statut": "rejete", "relu_par": "test", "relu_le": "2026-10-04"}
    assert "T-FIL-DECIDE" in fil.controler(con, refs)
