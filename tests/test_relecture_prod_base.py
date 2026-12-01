"""PR B de la relecture de la prod (ordre 2026-11-17-2011) : corrections de la construction de la base.

Chaque correction a son témoin, et chaque témoin rougit soit sous un levier de sabotage, soit rejoué sur le code
d'avant la correction (e38961b5, `git archive` dans un dossier jetable : trace dans la description de la PR).
Détail des mécanismes : docs/catalogue/revue/RAPPORT-relecture-prod.md et docs/catalogue/revue/relecture-prod/M*.md.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from src.collect import session_catalogue as sc
from src.collect.alternance import Alternance
from src.collect.communes import ReferentielCommunes
from src.collect.domaines import charger_table
from src.collect.valeur_sourcee import Referentiel

FIX_A = Path(__file__).parent / "fixtures/etape_a"
FIX_B = Path(__file__).parent / "fixtures/etape_b"


# ── R2 : département sur trois caractères du jeu apprentissage ──────────────────────────────────────────────
@pytest.fixture(scope="module")
def communes() -> ReferentielCommunes:
    return ReferentielCommunes(FIX_A / "cog_extrait.csv")


@pytest.mark.parametrize("ville,dep,code", [
    ("Montluçon", "003", "03185"),   # forme du jeu apprentissage (« 078 », « 003 »)
    ("Montluçon", "03", "03185"),    # forme du jeu principal, inchangée
    ("Borgo", "02B", "2B042"),       # Corse sur trois caractères
    ("Schoelcher", "972", "97229"),  # outre-mer : trois chiffres, inchangé
])
def test_r2_departement_trois_caracteres_resolu(communes, ville, dep, code):
    assert communes.resoudre(ville, dep).code_insee == code


def test_r2_ligne_apprentissage_rattachee_a_sa_commune(communes):
    """Une ligne d'apprentissage d'un autre établissement, même diplôme, même commune : rattachée par la commune."""
    ref = Referentiel({"parcoursup_apprentissage_2025": {"telecharge_le": "2026-09-23"}})
    ligne = {"cod_aff_form": "1", "cod_uai": "0030002B", "g_ea_lib_vx": "CFA", "ville_etab": "Montluçon",
             "dep": "003", "form_lib_voe_acc": "BTS - Services", "fil_lib_voe_acc": "Tourisme - en apprentissage"}
    fiche = {"cod_uai": "0030001A", "code_insee": "03185", "form_lib_voe_acc": "BTS - Services",
             "filiere_detaillee": "Tourisme"}
    valeur = Alternance([ligne], communes, ref).rattacher(fiche)["valeur"]
    assert valeur["existe_en_apprentissage"] is True
    assert [f["rattachee_par"] for f in valeur["formations"]] == ["commune"]


# ── M4 : sélectivité vide = rien n'est dit ─────────────────────────────────────────────────────────────────
@pytest.fixture(scope="module")
def apprentissage():
    sources = json.loads((FIX_B / "sources.json").read_text(encoding="utf-8"))
    return sources["apprentissage"][0]


@pytest.mark.parametrize("select_form,attendu", [
    ("", None), (None, None), ("True", "formation sélective"), ("False", "formation non sélective"),
])
def test_m4_selectivite_vide_reste_vide(apprentissage, select_form, attendu):
    ligne = dict(apprentissage, select_form=select_form)
    ref = Referentiel({"parcoursup_apprentissage_2025": {"telecharge_le": "2026-09-23"}})
    alt = Alternance([ligne], ReferentielCommunes(FIX_B / "cog_extrait.csv"), ref)
    fiches = alt.fiches(charger_table(), domaines=None, filis=None)
    assert [f["selectivite_code"] for f in fiches] == [attendu]


ENTETE = ["session", "cod_aff_form", "cod_uai", "g_ea_lib_vx", "contrat_etab", "dep", "dep_lib", "region_etab_aff",
          "acad_mies", "ville_etab", "fili", "form_lib_voe_acc", "fil_lib_voe_acc", "lib_for_voe_ins",
          "lib_comp_voe_ins", "lien_form_psup", "g_olocalisation_des_formations", "select_form"]
ENTETE_CAT = ["annee", "gta", "etab_uai", "etab_nom", "tc", "tf", "nm", "fl", "app", "aut", "region", "departement",
              "commune", "fiche", "etab_gps", "code_formation"]
EPREUVES = "Des épreuves de sélection sont mises en place pour candidater à cette formation"


def _ecrire(p: Path, entete: list[str], lignes: list[dict]) -> Path:
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=entete, delimiter=";")
        w.writeheader()
        for li in lignes:
            w.writerow({k: li.get(k, "") for k in entete})
    return p


def _session(gta, select):
    return {"session": "2025", "cod_aff_form": gta, "cod_uai": "0750001A", "g_ea_lib_vx": "Lycée A",
            "contrat_etab": "Public", "dep": "75", "dep_lib": "Paris", "acad_mies": "Paris", "ville_etab": "Paris",
            "fili": "BTS", "form_lib_voe_acc": "BTS - Services", "fil_lib_voe_acc": "Tourisme", "select_form": select}


def _cat(gta, app="", aut=""):
    return {"annee": "2026", "gta": gta, "etab_uai": "0750001A", "etab_nom": "Lycée A", "tc": "Publics",
            "tf": "BTS", "nm": "BTS - Tourisme", "fl": "Tourisme", "app": app, "aut": aut, "region": "IdF",
            "departement": "Paris", "commune": "Paris", "fiche": "https://x", "code_formation": "100"}


@pytest.fixture
def jeu_m4(tmp_path):
    app = "Formations en apprentissage"
    cat = [_cat("1"), _cat("2", app=app),                                        # présentes en 2025
           _cat("10", aut=EPREUVES), _cat("11"),                                  # neuves Parcoursup
           _cat("20", app=app, aut=f"Licence Accès Santé (LAS),{EPREUVES}"),      # neuve app, mention accolée
           _cat("21", app=app)]                                                   # neuve app, rien de dit
    return (_ecrire(tmp_path / "cat.csv", ENTETE_CAT, cat),
            {"psup": _ecrire(tmp_path / "psup.csv", ENTETE, [_session("1", "formation non sélective")]),
             "app": _ecrire(tmp_path / "app.csv", ENTETE, [_session("2", "False")])})


def test_m4_selective_seulement_sur_la_mention_du_catalogue(jeu_m4):
    cat, sessions = jeu_m4
    fichiers, _ = sc.construire("2026", cat, sessions)
    sel = {e: {li["cod_aff_form"]: li["select_form"] for li in v} for e, v in fichiers["sorties"].items()}
    assert sel["psup"] == {"1": "formation non sélective", "10": "formation sélective", "11": ""}
    assert sel["app"] == {"2": "False", "20": "True", "21": ""}


def test_m4_falsification(jeu_m4, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CATALOGUE", "selection")
    with pytest.raises(AssertionError):
        test_m4_selective_seulement_sur_la_mention_du_catalogue(jeu_m4)


# ── M20 : nom du département rempli depuis son code ──────────────────────────────────────────────────────
def _lignes_m20():
    from src.collect.base_etape_c import Lignes
    l = Lignes()
    l.lieu = [
        {"id": "psup:1", "code_departement": "75", "departement": "Paris"},
        {"id": "psup:2", "code_departement": "79", "departement": "Deux-Sèvres"},
        {"id": "psup:3", "code_departement": "79", "departement": "Deux-sèvres"},
        {"id": "psup:4", "code_departement": "79", "departement": "Deux-Sèvres"},
        {"id": "mm:1", "code_departement": "75", "departement": None},
        {"id": "univ:1", "code_departement": "79", "departement": None},
        {"id": "mm:2", "code_departement": "98", "departement": None},      # code qu'aucun lieu ne nomme
        {"id": "mm:3", "code_departement": None, "departement": None},
    ]
    return l


def test_m20_departement_rempli_depuis_son_code(sabotage=None):
    from src.collect.base_etape_c import Constructeur
    l = _lignes_m20()
    Constructeur.remplir_departements(l, sabotage)
    dep = {li["id"]: li["departement"] for li in l.lieu}
    assert (dep["mm:1"], dep["univ:1"], dep["mm:2"], dep["mm:3"]) == ("Paris", "Deux-Sèvres", None, None)
    assert l.comptes == {"lieux_departement_nomme_par_son_code": 2, "lieux_departement_sans_nom": 1}


def test_m20_falsification():
    from src.collect.base_etape_c import SABOTAGES
    assert "departement_vide" in SABOTAGES
    with pytest.raises(AssertionError):
        test_m20_departement_rempli_depuis_son_code(sabotage="departement_vide")


# ── M9 : définitions du taux d'accès et de la part admise dès l'ouverture ───────────────────────────────────
def _champs():
    from src.collect.base_etape_c import TABLE_CHAMPS
    with open(TABLE_CHAMPS, encoding="utf-8") as f:
        return {r["champ"]: r for r in csv.DictReader(f, delimiter=";")}


def test_m9_definitions_lues_par_le_moteur():
    """Ce que le moteur rend (`_definition_courte`) : la lecture juste, pour les deux espaces du taux d'accès."""
    from src.eval.format_d import _definition_courte
    champs = _champs()
    taux, part = _definition_courte(champs["taux_acces"]), _definition_courte(champs["part_admis_debut_pp"])
    # Ordre 2026-11-30-2035 : la phrase validée par Matteo (Telegram 16149) remplace « la part des candidats classés
    # jusqu'au rang du dernier appelé… » (illisible pour ses testeurs) ; « rang du dernier appelé » ne sort plus en clair.
    # Ce que M9 garde reste vrai : les deux espaces, et une part qui n'est pas celle des propositions acceptées.
    assert "Pour un master" in taux and "candidatures" in taux and "rang du dernier appelé" not in taux
    assert "ou en auraient reçu une" in taux and "d'autres l'ont refusée" in taux
    assert "reçu leur proposition dès l'ouverture" in part and "non la part de ceux qui l'ont acceptée" in part
    # M19 : plus de double négation sous « Ne dit pas : »
    assert not champs["taux_acces"]["ne_dit_pas"].lower().startswith("pas ")


# ── M13 : « nouvelle au catalogue » sur des formations qui ont un historique ─────────────────────────────────
NOUVELLE = "formation absente des données Parcoursup 2025 : nouvelle au catalogue 2026, les chiffres de sa première session ..."
PAGE_NEUVE = "formation nouvelle au catalogue 2026 : pas encore de session, donc pas de chiffres de candidats"


def _base_m13(tmp_path, monkeypatch, raisons: dict[str, str], pages: dict[str, str], anciennes: set[str]):
    import sqlite3
    c25 = _ecrire(tmp_path / "c25.csv", ["gta", "code_formation"], [{"gta": "46", "code_formation": "1"}])
    monkeypatch.setattr(sc, "chemin_verifie", lambda nom: c25)
    monkeypatch.setattr(sc, "fiches_du_catalogue", lambda *_: {"neuves": set(raisons), "sorties": set(),
                                                             "sans_chiffres_publies": set()})
    con = sqlite3.connect(tmp_path / "b.sqlite")
    con.execute("CREATE TABLE valeur (id TEXT, session TEXT, statut TEXT, raison TEXT, source_id TEXT)")
    con.executemany("INSERT INTO valeur VALUES (?, '2025', 'non_disponible', ?, 'parcoursup_2025')", raisons.items())
    con.executemany("INSERT INTO valeur VALUES (?, '2025', 'non_disponible', ?, 'page_publique_parcoursup')",
                    pages.items())
    con.executemany("INSERT INTO valeur VALUES (?, '2024', 'disponible', NULL, 'parcoursup_2024')",
                    [(i,) for i in anciennes])
    return con


def test_m13_raison_d_une_neuve_presente_avant():
    from src.collect.base_etape_c import raison_absente_presente_avant, raison_page
    r = raison_absente_presente_avant("2025", ["2023", "2024"])
    assert r.startswith("formation absente des données Parcoursup 2025") and "présente dans celles de 2023 et 2024" in r
    assert "nouvelle" not in r and "première session" not in r
    assert raison_page("page non relevée", "2025", True, False, ["2024"]) == raison_absente_presente_avant("2025", ["2024"])
    assert raison_page("page non relevée", "2025", True, False, []) == PAGE_NEUVE


def test_m13_controle_attend_presente_avant(tmp_path, monkeypatch):
    from src.collect.base_etape_c import raison_absente_presente_avant
    juste = raison_absente_presente_avant("2025", ["2024"])
    con = _base_m13(tmp_path, monkeypatch, {"psup:40": NOUVELLE, "psup:41": juste},
                    {"psup:40": PAGE_NEUVE, "psup:41": juste}, anciennes={"psup:41"})
    assert sc.controler_raisons(con) == {}
    con.close()
    (tmp_path / "b.sqlite").unlink()
    faux = _base_m13(tmp_path, monkeypatch, {"psup:40": NOUVELLE, "psup:41": NOUVELLE},
                     {"psup:40": PAGE_NEUVE, "psup:41": PAGE_NEUVE}, anciennes={"psup:41"})
    assert {f[0] for f in sc.controler_raisons(faux)["T-CATALOGUE-RAISON"]} == {"psup:41"}


def test_m13_oui_d_alternance_tire_du_catalogue(sabotage=None):
    from src.collect.base_etape_c import source_alternance_du_catalogue as s
    neuves = {"psup_app:53773", "psup_app:1"}
    assert s(["psup_app:53773"], neuves, "2026", sabotage) == ("cartographie_parcoursup_2026", "catalogue Parcoursup 2026")
    assert s(["psup_app:53773", "psup_app:9"], neuves, "2026", sabotage) is None   # un lien de 2025 suffit
    assert s([], neuves, "2026", sabotage) is None and s(["psup_app:1"], neuves, None, sabotage) is None


def test_m13_falsification():
    from src.collect.base_etape_c import SABOTAGES
    assert {"ancienne_dite_nouvelle", "alternance_catalogue_datee_2025"} <= set(SABOTAGES)
    with pytest.raises(AssertionError):
        test_m13_oui_d_alternance_tire_du_catalogue(sabotage="alternance_catalogue_datee_2025")


# ── M5 : montant unique sans période, montant sous condition ──────────────────────────────────────────────────────
TEXTE_CONDITION = ("8500 euros en 2025 (pour les personnes en reconversion professionnelle ; formation prise en charge "
                   "par la Région pour les étudiants en voie initiale)")


def test_m5_condition_lue_dans_la_precision():
    from src.collect.couts import lire_cout_onisep
    assert lire_cout_onisep(TEXTE_CONDITION).sous_condition is True
    assert lire_cout_onisep("6600 euros en 2025 (3300 euros par an)").sous_condition is False


def test_m5_montant_sous_condition_hors_du_champ_chiffre():
    from src.collect.couts import CalculCout
    ref = Referentiel({"onisep_ideo_actions_es": {"telecharge_le": "2026-09-23"}})
    c = CalculCout([], ref, doubles={})
    v = c._depuis_onisep({CalculCout.COL_COUT: TEXTE_CONDITION, CalculCout.COL_ID: "AF.1"}, "onisep_uai")["valeur"]
    assert (v["scolarite_total_eur"], v["scolarite_annuel_eur"], v["fourchette_eur"]) == (None, None, None)
    assert v["montant_sous_condition"] is True and v["texte_source"] == TEXTE_CONDITION
    simple = c._depuis_onisep({CalculCout.COL_COUT: "6600 euros en 2025", CalculCout.COL_ID: "AF.2"}, "onisep_uai")
    assert simple["valeur"]["scolarite_total_eur"] == 6600 and simple["valeur"]["montant_sous_condition"] is None


def test_m5_falsification(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_COUTS", "condition_montree")
    with pytest.raises(AssertionError):
        test_m5_montant_sous_condition_hors_du_champ_chiffre()


def test_m5_jamais_du_cycle_sans_la_source():
    champs = _champs()
    t = champs["cout.scolarite_total_eur"]
    assert "cycle" not in t["libelle"] and "période non précisée" in t["libelle"]
    c = champs["cout.montant_sous_condition"]
    assert c["parent"] == "cout" and c["type_valeur"] == "booleen" and c["montre_au_modele"] == "1"


# ── M8 : part sur un dénominateur nul ────────────────────────────────────────────────────────────────────────────────
def _ligne(champ, n, session="2025"):
    return {"id": "psup:1", "champ": champ, "session": session, "valeur_num": n, "statut": "disponible", "raison": None}


def test_m8_part_sur_zero_non_disponible():
    from src.collect.base_etape_c import parts_sans_denominateur
    sans_admis = [_ligne("admis_bilan_final", 0), _ligne("part_femmes", 0), _ligne("part_mention_tb", 0)]
    sans_neo = [_ligne("admis_bilan_final", 4), _ligne("part_neobacheliers", 0), _ligne("part_femmes", 50),
                _ligne("part_mention_tb", 0), _ligne("part_boursiers", 0)]
    terminale = [_ligne("admis_bilan_final", 12), _ligne("part_acces_general", 0), _ligne("part_acces_techno", 0),
                 _ligne("part_acces_pro", 0), _ligne("part_femmes", 0)]
    assert parts_sans_denominateur(sans_admis) == 2
    assert [li["statut"] for li in sans_admis] == ["disponible", "non_disponible", "non_disponible"]
    assert sans_admis[1]["raison"] == "aucun admis en 2025 : cette part n'a pas de dénominateur"
    assert parts_sans_denominateur(sans_neo) == 2
    assert {li["champ"]: li["statut"] for li in sans_neo}["part_femmes"] == "disponible"   # parmi tous les admis : 50 %
    assert "néo-bachelier" in sans_neo[3]["raison"]
    assert parts_sans_denominateur(terminale) == 3
    assert terminale[4]["statut"] == "disponible" and terminale[4]["valeur_num"] == 0     # 0 % de femmes sur 12 : vrai


def _constructeur_nu(sabotage=None):
    from src.collect import base_etape_c as bc
    c = bc.Constructeur.__new__(bc.Constructeur)
    c.l, c.sabotage = bc.Lignes(), sabotage
    c.champs = bc.charger_champs()
    c.pages_psup, c.pages_mm, c.presentes, c.manifeste_pages = {}, {}, {}, {}
    c._neuves_catalogue, c._non_publiees_catalogue = set(), set()
    from src.collect.pages_publiques import lire_mm, pourcentage_affiche
    c.lire_mm, c.pourcentage = lire_mm, pourcentage_affiche
    return c


def test_m8_construction_passe_par_admission(sabotage=None):
    """Le crochet est posé dans `admission` : une fiche Parcoursup à 0 admis n'a plus de part à 0 %."""
    c = _constructeur_nu(sabotage)
    f = {"cod_aff_form": "1", "admission": {"volumes": {"admis_total": 0, "voeux_phase_principale": 3},
                                            "historique": {}},
         "profil_admis": {"femmes_pct": 0, "mentions_pct": {"tb": 0}}}
    c.admission(f, "psup:1", "psup", "bts")
    v = {li["champ"]: li for li in c.l.valeur if li["session"] == "2025"}
    assert v["admis_bilan_final"]["valeur_num"] == 0
    assert v["part_femmes"]["statut"] == "non_disponible" and v["part_mention_tb"]["statut"] == "non_disponible"


def test_m8_falsification():
    with pytest.raises(AssertionError):
        test_m8_construction_passe_par_admission(sabotage="part_sur_zero")


# ── M2 option A : page non relevée -> données ouvertes 2025, deux notions seulement ──────────────────────────────────
def test_m2_page_non_relevee_reprend_l_open_data(sabotage=None):
    c = _constructeur_nu(sabotage)
    f = {"cod_aff_form": "7", "admission": {"volumes": {"voeux_phase_principale": 120, "classes_phase_principale": 80,
                                                        "admis_total": 20}}}
    c.page_postbac("psup:7", "psup", "7", f)
    v = {li["champ"]: li for li in c.l.valeur if li["session"] == "2025"}
    assert (v["candidats_ont_postule"]["valeur_num"], v["candidats_classes"]["valeur_num"]) == (120, 80)
    assert v["candidats_ont_postule"]["source_id"] == "parcoursup_2025"
    assert "données ouvertes 2025" in v["candidats_ont_postule"]["millesime"]
    # jamais les admis au bilan final ni la répartition par bac
    assert v["candidats_ont_choisi_d_integrer"]["statut"] == "non_disponible"
    assert v["repartition_admis_bac_general"]["statut"] == "non_disponible"


def test_m2_master_non_releve_reprend_l_open_data(sabotage=None):
    c = _constructeur_nu(sabotage)
    m = {"eta_uai": "0751234A", "ifc": "1234567890AB", "n_can_pp": 300, "n_can_pc": 0, "rang_dernier_appele_pp": 60,
         "col": 25, "alternance": "0"}
    c.page_master("mm:1", m)
    v = {(li["champ"], li["session"]): li for li in c.l.valeur}
    assert v[("capacite_accueil", "2025")]["valeur_num"] == 25 and v[("capacite_accueil", "2026")]["statut"] == "non_disponible"
    assert v[("candidatures_campagne_precedente", "2025")]["valeur_num"] == 300
    assert v[("taux_acces", "2025")]["statut"] == "disponible" and v[("taux_acces", "2025")]["source_id"] == "monmaster_2025"
    assert "données ouvertes 2025" in v[("taux_acces", "2025")]["millesime"]


def test_m2_falsification():
    for t in (test_m2_page_non_relevee_reprend_l_open_data, test_m2_master_non_releve_reprend_l_open_data):
        with pytest.raises((AssertionError, KeyError)):
            t(sabotage="repli_open_data_ignore")


# ── M12a : un double diplôme n'est pas relié par sa filière au diplôme simple ─────────────────────────────────────────
def test_m12a_double_hors_correspondance():
    from src.collect.graphe_metiers import double_hors_correspondance as d
    assert d("Double diplôme Sciences Po - Hong Kong University")
    assert d("Sciences Po - Grade Licence - Double diplôme Sciences Po (Europe-Asia programme)")
    assert d("Double licence - Droit / Philosophie")
    assert not d("Sciences Po - Bachelor de Sciences Po") and not d(None)


def test_m12a_falsification(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_SOCLE", "metier_double_relie_au_simple")
    with pytest.raises(AssertionError):
        test_m12a_double_hors_correspondance()


# ── M19 base : aucun texte montré au modèle ne parle de notre collecte ───────────────────────────────────────────────
# Témoin positif du 18/11 : `jargon.controler` sur la base servie 0cf2d76283bc (train 1) rend 23 textes fautifs (9
# définitions de champ, 2 définitions santé « panel », 12 raisons), dont « page publique non relevée » sur 192 723 lignes.
def _base_textes(tmp_path, champ_def: str, raison: str):
    import sqlite3
    con = sqlite3.connect(tmp_path / "b.sqlite")
    con.execute("CREATE TABLE champ (champ TEXT, libelle TEXT, definition TEXT, ne_dit_pas TEXT)")
    con.execute("CREATE TABLE valeur (id TEXT, champ TEXT, raison TEXT)")
    con.execute("INSERT INTO champ VALUES ('x', 'Coût', ?, 'Le tableau comptable.')", (champ_def,))
    con.executemany("INSERT INTO valeur VALUES (?, 'x', ?)", [("psup:1", raison), ("psup:2", None)])
    return con


def test_m19_textes_du_constructeur_sans_jargon():
    from src.collect import base_etape_c as bc, graphe_fil_maths, sante
    from src.collect.jargon import mots_internes
    c = _constructeur_nu()
    c.manifeste_pages = {"psup_2.html": {"statut": 404}}
    textes = [bc.RAISON_PAGE_NON_LUE, bc.RAISON_PAGE_NEUVE, bc.RAISON_ALTERNANCE_NEUVE, graphe_fil_maths.RAISON_MASTER_B1,
              sante.RAISON_HORS_PANEL, bc.raison_absente_presente_avant("2025", ["2023", "2024"]),
              c._raison_page_absente("psup_1.html"), c._raison_page_absente("psup_2.html")]
    textes += [r[k] or "" for r in csv.DictReader((Path(__file__).parents[1] / "data/reference/champs_etape_c.csv")
                                                  .open(encoding="utf-8"), delimiter=";")
               for k in ("libelle", "definition", "ne_dit_pas")]
    assert [(t, mots_internes(t)) for t in textes if mots_internes(t)] == []
    assert c._raison_page_absente("psup_2.html").startswith(bc.RAISON_PAGE_NON_LUE)


def test_m19_controle_sur_une_base(tmp_path):
    from src.collect.jargon import controler, mots_internes
    assert controler(_base_textes(tmp_path, "Frais par an.", "coût des masters non renseigné")) == {}
    assert mots_internes("formation absente du jeu Parcoursup 2023") == ["jeu"]
    assert mots_internes("le tableau, un enjeu comptable, relevé le 2026-09-25") == []


def test_m19_controle_vide_rougit(tmp_path):
    import sqlite3
    from src.collect.jargon import controler
    con = sqlite3.connect(tmp_path / "v.sqlite")
    con.execute("CREATE TABLE valeur (id TEXT, raison TEXT)")
    assert controler(con)["T-JARGON"][0][0] == "*"


def test_m19_falsification(tmp_path):
    from src.collect.base_etape_c import SABOTAGES
    from src.collect.jargon import controler, saboter
    assert "jargon_affiche" in SABOTAGES
    con = _base_textes(tmp_path, "Frais par an.", "coût des masters non renseigné")
    saboter(con)
    assert [f[1] for f in controler(con)["T-JARGON"]] == ["non relevé"]


# ── M17a : la ligne LAS est une somme de LAS 1 et LAS 2 ou 3, désormais dite ──────────────────────────────────────────
def test_m17a_ventilation_des_39_filieres(sabotage=None):
    from src.collect.sante_universites import RECHERCHES, ventiler_las
    lille = ventiler_las(RECHERCHES["Université de Lille"].capacites.par_filiere["medecine"], sabotage)
    assert (lille["LAS"], lille["LAS1"], lille["LAS23"]) == (244, 69, 175)
    lyon = ventiler_las(RECHERCHES["Université Claude Bernard Lyon 1"].capacites.par_filiere["medecine"], sabotage)
    assert (lyon["LAS1"], lyon["LAS23"]) == (82 + 60, 165 + 120)        # deux facultés, chemins « A > B »
    ventilees = [f for r in RECHERCHES.values() if r.capacites for f in r.capacites.par_filiere.values()
                 if "LAS1" in ventiler_las(f, sabotage)]
    assert len(ventilees) == 39                                         # M17.md : 39 filières sommées


def test_m17a_libelle_inconnu_ou_somme_fausse_echoue():
    from src.collect.sante_universites import ventiler_las
    with pytest.raises(ValueError, match="non rangé"):
        ventiler_las({"LAS": 3, "detail": {"LAS X": 1, "LAS 1": 2}, "somme_de": {"LAS": ["LAS X", "LAS 1"]}})
    with pytest.raises(ValueError, match="!= LAS publié"):
        ventiler_las({"LAS": 4, "detail": {"LAS 2-3": 1, "LAS 1": 2}, "somme_de": {"LAS": ["LAS 2-3", "LAS 1"]}})
    assert ventiler_las({"LAS": 5, "detail": {}}) == {"LAS": 5, "detail": {}}     # pas de somme : rien d'inventé


def test_m17a_falsification():
    with pytest.raises(AssertionError):
        test_m17a_ventilation_des_39_filieres(sabotage="las_parts_inversees")


def _base_places(tmp_path, avec_parts=True):
    import sqlite3
    con = sqlite3.connect(tmp_path / "p.sqlite")
    con.execute("CREATE TABLE source (source_id TEXT, libelle TEXT, url TEXT, licence TEXT, collecte TEXT)")
    con.execute("INSERT INTO source VALUES ('u', 'Université de Lille, UFR3S', 'https://x', 'publique', '2026-11-18')")
    con.execute("CREATE TABLE fait_expose (id TEXT, indicateur TEXT, valeur_num REAL, millesime TEXT, source_id TEXT)")
    faits = {"pass": 276, "las": 244, "passerelles": 34, "total": 560} | ({"las1": 69, "las23": 175} if avec_parts else {})
    con.executemany("INSERT INTO fait_expose VALUES ('psup:1', ?, ?, 'numerus apertus 2027-2028', 'u')",
                    [(f"capacites_mmopk_medecine_{k}", v) for k, v in faits.items()])
    return con


def test_m17a_places_dites_avec_leurs_parts(tmp_path):
    from src.v2.sante import _places
    valeurs = []
    (ligne,) = _places(_base_places(tmp_path), "psup:1", "LAS", {}, valeurs)
    assert "244 pour les LAS (dont 69 en LAS 1 et 175 en LAS 2 ou 3)" in ligne
    assert {v["valeur"] for v in valeurs} >= {69.0, 175.0}             # les deux parts sont citables (vérificateur)
    (avant,) = _places(_base_places_sans(tmp_path), "psup:1", "LAS", {}, [])
    assert "244 pour les LAS," in avant and "LAS 1" not in avant        # base d'avant : la somme seule, comme avant


def _base_places_sans(tmp_path):
    d = tmp_path / "sans"
    d.mkdir()
    return _base_places(d, avec_parts=False)


def test_m17a_falsification_moteur(tmp_path, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "sante_las_somme_seule")
    with pytest.raises(AssertionError):
        test_m17a_places_dites_avec_leurs_parts(tmp_path)


# ── M17c : Lille sur le document le plus récent publié (numerus apertus 2027-2028) ───────────────────────────────────
def test_m17c_lille_document_2027_2028():
    from src.collect.sante_universites import ENTREES_2E_ANNEE, LECTURE_VISUELLE, RECHERCHES
    from src.collect.sources_officielles import chemin_verifie
    c = RECHERCHES["Université de Lille"].capacites
    assert c.source_id == "univ_lille_mmopk_2027_2028" and c.source_id in LECTURE_VISUELLE
    assert ENTREES_2E_ANNEE[c.source_id][0] is None                    # l'année seule ne dit pas l'entrée visée
    for f, v in c.par_filiere.items():                                  # chaque colonne refait son total publié
        assert v["PASS"] + v["LAS"] + (v.get("passerelles") or 0) + (v.get("autres") or 0) == v["total"], f
    assert [c.par_filiere[f]["total"] for f in ("medecine", "maieutique", "odontologie", "pharmacie", "kinesitherapie")] \
        == [560, 50, 80, 235, 245]
    from src.collect.sources_officielles import RACINE, SOURCES, charger_verrou
    assert charger_verrou()[c.source_id]["sha256"].startswith("1f758f3ea9a1")   # téléchargé le 18/11 (verrou)
    if (RACINE / SOURCES[c.source_id].chemin).exists():                         # brut hors git : contrôlé s'il est là
        assert chemin_verifie(c.source_id).name == "lille_mmopk_2027_2028.pdf"


# ── M15 : insertion (lignes jumelles, raisons) ───────────────────────────────────────────────────────────────────────
def _lg(etab, sortants=None, taux=None):
    return {"perimetre": {"etablissement": etab, "diplome": "BTS X", "granularite": "diplome_etablissement"},
            "effectif_sortants": sortants, "indicateurs": {"taux_poursuite_etudes": taux}}


def test_m15b_lignes_jumelles():
    from src.collect.base_etape_c import lignes_jumelles_retirees as r
    pleine, vide = _lg("L", 44, 30.0), _lg("L")
    assert r([vide, pleine]) == [pleine]                                  # 79 groupes du 18/11
    assert r([pleine, dict(pleine)]) == [pleine]                          # doublon exact (2 groupes)
    assert len(r([vide, _lg("L")])) == 1                                  # tous vides : une seule reste (6 groupes)
    autre = _lg("L", 12, 50.0)
    assert r([pleine, autre]) == [pleine, autre]                          # chiffres différents : intouchés (67, B543)
    assert r([vide, _lg("M", 5, 1.0)]) == [vide, _lg("M", 5, 1.0)]        # établissements différents : pas jumelles


def test_m15b_construction(sabotage=None):
    c = _constructeur_nu(sabotage)
    f = {"insertion": {"statut": "disponible", "source": {"id": "inserjeunes_bts"},
                       "valeur": {"dispositif": "InserJeunes", "promotion": "cumul 2023-2024", "regime": "voie scolaire",
                                  "lignes": [_lg("L"), _lg("L", 44, 30.0)]}}}
    c.insertion(f, "psup:10131")
    assert len(c.l.insertion_ligne) == 1 and c.l.insertion_ligne[0]["taux_poursuite_etudes"] == 30.0
    assert c.l.comptes["insertion_lignes_jumelles_retirees"] == 1


def test_m15b_falsification():
    from src.collect.base_etape_c import SABOTAGES
    assert "jumelles_gardees" in SABOTAGES
    with pytest.raises((AssertionError, KeyError)):
        test_m15b_construction(sabotage="jumelles_gardees")


def test_m15ac_raisons_sans_cause_inventee():
    from src.collect.insertion import RAISON_INSERSUP_SANS_LIGNE, RAISON_SANTE_HORS_PARAMEDICAL, SANS_SOURCE
    from src.collect.jargon import mots_internes
    assert "effectif trop faible" not in RAISON_INSERSUP_SANS_LIGNE and "paramédic" not in RAISON_SANTE_HORS_PARAMEDICAL
    assert RAISON_SANTE_HORS_PARAMEDICAL != SANS_SOURCE["IFSI"]
    assert mots_internes(RAISON_INSERSUP_SANS_LIGNE) == mots_internes(RAISON_SANTE_HORS_PARAMEDICAL) == []


# ── M16 : ville contredite par le point ──────────────────────────────────────────────────────────────────────────────
PARIS = {"centre": {"coordinates": [2.3488, 48.8534]}}


def test_m16_lieu_loin_de_sa_commune():
    from src.collect.base_etape_c import SEUIL_LIEU_KM, lieu_a_verifier
    assert SEUIL_LIEU_KM == 30
    assert lieu_a_verifier(44.919, 4.917, PARIS, "75")                  # psup:53120 : Paris affiché, point à Valence
    assert not lieu_a_verifier(48.86, 2.35, PARIS, "75")
    assert not lieu_a_verifier(44.919, 4.917, PARIS, "974") and not lieu_a_verifier(44.919, 4.917, PARIS, "987")
    assert not lieu_a_verifier(44.919, 4.917, PARIS, "99") and not lieu_a_verifier(None, None, PARIS, "75")


def test_m16_affichage_neutre(monkeypatch=None):
    from src.eval.format_d import Formats
    from src.v2.outils import LIEU_A_VERIFIER, lieu_a_verifier
    lieux = [{"commune": "Paris", "departement": "Paris", "precision_geo": "a_verifier"}]
    assert lieu_a_verifier(lieux) and not lieu_a_verifier([{"precision_geo": "formation"}])
    entete = Formats._entete(None, {"formation": {"id": "psup:53120", "intitule": "Licence X", "statut": "public"},
                                    "lieux": lieux})
    assert LIEU_A_VERIFIER in entete


def test_m16_falsification(monkeypatch):
    from src.collect.base_etape_c import SABOTAGES
    assert "lieu_incoherent_ignore" in SABOTAGES
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "lieu_compose")
    with pytest.raises(AssertionError):
        test_m16_affichage_neutre()


def test_m13_source_du_catalogue_a_un_statut():
    """Base de contrôle du 18/11 : la construction C refusait (« sources sans niveau ni statut de licence :
    cartographie_parcoursup_2026 »), la source que M13 cite n'avait pas de ligne dans sources_statut.csv ; les tests du
    constructeur réduit ne passent pas par `colonnes_source`."""
    from src.collect import graphe_debouches
    from src.collect.base_etape_c import source_alternance_du_catalogue
    sid, _ = source_alternance_du_catalogue(["psup_app:1"], {"psup_app:1"}, "2026")
    refs = graphe_debouches.References.charger()
    assert graphe_debouches.colonnes_source([{"source_id": sid}], refs)[0]["licence_statut"] == "ouverte"


def test_m15c_paramedical_garde_sa_raison(monkeypatch=None):
    """Base de contrôle du 18/11 : la première version de M15c donnait la raison « hors paramédical » à 200 fiches au lieu
    de 15 (les D.E, certificats de capacité et DTS sont aussi des « Autre formation » de santé)."""
    from src.collect.insertion import est_paramedical
    for lib in ("D.E Ergothérapeute", "Certificat de capacité d'Orthophoniste", "DTS Imagerie médicale et radiologie thérapeutique"):
        assert est_paramedical(lib), lib
    for lib in ("Formation Bac+6", "FCIL", None):
        assert not est_paramedical(lib), lib


def test_m15c_construction_insertion(sabotage=None, monkeypatch=None):
    from src.collect import insertion as ins
    calc = ins.CalculInsertion.__new__(ins.CalculInsertion)
    calc.ref = Referentiel()
    raison = lambda tf: calc.calculer({"fili_code": "Autre formation", "domaine": "sante", "type_formation": tf})["raison"]
    assert raison("D.E Ergothérapeute") == ins.SANS_SOURCE["IFSI"]
    assert raison("Formation Bac+6") == ins.RAISON_SANTE_HORS_PARAMEDICAL


def test_m15c_falsification(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_INSERTION", "paramedical_ignore")
    with pytest.raises(AssertionError):
        test_m15c_construction_insertion()


# ── M17b (G3-13) : des parts qui ne font pas le total sont dites comme telles ─────────────────────────────────────────
def test_m17b_parts_qui_ne_font_pas_le_total(tmp_path):
    from src.v2.sante import _places
    (ligne,) = _places(_base_places(tmp_path), "psup:1", "LAS", {}, [])      # 276 + 244 + 34 = 554 pour 560
    assert "(sur 560 en tout ; ces parts ne font pas le total" in ligne


def test_m17b_parts_qui_font_le_total_rien_de_plus(tmp_path):
    import sqlite3
    from src.v2.sante import _places
    con = _base_places(tmp_path)
    con.execute("UPDATE fait_expose SET valeur_num = 554 WHERE indicateur = 'capacites_mmopk_medecine_total'")
    (ligne,) = _places(con, "psup:1", "LAS", {}, [])
    assert "(sur 554 en tout)" in ligne and "ne font pas le total" not in ligne


def test_m17b_falsification(tmp_path, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "sante_parts_sans_ecart")
    with pytest.raises(AssertionError):
        test_m17b_parts_qui_ne_font_pas_le_total(tmp_path)


# ── M19, retouche (relecture de Jarvis du 18/11) : la raison de page non lue ne parle d'un chiffre que sur un nombre ──
def test_m19_raison_de_page_selon_le_type_du_champ(sabotage=None):
    from src.collect import base_etape_c as bc
    c = _constructeur_nu(sabotage)
    c.page_postbac("psup:7", "psup", "7", None)                          # page psup/7.html jamais lue
    v = {li["champ"]: li for li in c.l.valeur}
    assert v["fiche_publique_annee_en_cours"]["raison"] == bc.RAISON_PAGE_NON_LUE_TEXTE          # texte
    assert v["places_annee_en_cours"]["raison"] == bc.RAISON_PAGE_NON_LUE                       # nombre
    assert "pas encore repris" in bc.RAISON_PAGE_NON_LUE_TEXTE      # le moteur (sante.filieres_absentes) la reconnaît
    assert bc.raison_page_pour_champ(f"{bc.RAISON_PAGE_NON_LUE} (page indisponible lors de sa lecture)", "texte") == \
        f"{bc.RAISON_PAGE_NON_LUE_TEXTE} (page indisponible lors de sa lecture)"


def test_m19_raison_de_page_falsification():
    from src.collect.base_etape_c import SABOTAGES
    assert "raison_page_chiffre_partout" in SABOTAGES
    with pytest.raises(AssertionError):
        test_m19_raison_de_page_selon_le_type_du_champ(sabotage="raison_page_chiffre_partout")
