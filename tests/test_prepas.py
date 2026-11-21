"""Lot prépas (ordre 2026-10-09-1335 ; décisions de Matteo 11993, 11998, 12001 ; D12 de Jarvis), critères sur les
sorties d'outils de `docs/couverture/prepas/CONCEPTION-lot-prepas.md`, section 6 (K0 et K-outil-1 à 4), plus B31 et B36.

Chaque garantie a son levier (ORIENTIA_SABOTAGE_V2) et le test qui doit rougir sous lui ; une garantie structurelle le
dit et dit par quel autre moyen elle est vérifiée. Comptes relevés le 09/10 sur la base 943d7a1d9d2d et sur les sources
du lot 7 (`~/projets/_orientai-ref/sources-lot7-prepas-2026-10-08/`, comptés là par un autre script, le 08/10).
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
from pathlib import Path

import pytest

from src.v2 import outils as o
from src.v2 import prepas
from src.v2 import verificateur as vf

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
MPSI_PARC, MP2I_CLEMENCEAU, CUPGE_LYON1, CS_CYBER = "psup:8182", "psup:32116", "psup:8340", "psup:40058"


def _base_prepas() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM formation WHERE id = ?", (MPSI_PARC,)).fetchone() is not None


pytestmark = pytest.mark.skipif(not _base_prepas(), reason="base C absente (METIERS_BASE)")


@pytest.fixture(scope="module")
def v2i():
    x = o.Outils(chemin_base=BASE, conversation=True, fil=True)
    x.activer_metiers(v06=True)
    return x


@pytest.fixture
def levier(monkeypatch):
    return lambda nom: monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", nom)


def _metiers(x, **a) -> str:
    return x.executer("metiers", a).texte


# ── K-outil-1 : metiers sur une prépa rend la chaîne, jamais de métier ─────────────────────
PREPAS = [{"id": MPSI_PARC}, {"id": MP2I_CLEMENCEAU}, {"mention": "MPSI"}, {"mention": "CPGE MPSI"},
          {"mention": "MP2I"}, {"mention": "prépa maths"}, {"mention": "classe préparatoire aux grandes écoles"},
          {"mention": "classe préparatoire mathématiques, physique et sciences de l'ingénieur"}, {"mention": "MP étoile"}]


@pytest.mark.parametrize("a", PREPAS)
def test_k_outil_1_metiers_sur_une_prepa_rend_la_chaine_sans_metier(v2i, a):
    r = v2i.executer("metiers", a)
    assert prepas.PHRASE_PREPA in r.texte and r.meta.get("enregistrements"), r.texte[:300]
    assert vf.metiers_nommes(r.texte, v2i.lexique_metiers) == []


@pytest.mark.parametrize("a", [{"id": CUPGE_LYON1}, {"mention": "CUPGE"}])
def test_k_outil_1_cupge_rend_sa_phrase_et_aucun_metier(v2i, a):
    t = _metiers(v2i, **a)
    assert prepas.PHRASE_CUPGE in t and prepas.PHRASE_PREPA not in t
    assert vf.metiers_nommes(t, v2i.lexique_metiers) == []


def test_k_outil_1_levier_prepa_metiers_rougit(v2i, levier):
    levier("prepa_metiers")
    assert prepas.PHRASE_PREPA not in _metiers(v2i, id=MPSI_PARC)
    assert prepas.PHRASE_PREPA not in _metiers(v2i, mention="MPSI")


def test_k_outil_1_structurel_aucun_lien_metier_depuis_une_prepa():
    """« Jamais de métier » tient aussi par la donnée : aucune prépa n'a de lien vers un métier (comptes-base du lot 7,
    Q10). Garantie structurelle, non sabotable par un levier ; vérifiée par ce compte, avec son témoin positif (licence
    de mathématiques : des métiers, même requête)."""
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        prepa = con.execute("SELECT COUNT(*) FROM metier_lu m JOIN formation f ON f.id = m.de "
                            "WHERE f.type IN ('cpge', 'cupge') OR f.intitule LIKE 'CUPGE - %'").fetchone()[0]
        temoin = con.execute("SELECT COUNT(*) FROM metier_lu WHERE de = 'dn:licence:MATHEMATIQUES'").fetchone()[0]
    assert prepa == 0 and temoin > 0


def test_k_outil_1_metier_nomme_reste_un_metier(v2i):
    """Un métier demandé par son nom (« ingénieur ») n'est pas une prépa : la chaîne ne s'y substitue pas."""
    assert prepas.PHRASE_PREPA not in _metiers(v2i, metier="ingénieur")


def test_k_outil_1_licence_et_master_ne_sont_pas_des_prepas(v2i):
    assert prepas.voie_demandee("licence Mathématiques") is None and prepas.voie_demandee("master MPI") is None
    assert prepas.PHRASE_PREPA not in _metiers(v2i, mention="licence Mathématiques")


# ── K-outil-2 : la chaîne est exacte, contre un compte indépendant ─────────────────────────
def test_k_outil_2_deuxiemes_annees_de_l_arrete():
    """Compte indépendant : les sigles entre parenthèses de la ligne de la voie, lus dans la copie de l'arrêté par une
    autre lecture (ligne entière, sans la règle du script)."""
    copie = (RACINE / "data/procedures/copies/legi-cpge-organisation-1995.txt").read_text(encoding="utf-8")
    for voie, attendu in (("MPSI", {"MP", "PSI", "MPI"}), ("MP2I", {"MP", "MPI", "PSI"})):
        ligne = next(lg for lg in copie.splitlines() if f"({voie}) conduit en seconde année" in lg)
        lu = set(re.findall(r"\((MP|MPI|PSI|PC|PT)\)", ligne.split("conduit en seconde année", 1)[1]))
        assert lu == attendu == set(prepas.CHAINE["arrete"]["voies"][voie]["deuxiemes_annees"])


def test_k_outil_2_sur_place_mesr(v2i):
    """Lycée du Parc (MPSI) : six 2e années ; Clemenceau (MP2I) : pas de MPI non étoilée, une MPI* (MESR 2025-2026).
    Lot A : les fiches des 8 voies ; celles qui ont la 2e année de leur voie sur place recoupent un compte indépendant
    (`docs/catalogue/apres-prepa/lot-a/mesure_mesr_voies.py`, autre script, 21/11)."""
    fiches = prepas.CHAINE["lycees"]["fiches"]
    assert fiches[MPSI_PARC]["sur_place"] == ["MP", "MP*", "MPI", "MPI*", "PSI", "PSI*"]
    assert fiches[MP2I_CLEMENCEAU]["sur_place"] == ["MP", "MP*", "MPI*", "PSI", "PSI*"]
    avant = [x for x in fiches.values() if x["voie"] in ("MPSI", "MP2I")]
    assert len(avant) == 166 and all(x["sur_place"] for x in avant)
    indep = json.loads((RACINE / "docs/catalogue/apres-prepa/lot-a/mesure_mesr_voies.json").read_text(encoding="utf-8"))
    assert {v: sum(1 for x in fiches.values() if x["voie"] == v and x["sur_place"]) for v in indep} == {
        v: x["deuxieme_sur_place"] for v, x in indep.items()}
    assert sum(x["deuxieme_sur_place"] for x in indep.values()) == 630   # une mesure sur zéro fiche échouerait
    t = v2i.executer("suites", {"id": MPSI_PARC}).texte
    assert "Dans ce lycée (Lycée du Parc) en 2025-2026" in t and "MP*" in t


@pytest.mark.skipif(prepas.SCEI is None, reason="SCEI retiré")
def test_k_outil_2_scei_recoupe_le_compte_independant():
    """Compte indépendant des 9 pages SCEI 2026 par les scripts du lot 7 (parse_scei.py et classe_scei.py, autre
    parseur, écrits le 08/10), relevé le 21/11 dans `docs/catalogue/apres-prepa/lot-a/compte_scei2026_independant.json`.
    Le classement du lot 7 avait la faille de casse de la règle servie (constat R1 B1) : il est rejoué avec la seule
    casse corrigée (`lot-a/classe_scei_lot7_casse.py`), règle de libellé toujours, donc indépendante du marqueur de
    structure qu'emploie le collecteur.
    Lignes étoilées : SCEI en compte une de plus par filière, la ligne « 0* » (aucune place), qui n'a ni `places` ni
    `places_communes`."""
    f = prepas.SCEI["filieres"]
    indep = json.loads((RACINE / "docs/catalogue/apres-prepa/lot-a/compte_scei2026_independant.json").read_text(
        encoding="utf-8"))
    assert set(f) == set(indep) and len(f) == 9
    for fil, x in f.items():
        i = indep[fil]
        assert (x["lignes_ecole"], x["lignes_avec_integre"], x["integres_lignes_ecole"], x["part_5_premieres"],
                len(x["agregats_ecartes"])) == (i["lignes_ecole"], i["lignes_avec_integre"], i["integres"],
                                                i["part_5_premieres"], i["agregats"]), fil
        communes = sum(1 for b in x["banques"] for e in b["ecoles"] if e["places_communes"])
        assert communes in (i["lignes_places_etoilees"], i["lignes_places_etoilees"] - 1), fil
    assert all(not x["ecole"].startswith("Concours") for fil in f.values() for b in fil["banques"] for x in b["ecoles"])


@pytest.mark.skipif(prepas.SCEI is None, reason="SCEI retiré")
def test_k_outil_2_concours_rend_les_ecoles_d_une_banque(v2i):
    t = v2i.executer("suites", {"mention": "MPSI", "concours": "Mines-Ponts"}).texte
    assert "MINES Paris" in t and "Ecole Nationale des Ponts et Chaussées" in t and "https://concoursminesponts.fr/" in t
    x = v2i.executer("suites", {"mention": "MP2I", "concours": "X-ENS"}).texte
    assert "ECOLE POLYTECHNIQUE" in x


def test_k_outil_2_concours_hors_prepa_refuse(v2i):
    r = v2i.executer("suites", {"mention": "Mathématiques", "concours": "Mines-Ponts"})
    assert r.erreur == "filtre_invalide"


def test_k_outil_2_licence_garde_ses_suites(v2i):
    t = v2i.executer("suites", {"mention": "Mathématiques"}).texte
    assert t.startswith("Suites officielles de licence Mathématiques") and prepas.PHRASE_PREPA not in t


# ── K-outil-3 : ni « mène à » une école, ni chance, ni taux ; la dispersion d'abord ────────
def _chaines(v2i) -> list[str]:
    demandes = [{"id": MPSI_PARC}, {"id": MP2I_CLEMENCEAU}, {"mention": "MPSI"}, {"mention": "MP2I"},
                {"mention": "MP"}, {"mention": "prépa"}, {"mention": "MPSI", "concours": "Centrale"}]
    return [v2i.executer("suites", a).texte for a in demandes]


def test_k_outil_3_aucune_promesse_dans_les_sorties(v2i):
    for t in _chaines(v2i):
        for ph in vf._phrases(t.replace(prepas.LIBELLE_A_REPRENDRE, "")):    # la consigne cite ce qu'elle interdit
            assert not re.search(r"\bm[èe]ne(?:nt)? (?:à|aux|vers)\b|d[ée]bouche(?:nt)? sur|permet d['’]int[ée]grer",
                                 ph, re.I), ph
            assert not re.search(r"taux d['’]int[ée]gration\s*(?:de|:)\s*\d", ph, re.I), ph


@pytest.mark.skipif(prepas.SCEI is None, reason="SCEI retiré")
def test_k_outil_3_dispersion_avant_les_ecoles_et_trois_bornes(v2i):
    t = v2i.executer("suites", {"mention": "MPSI"}).texte
    for fil in ("MP", "PSI", "MPI"):
        ligne = next(lg for lg in t.splitlines() if lg.startswith(f"- Distribution observée en {fil} "))
        assert prepas.BORNES in ligne
        assert ligne.index("les 5 premières lignes pèsent") < ligne.index("Les plus fréquentes"), ligne


@pytest.mark.skipif(prepas.SCEI is None, reason="SCEI retiré")
def test_k_outil_3_levier_sans_dispersion_rougit(v2i, levier):
    levier("prepa_sans_dispersion")
    t = v2i.executer("suites", {"mention": "MPSI"}).texte
    assert "Les plus fréquentes" in t and "les 5 premières lignes pèsent" not in t


@pytest.mark.skipif(prepas.SCEI is None, reason="SCEI retiré")
def test_k_outil_3_parts_adossees_par_valeurs_structurees(v2i):
    r = v2i.executer("suites", {"mention": "MPSI"})
    v = vf.verifier("Les 5 premières écoles pèsent 13,6 % des intégrés en MP.", r.valeurs)
    assert v["adosses"] and not v["non_adosses"]
    # témoin négatif (lot A, 21/11) : la tolérance de pourcentage adosse aussi 14,1 % (le chiffre de 2025) ; un chiffre
    # éloigné ne l'est pas, sinon ce test ne prouverait rien
    t = vf.verifier("Les 5 premières écoles pèsent 47,2 % des intégrés en MP.", r.valeurs)
    assert t["non_adosses"] and not t["adosses"]


# ── K-outil-4 : retrait de SCEI d'un seul geste ────────────────────────────────────────────
def test_k_outil_4_fichier_absent_aucune_donnee_scei(v2i, monkeypatch, tmp_path):
    assert prepas.charger_scei(tmp_path / "absent.json") is None
    monkeypatch.setattr(prepas, "SCEI", prepas.charger_scei(tmp_path / "absent.json"))
    for t in _chaines(v2i):
        assert "SCEI" not in t and "intégrés" not in t and "ENSIMAG" not in t and "MINES Paris" not in t, t
        assert prepas.CHAINE["ministere"]["banques_filiere"] in t
    assert prepas.formes_ecoles() == {}


@pytest.mark.skipif(prepas.SCEI is None, reason="SCEI retiré")
def test_k_outil_4_temoin_fichier_present_scei_servi(v2i):
    assert any("SCEI" in t and "intégrés" in t for t in _chaines(v2i))


def test_k_outil_4_un_seul_lecteur_du_fichier_scei():
    """Garantie structurelle : seul src/v2/prepas.py lit le fichier SCEI servi (le constructeur l'écrit). Lot A : le nom
    du fichier est celui que `prepas` lit ; il existe, à plat dans src/v2 (sous src_v2_sha), et il est le seul de son
    espèce (pas de 2025 resté à côté)."""
    nom = prepas._SCEI_FICHIER.stem
    assert nom == "prepas_scei_2026" and prepas._SCEI_FICHIER.is_file()
    assert prepas._SCEI_FICHIER.parent == RACINE / "src/v2"
    assert sorted(p.name for p in (RACINE / "src/v2").glob("prepas_scei_*.json")) == ["prepas_scei_2026.json"]
    lecteurs = [p for p in (RACINE / "src").rglob("*.py")
                if nom in p.read_text(encoding="utf-8") and p.name != "prepas.py"]
    assert lecteurs == [], lecteurs


# ── A3, A4, A5 et B31 (test d'accès, D4) ───────────────────────────────────────────────────
def _ids(t: str) -> set[str]:
    return set(re.findall(r"psup(?:_app)?:\d+", t))


def _type(con, ids) -> set[str]:
    return {r[0] for r in con.execute(f"SELECT DISTINCT filiere FROM formation WHERE id IN ({','.join('?' * len(ids))})",
                                      list(ids))}


def test_a3_nom_complet_et_classe_preparatoire_trouvent_des_prepas(v2i):
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        t = v2i.executer("chercher_formations", {"intitule_contient": "mathématiques, physique et sciences de "
                                                                      "l'ingénieur"}).texte
        assert _type(con, _ids(t)) == {"MPSI"} and "124 formation(s)" in t
        t = v2i.executer("chercher_formations", {"intitule_contient": "classe préparatoire"}).texte
        assert {r[0] for r in con.execute(f"SELECT DISTINCT type FROM formation WHERE id IN "
                                           f"({','.join('?' * len(_ids(t)))})", list(_ids(t)))} <= {"cpge", "cupge"}


def test_a3_le_sigle_seul_reste_la_recherche_d_avant(v2i):
    """Rejeu du 09/10 : « MP2I » (sigle exact) était relu comme une prépa, sortie identique mais annotée."""
    for sigle in ("MP2I", "MPSI", "mp2i"):
        t = v2i.executer("chercher_formations", {"intitule_contient": sigle, "types": ["cpge"]}).texte
        assert "lu_comme" not in t, sigle


def test_a3_levier_mentions_ignorees_rougit(v2i, levier):
    levier("prepa_mentions_ignorees")
    t = v2i.executer("chercher_formations", {"intitule_contient": "mathématiques, physique et sciences de "
                                                                  "l'ingénieur"}).texte
    assert "124 formation(s)" not in t


def test_a4_prepa_info_dit_les_mp2i_en_secondaire(v2i):
    t = v2i.executer("chercher_formations", {"types": ["cpge"], "domaines": ["info"]}).texte
    # Train 1 (catalogue 2026, mesuré le 17/11 contre la base v2t) : 41 -> 42 MP2I (1 neuve).
    assert "domaine SECONDAIRE" in t and "MP2I 42" in t


def test_a5_la_prepa_de_lyon_1(v2i):
    t = v2i.executer("trouver_formation", {"texte": "prépa université Lyon 1"}).texte
    assert t.splitlines()[1].startswith(f"- [{CUPGE_LYON1}]"), t[:400]


def test_b31_cupge_par_intitule(v2i):
    t = v2i.executer("chercher_formations", {"types": ["cupge"], "limite": 50}).texte
    # 26 depuis le lot 1 éco-gestion (3 CUPGE des écoles de commerce, règle E09), 23 avant. Train 1 (catalogue 2026,
    # mesuré le 17/11 contre la base v2t) : 32 = 26 - 2 sorties + 8 neuves.
    assert "32 formation(s)" in t and "psup:16920" in t        # Nantes « Parcours scientifique renforcé », typée autre
    t = v2i.executer("trouver_formation", {"texte": "parcours scientifique renforcé", "types": ["cupge"]}).texte
    assert "psup:16920" in t


def test_b31_structurel_en_base_le_levier_du_code_est_inerte(v2i, levier):
    """B31 est corrigé dans la base du lot PASS/LAS (règle T12, contrôle T-B31-PREFIXE falsifié par
    b31_prefixe_partout, tests/test_pass_las_base.py) : le levier du code ne retire plus rien. Garantie devenue
    structurelle ; elle est vérifiée par la construction et par les comptes de la base, plus par ce levier."""
    levier("prepa_cupge_type_stocke")
    assert "32 formation(s)" in v2i.executer("chercher_formations", {"types": ["cupge"], "limite": 50}).texte


# ── lire_fiche : la fiche d'une prépa dit qu'elle ne mène à aucun métier et où lire sa suite ─
def test_lire_fiche_prepa(v2i):
    t = v2i.executer("lire_fiche", {"id": MPSI_PARC}).texte
    assert "ne mène directement à aucun métier" in t and "MP, MP*, MPI, MPI*, PSI, PSI*" in t
    assert "ne mène directement à aucun métier" not in v2i.executer("lire_fiche", {"id": CS_CYBER}).texte
    # Éclaireur du 09/10 (P6) : une CUPGE ne reçoit pas la phrase des CPGE.
    cupge = v2i.executer("lire_fiche", {"id": CUPGE_LYON1}).texte
    assert prepas.PHRASE_CUPGE in cupge and "ne délivre pas de diplôme" not in cupge


# ── B36 : la condition d'accès d'un CS, recopiée de son arrêté ─────────────────────────────
def test_b36_acces_cs_dans_metiers_et_lire_fiche(v2i):
    for t in (_metiers(v2i, id=CS_CYBER), v2i.executer("lire_fiche", {"id": CS_CYBER}).texte,
              _metiers(v2i, mention="CS services numériques aux organisations")):
        assert "titulaires des baccalauréats professionnels, des baccalauréats technologiques et des baccalauréats " \
               "généraux" in t, t[:400]
        assert "BTS" not in t.split("Accès en formation", 1)[1].split("\n", 1)[0]


def test_b36_levier_cs_sans_acces_rougit(v2i, levier):
    levier("cs_sans_acces")
    assert "Accès en formation" not in _metiers(v2i, id=CS_CYBER)


def test_b36_acces_recopie_du_pdf():
    """La phrase servie est celle de l'arrêté (constructeur : _phrase sur le texte du PDF, sha256 noté)."""
    c = prepas.CS_ACCES["cs"]
    assert c["dn:cs:CYBERSECURITE"]["acces"].startswith("L’accès en formation à la spécialité « cybersécurité »")
    assert c["dn:cs:SERVICES NUMERIQUES AUX ORGANISATIONS"]["acces"].startswith(
        "L'accès en formation à la mention complémentaire services numériques aux organisations")
    assert all(len(x["sha256_pdf"]) == 64 for x in c.values())


# ── Relevés de mesure (D3) : ils comptent, ils ne modifient rien ───────────────────────────
REPONSE_Q8 = ("La MPSI ne débouche pas directement sur un métier : c'est une première année de prépa scientifique.\n\n"
              "- **École d'ingénieurs** → les métiers d'ingénieur dans de très nombreux domaines. Parmi les métiers de "
              "ma base figurent par exemple ingénieur/e logiciel, data scientist ou actuaire.")


def test_mesure_f9_voit_la_forme_reelle_de_q8(v2i):
    """Forme réelle (rebanc ménage, p1 Q8.1, extrait) : la prépa en tête, les métiers dans une puce. Portée réponse."""
    r = vf.prepa_metiers(REPONSE_Q8, v2i.lexique_metiers)
    assert r and not any(x["meme_phrase"] for x in r)
    assert vf.prepa_metiers(REPONSE_Q8.replace("MPSI", "licence").replace("prépa", "licence"),
                            v2i.lexique_metiers) == []


def test_mesures_hors_des_listes_de_reecriture_et_de_retrait():
    """D3 : aucun relevé de mesure ne peut déclencher une réécriture ni un retrait."""
    assert not set(vf.PREPA_MESURES) & (set(vf.F06_REECRIT) | set(vf.F06_RETIRE))


def test_mesure_mene_a_et_ecole_non_adossee():
    ecoles = {"centrale lyon": "Centrale Lyon"}
    assert vf.prepa_mene_a("La MPSI mène à Centrale Lyon.", ecoles)
    assert not vf.prepa_mene_a("La MP prépare aux concours de la banque Centrale-Supélec, qui recrutent pour Centrale "
                               "Lyon.", ecoles)
    assert vf.ecoles_non_adossees("Pense à Centrale Lyon.", ecoles, ["rien"])
    assert not vf.ecoles_non_adossees("Pense à Centrale Lyon.", ecoles, ["... Centrale Lyon ..."])
