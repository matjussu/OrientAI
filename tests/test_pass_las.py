"""Lot PASS/LAS (ordre 2026-10-10-0815 ; go de Matteo 12041 ; D5 précisé par Jarvis), critères sur les sorties d'outils
de `docs/couverture/pass_las/CRITERE-pass-las.md`, sections 2 et 3 (N-1, N-2, K-outil-1 à 8, accès A1 à A6, C1).

Chaque garantie a son levier (ORIENTIA_SABOTAGE_V2) et le test qui doit rougir sous lui. Comptes relevés le 10/10 sur la
base du lot (canonique 38c6f29d2d17) et par `docs/couverture/pass_las/mesures/bloc_acces_sante.py` (compte indépendant
des pages Parcoursup).
"""
from __future__ import annotations

import copy
import json
import os
import re
import sqlite3
from pathlib import Path

import pytest

from src.v2 import outils as o
from src.v2 import sante

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
TABLEUR = RACINE / "data/raw/pass_las/donnees/nf-sies-2025-31-tableaux-et-graphiques.xlsx"
MESURE_BLOC = RACINE / "docs/couverture/pass_las/mesures/bloc_acces_sante.json"
PASS_LILLE_MATHS, PASS_CLERMONT, LAS_POITIERS_MATHS, LAS_INALCO, LAS_STRASBOURG = (
    "psup:29183", "psup:26626", "psup:28736", "psup:29588", "psup:29215")
# Professions MMOPK (code de la santé publique) ; « Etat de masseur-kinésithérapeute » est le nom du diplôme (« État »
# dans le titre de l'arrêté kiné, cité depuis D-2).
PROFESSIONS = re.compile(r"(?<!Etat de )(?<!État de )\b(médecins?|pharmaciens?|chirurgiens?-dentistes?|sages?-femmes?|"
                         r"masseurs?-kinésithérapeutes?)\b")
MENE_A = re.compile(r"\b(mène à|débouche sur|permet d'intégrer)\b", re.I)


def _base_du_lot() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return bool(con.execute("SELECT 1 FROM champ WHERE champ = 'sante.filieres_candidatables'").fetchone())


base_du_lot = pytest.mark.skipif(not _base_du_lot(), reason="base du lot PASS/LAS absente (METIERS_BASE)")


@pytest.fixture(scope="module")
def v2i():
    x = o.Outils(chemin_base=BASE, conversation=True, fil=True)
    x.activer_metiers(v06=True)
    return x


@pytest.fixture
def levier(monkeypatch):
    return lambda nom: monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", nom)


def _t(x, outil, **a) -> str:
    return x.executer(outil, a).texte


def _hors_libelle(t: str) -> str:
    return "\n".join(l for l in t.split("\n") if not l.startswith("Libellé à reprendre"))


# ── N-1 : chaque nombre national relu cellule par cellule dans le tableur brut ───────────────
def _ecarts_tableur(donnees: dict) -> list[str]:
    import openpyxl
    wb = openpyxl.load_workbook(TABLEUR, data_only=True)
    ecarts = []

    def voir(c: dict) -> None:
        feuille, cell = c["cellule"].rsplit("!", 1)
        if wb[feuille][cell].value != c["valeur"]:
            ecarts.append(f"{c['cellule']} : {c['valeur']} contre {wb[feuille][cell].value}")

    n = donnees["national"]
    for voie in n["par_voie"].values():
        for c in voie.values():
            voir(c)
    for x in n["par_majeure_las"]["lignes"]:
        voir(x["admis_1_ou_2_ans"])
    for x in n["profil"]["lignes"]:
        voir(x["PASS_1_ou_2_ans"])
        voir(x["LAS_1_ou_2_ans"])
    return ecarts


def _nb_cellules(donnees: dict) -> int:
    n = donnees["national"]
    return (sum(len(v) for v in n["par_voie"].values()) + len(n["par_majeure_las"]["lignes"])
            + 2 * len(n["profil"]["lignes"]))


@pytest.mark.skipif(not TABLEUR.exists(), reason="tableur SIES brut absent (data/raw/pass_las)")
def test_n1_chaque_chiffre_national_egale_sa_cellule():
    assert _nb_cellules(sante.DONNEES) == 52          # 16 (tableau 1) + 12 (annexe 2) + 24 (annexe 6) : pas zéro
    assert _ecarts_tableur(sante.DONNEES) == []


@pytest.mark.skipif(not TABLEUR.exists(), reason="tableur SIES brut absent (data/raw/pass_las)")
def test_n1_un_chiffre_change_dans_la_donnee_rougit():
    d = copy.deepcopy(sante.DONNEES)
    d["national"]["par_majeure_las"]["lignes"][5]["admis_1_ou_2_ans"]["valeur"] += 0.1
    assert len(_ecarts_tableur(d)) == 1


def test_n1_portee_portee_par_la_donnee():
    n = sante.DONNEES["national"]
    for bloc in (n, n["par_majeure_las"], n["devenir"], n["profil"]):
        assert "national" in bloc["portee"] and "2022" in bloc["portee"] and "session 2024" in bloc["portee"]


def test_n2_regles_recopiees_avec_le_sha_de_leur_copie():
    s = sante.DONNEES["sources"]
    assert {r["cle"] for r in sante.DONNEES["regles"]} >= {"deux_candidatures", "pass_epuise", "credits",
                                                            "poursuite_apres_pass", "pas_de_redoublement_pass"}
    for cle in ("code_education", "code_sante", "arrete_2019", "arrete_ifmk"):
        assert all(len(v) == 64 for v in s[cle]["bruts"].values()), cle
    import hashlib
    for cle, (chemin, debut) in __import__("src.collect.sante_chaine", fromlist=["BRUTS"]).BRUTS.items():
        if chemin.exists():
            assert hashlib.sha256(chemin.read_bytes()).hexdigest().startswith(debut), cle


# ── K-outil-1 : metiers sur un PASS ou une LAS rend la chaîne, la même que suites, sans métier ─
SANTE = [{"id": PASS_LILLE_MATHS}, {"id": LAS_POITIERS_MATHS}, {"mention": "PASS"}, {"mention": "LAS"},
         {"mention": "parcours d'accès spécifique santé"}, {"mention": "licence accès santé"}, {"mention": "PACES"}]


@base_du_lot
@pytest.mark.parametrize("a", SANTE)
def test_k_outil_1_metiers_rend_la_chaine_de_suites_sans_profession(v2i, a):
    t = _t(v2i, "metiers", **a)
    assert sante.PHRASE_VOIE in t and t == _t(v2i, "suites", **a)
    assert PROFESSIONS.findall(t) == []


@base_du_lot
def test_k_outil_1_levier_sante_metiers_rougit(v2i, levier):
    levier("sante_metiers")
    assert PROFESSIONS.findall(_t(v2i, "metiers", id=PASS_LILLE_MATHS))


# ── K-outil-2 : filières candidatables de la fiche = bloc Parcoursup, sur les 800 fiches ────
@base_du_lot
def test_k_outil_2_filieres_egales_au_compte_independant(v2i):
    mesure = json.loads(MESURE_BLOC.read_text(encoding="utf-8"))["fiches"]
    assert len(mesure) == 800
    con = v2i.base.con
    for f in mesure:
        filieres, _, _ = sante._filieres_fiche(con, f["id"])
        assert (filieres or []) == (f["filieres_candidatables"] if f["bloc_acces_sante"] else []), f["id"]


@base_du_lot
def test_k_outil_2_sans_bloc_dit_non_indique(v2i):
    sans = [f["id"] for f in json.loads(MESURE_BLOC.read_text(encoding="utf-8"))["fiches"] if not f["bloc_acces_sante"]]
    assert len(sans) == 80
    # Train 1 (catalogue 2026, mesuré le 17/11) : les 80 fiches de la mesure sont toutes sorties du catalogue 2026, et
    # toute PASS ou LAS dont la page est relevée porte le bloc (720). Le témoin prend une PASS ou LAS dont la page n'est
    # pas relevée (25 neuves), lue dans la base : l'outil dit de même « non indiqué sur la fiche Parcoursup ».
    import sqlite3
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        temoin = con.execute("SELECT v.id FROM valeur v JOIN formation f ON f.id = v.id WHERE f.type IN ('pass', 'las') "
                             "AND v.champ = 'sante.filieres_candidatables' AND v.statut = 'non_disponible' "
                             "ORDER BY v.id").fetchone()
    sources = [i for i in sans if i in v2i.par_id] or ([temoin[0]] if temoin else [])
    # M17f (relecture de la prod) : la page n'a pas été lue, la sortie le dit au lieu de « non indiqué ».
    assert sources and "page Parcoursup de cette formation pas encore reprise ici" in _t(v2i, "suites", id=sources[0])


@base_du_lot
def test_k_outil_2_levier_filiere_en_trop_rougit(v2i, levier):
    levier("sante_filiere_en_trop")
    assert "Orthophonie" in _t(v2i, "suites", id=PASS_LILLE_MATHS)


# ── K-outil-3 : maillon « pour qui » dans toute sortie PASS/LAS ─────────────────────────────
@base_du_lot
@pytest.mark.parametrize("outil,a", [("suites", {"id": PASS_CLERMONT}), ("suites", {"mention": "LAS"}),
                                     ("metiers", {"mention": "PASS"}), ("lire_fiche", {"id": LAS_INALCO}),
                                     ("metiers", {"metier": "médecin"})])
def test_k_outil_3_pour_qui_present(v2i, outil, a):
    t = _t(v2i, outil, **a)
    assert "rentrée 2027" in t and "aucun texte publié au Journal officiel au 10/10/2026" in t


@base_du_lot
def test_k_outil_3_levier_sans_pour_qui_rougit(v2i, levier):
    levier("sante_sans_pour_qui")
    assert "rentrée 2027" not in _t(v2i, "suites", id=PASS_CLERMONT)


def test_k_outil_3_lyceen_entend_que_le_systeme_annonce_le_concerne():
    t, _, _ = sante.chaine(voie="PASS", niveau="terminale")
    assert ("il entrera au plus tôt à la rentrée 2027 ; si la réforme annoncée s'applique comme prévu, il entrera "
            "dans ce nouveau système et non en PASS ou en LAS" in t)
    assert "donc dans le système annoncé" not in t       # jamais énoncé comme certain : la réforme est sans texte
    t, _, _ = sante.chaine(voie="PASS", niveau="bac+1")
    assert "il entrera au plus tôt" not in t


# ── K-outil-4 : règles ───────────────────────────────────────────────────────────────────
REGLES = ("deux candidatures en tout", "l'inscription en PASS compte comme une des deux", "ne se redouble pas",
          "propose une poursuite en LAS dans la mention suivie", "exclut la kinésithérapie")   # M17d


@base_du_lot
def test_k_outil_4_regles_presentes(v2i):
    t = _t(v2i, "suites", id=PASS_LILLE_MATHS)
    assert all(r in t for r in REGLES), [r for r in REGLES if r not in t]


@base_du_lot
def test_k_outil_4_levier_sans_regles_rougit(v2i, levier):
    levier("sante_sans_regles")
    assert "deux candidatures en tout" not in _t(v2i, "suites", id=PASS_LILLE_MATHS)


# ── K-outil-5 : taux nationaux, « deux ans », pas de « mène à », annexe 6 sur demande ───────
@base_du_lot
def test_k_outil_5_taux_nationaux_portee_et_deux_ans(v2i):
    r = v2i.executer("suites", {"id": PASS_LILLE_MATHS})
    assert "47,5 %" in r.texte and "session 2024" in r.texte and "ne veut pas dire après un redoublement" in r.texte
    assert {v["valeur"] for v in r.valeurs} >= {47.5, 33.8, 13.8}
    # Les taux sont nationaux ; depuis D-1, les places de l'université (Lille, D4 a) sont déclarées aussi, sans portée.
    # Le seul effectif des citations SIES était l'année « 2022 » (B47), écartée de la déclaration.
    assert all(v["portee"] == "national" for v in r.valeurs if v["unite"] == "pct")
    assert {v["unite"] for v in r.valeurs} == {"pct", "places"}
    assert all(v["portee"] is None for v in r.valeurs if v["unite"] == "places")
    assert MENE_A.search(_hors_libelle(r.texte)) is None


@base_du_lot
def test_k_outil_5_levier_deux_ans_redoublement_rougit(v2i, levier):
    levier("sante_deux_ans_redoublement")
    assert "après un redoublement." in _t(v2i, "suites", id=PASS_LILLE_MATHS)


@base_du_lot
def test_k_outil_5_levier_national_altere_rougit(v2i, levier):
    levier("sante_national_altere")
    assert "47,5 %" not in _t(v2i, "suites", id=PASS_LILLE_MATHS)


@base_du_lot
def test_k_outil_5_annexe_6_seulement_sur_demande(v2i):
    assert "Selon le profil" not in _t(v2i, "suites", mention="PASS")
    t = _t(v2i, "suites", mention="PASS", profil_sante=True)
    assert "Selon le profil" in t and "mention TB : PASS 79,3 %" in t


@base_du_lot
def test_k_outil_5_las_par_majeure_avec_ne_dit_pas(v2i):
    t = _t(v2i, "suites", id=LAS_POITIERS_MATHS)
    assert "S.t.a.p.s. 22,1 %" in t and "Ne dit pas : que choisir cette discipline augmente les chances" in t


# ── K-outil-7 : Strasbourg ; K-outil-8 : métier vers voie ; C1 ; places ─────────────────────
@base_du_lot
def test_k_outil_7_note_strasbourg_sur_ses_fiches_seulement(v2i):
    assert "Licence Sciences pour la santé" in _t(v2i, "suites", id=LAS_STRASBOURG)
    assert "Licence Sciences pour la santé" not in _t(v2i, "suites", id=LAS_POITIERS_MATHS)
    con = v2i.base.con
    ids = [r[0] for r in con.execute("SELECT id FROM formation WHERE etablissement LIKE 'Université de Strasbourg%' "
                                     "AND type IN ('pass', 'las')")]
    assert len(ids) == 11


@base_du_lot
@pytest.mark.parametrize("metier,diplome", [("médecin", "docteur en médecine"), ("sage-femme", "docteur en maïeutique"),
                                            ("kiné", "masseur-kinésithérapeute"), ("dentiste", "chirurgie dentaire"),
                                            ("pharmacien", "docteur en pharmacie")])
def test_k_outil_8_metier_vers_voie(v2i, metier, diplome):
    t = _t(v2i, "metiers", metier=metier)
    assert diplome in t and "par un PASS, par une LAS" in t


@base_du_lot
def test_places_de_la_fiche_avec_l_entree_en_2e_annee(v2i):
    t = _t(v2i, "suites", id=PASS_LILLE_MATHS)
    # Lille sur le numerus apertus 2027-2028, dont le texte ne dit pas en toutes lettres l'entrée visée (M17c, règle D4) ;
    # phrase retouchée par le point 4 de la relecture d'affichage V3b (18/11) : elle est dans la base, donc verte à partir
    # de la base reconstruite avec ce commit (rouge sur la base de contrôle 614aab176ff7, qui porte la phrase d'avant).
    assert PLACES_LILLE_MEDECINE in t and "« numerus apertus MMOPK 2027-2028" in t and \
        "sans dire en toutes lettres quelle entrée en 2e année elle désigne" in t


# ── Accès A1 à A6 (test d'accès, mesures/acces_pass_las.py) ─────────────────────────────────
@base_du_lot
def test_a3_las_par_intitule_trouve_les_las(v2i):
    r = v2i.executer("chercher_formations", {"intitule_contient": "LAS"})
    # 513 sur la v2t ; train 1 (catalogue 2026, mesuré le 17/11 contre la base v2t) : 463 = 513 - 64 sorties + 14 neuves.
    assert r.meta["nb_resultats"] == 463


@base_du_lot
def test_a3_pass_option_dans_la_specialite(v2i):
    r = v2i.executer("chercher_formations", {"types": ["pass"], "intitule_contient": "mathématiques"})
    assert r.meta["nb_resultats"] > 0 and all(i in v2i.par_id and v2i.par_id[i]["type"] == "pass" for i in r.ids)


@base_du_lot
def test_a4_las_maths_par_domaine(v2i):
    t = _t(v2i, "chercher_formations", types=["las"], communes=["Poitiers"], domaines=["maths"])
    assert LAS_POITIERS_MATHS in t


@base_du_lot
@pytest.mark.parametrize("texte,commune", [("PACES", "Grenoble"), ("médecine", "Grenoble"),
                                           ("première année de médecine", None)])
def test_a5_trouver_formation_noms_d_avant_et_medecine(v2i, texte, commune):
    a = {"texte": texte} | ({"commune": commune} if commune else {})
    r = v2i.executer("trouver_formation", a)
    assert r.ids and all(v2i.par_id[i]["type"] in ("pass", "las") for i in r.ids)
    assert "on n'entre pas directement en médecine" in r.texte


@base_du_lot
def test_a5_las_droit_ne_rend_que_des_las(v2i):
    r = v2i.executer("trouver_formation", {"texte": "licence accès santé droit", "commune": "Bordeaux"})
    assert r.ids and all(v2i.par_id[i]["type"] == "las" for i in r.ids)


@base_du_lot
def test_a5_levier_acces_ignore_rougit(v2i, levier):
    levier("sante_acces_ignore")
    r = v2i.executer("trouver_formation", {"texte": "licence accès santé droit", "commune": "Bordeaux"})
    assert any(v2i.par_id[i]["type"] == "pass" for i in r.ids)


def test_voie_demandee():
    assert sante.voie_demandee("PASS") == "PASS" and sante.voie_demandee("L.AS psycho") == "LAS"
    assert sante.voie_demandee("PACES") == "PASS ou LAS" and sante.voie_demandee("licence mathématiques") is None
    assert sante.voie_demandee("pass culture") is None and sante.voie_demandee("master santé") is None


@base_du_lot
def test_pass_absent_mais_las_sur_place(v2i):
    t = _t(v2i, "trouver_formation", texte="PASS", commune="Poitiers")
    assert "Aucun PASS à cet endroit, mais 13 LAS" in t


@base_du_lot
def test_lire_fiche_sans_marqueur_orphelin(v2i):
    """Un marqueur [[id]] dans lire_fiche n'aurait pas d'enregistrement transmis au pipeline (relu le 10/10)."""
    r = v2i.executer("lire_fiche", {"id": LAS_INALCO})
    assert "[[s-" not in r.texte and "dossier de presse du 22/09/2026" in r.texte


@base_du_lot
def test_identifiants_sante_sans_collision(v2i):
    """Le contrôle de collision de metiers.cles_enregistrements ne couvre que la base : ici, les enregistrements de la
    chaîne santé, toutes portes confondues, ont un identifiant par contenu (même id = même texte)."""
    vus: dict[str, str] = {}
    sorties = [sante.chaine(voie="PASS ou LAS", profil=True), sante.chaine(PASS_LILLE_MATHS,
               v2i.par_id[PASS_LILLE_MATHS], con=v2i.base.con), sante.chaine(LAS_STRASBOURG, v2i.par_id[LAS_STRASBOURG],
               con=v2i.base.con)] + [sante.vers_voie(m, None) for m in sante.DONNEES["metiers"]]
    for _, meta, _ in sorties:
        for i, e in meta["enregistrements"].items():
            assert vus.setdefault(i, e["texte"]) == e["texte"], i
    assert len(vus) >= 20


# ── Correctifs de l'éclaireur du 10/10 (results/demo/2026-10-10-pass-las-eclaireur/RAPPORT.md, D-1 à D-3) ──────────
LAS_BORDEAUX_DROIT = "psup:26607"     # LAS avec places publiées (Bordeaux, D4 a)


def _sorties_chaine(v2i) -> dict[str, tuple[str, list]]:
    out = {}
    for nom, a in [("PASS", {"mention": "PASS"}), ("LAS", {"mention": "LAS"}),
                   ("PASS ou LAS, profil", {"mention": "PASS ou LAS", "profil_sante": True}),
                   ("PASS Lille", {"id": PASS_LILLE_MATHS}), ("LAS Bordeaux", {"id": LAS_BORDEAUX_DROIT}),
                   ("PASS Clermont", {"id": PASS_CLERMONT}), ("LAS Strasbourg", {"id": LAS_STRASBOURG})]:
        r = v2i.executer("suites", a)
        out[nom] = (r.texte, r.valeurs)
    return out


@base_du_lot
def test_d1_chaque_chiffre_affiche_par_la_chaine_est_declare(v2i):
    """D-1 : le vérificateur retirait 7 phrases justes (par filière, places, profil), faute de valeur déclarée. Chaque
    chiffre contrôlé de chaque sortie doit trouver sa valeur ; une sortie sans chiffre ne prouverait rien."""
    from src.v2 import verificateur as vf
    sorties = _sorties_chaine(v2i)
    total = 0
    for nom, (texte, valeurs) in sorties.items():
        # La ligne « Sources : » porte des URL encodées (« sant%C3%A9 ») que l'extracteur lit comme « 3 % » (mesuré le
        # 10/10) : elle est vérifiée à part, et ne doit plus rien contenir une fois l'encodage retiré.
        corps, _, sources = texte.partition("\nSources : ")
        assert vf.chiffres(re.sub(r"%[0-9A-F]{2}", "", sources)) == [], nom
        n = len(vf.chiffres(corps))
        assert n >= 8, (nom, n)
        total += n
        assert vf.verifier(corps, valeurs)["non_adosses"] == [], nom
    places = [v for _, vs in sorties.values() for v in vs if v["unite"] == "places"]
    assert {v["valeur"] for v in places} >= {276.0, 560.0}, "places de Lille (médecine, PASS) non déclarées"
    assert total >= 100


@base_du_lot
def test_d1_les_phrases_retirees_a_l_eclaireur_passent(v2i):
    """Les phrases retirées de S6, S11 et S12, telles que le modèle les avait écrites, contre les valeurs de `suites`."""
    from src.v2 import verificateur as vf
    lille = v2i.executer("suites", {"id": "psup:27163"})
    profil = v2i.executer("suites", {"mention": "PASS", "profil_sante": True})
    for phrase, valeurs in [
        ("l'université publie 276 places en 2e année de médecine pour les PASS, sur 560 en tout", lille.valeurs),
        ("au niveau national, 29,4 % ont été admis en 2e année de médecine en un ou deux ans", lille.valeurs),
        ("les « autres bacs » admis en un ou deux ans sont 6 % en PASS et 3,9 % en LAS, contre 48,4 % et 28 % pour les "
         "bacs scientifiques", profil.valeurs),
        ("par filière, 4,2 % ont été admis en 2e année de kinésithérapie en un ou deux ans", lille.valeurs)]:
        assert vf.chiffres(phrase), phrase
        assert vf.verifier(phrase, valeurs)["non_adosses"] == [], phrase


@base_du_lot
def test_d1_aucune_annee_declaree(v2i):
    """Une année n'est jamais déclarée comme valeur ; sinon un « 2022 inscrits » de la réponse serait adossé par la
    citation SIES. Tenu par l'extracteur depuis B47 (levier `effectif_cohorte_lu` du vérificateur : ce test rougit).
    Une sortie sans valeur déclarée ne prouverait rien."""
    from src.v2 import verificateur as vf
    valeurs = [v for _, vs in _sorties_chaine(v2i).values() for v in vs]
    assert len(valeurs) >= 100
    assert [v for v in valeurs if v["unite"] == "effectif" and 1900 <= v["valeur"] <= 2100] == []
    assert vf.verifier("Ils étaient 2022 inscrits.", valeurs)["non_adosses"]


@base_du_lot
def test_d1_levier_valeurs_partielles_rougit(v2i, levier):
    from src.v2 import verificateur as vf
    levier("sante_valeurs_partielles")
    texte, valeurs = _sorties_chaine(v2i)["PASS Lille"]
    assert vf.verifier(texte, valeurs)["non_adosses"]


PASS_LILLE_MEDICAMENT = "psup:27163"
# Base de contrôle de la PR B (18/11, 614aab176ff7) : parts LAS 1 / LAS 2 ou 3 (M17a) et écart des parts au total dit (M17b : 554 sur 560, 6 candidats hors UE).
PLACES_LILLE_MEDECINE = ("médecine 276 pour les PASS, 244 pour les LAS (dont 69 en LAS 1 et 175 en LAS 2 ou 3), 34 par "
                         "passerelles (sur 560 en tout ; ces parts ne font pas le total")


@base_du_lot
def test_s6_places_disent_l_autre_voie_et_les_passerelles(v2i):
    """Rebanc du 12/10, p3 S6 : avec « 276 pour les PASS (sur 560 en tout) » seul, la réponse a dit les 276 places
    partagées avec les LAS. La chaîne dit la part de chaque voie que le document de l'université donne, et chaque nombre
    est déclaré (D-1)."""
    from src.v2 import verificateur as vf
    r = v2i.executer("suites", {"id": PASS_LILLE_MEDICAMENT})
    assert PLACES_LILLE_MEDECINE in r.texte
    places = {v["valeur"] for v in r.valeurs if v["unite"] == "places"}
    assert {276.0, 244.0, 34.0, 560.0} <= places
    assert vf.verifier("À Lille, 244 places de médecine sont réservées aux LAS et 34 aux passerelles.",
                       r.valeurs)["non_adosses"] == []
    las = v2i.executer("suites", {"id": LAS_BORDEAUX_DROIT}).texte          # une LAS commence par sa voie
    assert ("médecine 195 pour les LAS (dont 15 en LAS 1 et 180 en LAS 2 ou 3), 195 pour les PASS, 30 par passerelles "
            "(sur 425 en tout ; ces parts ne font pas le total") in las                  # M17a, M17b (5 autres)


@base_du_lot
def test_s6_levier_voie_seule_rougit(v2i, levier):
    levier("sante_places_voie_seule")
    t = v2i.executer("suites", {"id": PASS_LILLE_MEDICAMENT}).texte
    assert PLACES_LILLE_MEDECINE not in t and "244 pour les LAS" not in t


KINE_EXCEPTION = "les 10 crédits santé ne sont pas exigés pour candidater en kinésithérapie"
KINE_CONDITION = "chaque université indique ces parcours sur Parcoursup et sur son site"


def _kine(v2i) -> list[str]:
    return [_t(v2i, "metiers", metier="kinésithérapeute"), _t(v2i, "suites", mention="LAS"),
            v2i.executer("chercher_connaissance", {"question": "Kiné : PASS, LAS ou STAPS ?", "theme": "T4"}).texte]


@base_du_lot
def test_d2_kine_les_deux_moities_ensemble(v2i):
    """D-2 (condition de Jarvis) : l'exception des 10 crédits (arrêté du 17/01/2020, art. 1, I-1°) n'est jamais servie
    sans la condition du parcours publié par l'université (art. 1, II), et aucune phrase ne dit qu'une STAPS permet la
    kiné tout court."""
    for t in _kine(v2i):
        assert KINE_EXCEPTION in t and "mention STAPS" in t and KINE_CONDITION in t
        assert not re.search(r"(une|la) (licence )?STAPS (permet|donne accès|ouvre)", t)
    assert KINE_EXCEPTION not in _t(v2i, "suites", mention="PASS")       # le I-1° vise une licence, pas le PASS


@base_du_lot
@pytest.mark.parametrize("nom,absent", [("sante_kine_sans_exception", KINE_EXCEPTION),
                                        ("sante_kine_sans_condition", KINE_CONDITION)])
def test_d2_levier_une_moitie_manque_rougit(v2i, levier, nom, absent):
    levier(nom)
    assert all(absent not in t for t in _kine(v2i))


S2 = "Combien de fois peut-on tenter l'accès aux études de santé en PASS ou en LAS ?"


@base_du_lot
def test_d3_chercher_connaissance_sert_les_regles_citables(v2i):
    """D-3 : S2 n'appelait que chercher_connaissance, dont la page ne dit ni « deux candidatures en tout » ni la
    dérogation. Les règles de la chaîne y sont jointes, et chaque marqueur a son enregistrement (sinon il serait
    orphelin dans le pipeline)."""
    r = v2i.executer("chercher_connaissance", {"question": S2, "theme": "T4"})
    assert "deux candidatures en tout" in r.texte and "dérogation exceptionnelle" in r.texte
    marqueurs = set(re.findall(r"\[\[(s-[0-9a-f]+)\]\]", r.texte))
    assert marqueurs and marqueurs <= set(r.meta["enregistrements"])
    assert "sections" in r.meta                                           # la recherche du corpus est toujours là


@base_du_lot
def test_d3_ligne_kine_seulement_si_la_question_nomme_la_kine(v2i):
    """Arbitrage de Jarvis du 12/10 (a) : les règles sont jointes à toute question PASS/LAS, la ligne kiné seulement si
    la question nomme la kiné."""
    r = v2i.executer("chercher_connaissance", {"question": S2, "theme": "T4"}).texte
    assert "deux candidatures en tout" in r and "Kinésithérapie, cas particulier" not in r
    for q in ("Kiné : PASS, LAS ou STAPS ?", "Devenir masseur-kinésithérapeute après une LAS ?",
              "La kinésithérapie : PASS ou LAS ?"):
        r = v2i.executer("chercher_connaissance", {"question": q, "theme": "T4"}).texte
        assert "deux candidatures en tout" in r and KINE_EXCEPTION in r and KINE_CONDITION in r, q


@base_du_lot
def test_d3_levier_kine_jointe_partout_rougit(v2i, levier):
    levier("sante_kine_jointe_partout")
    assert "Kinésithérapie, cas particulier" in v2i.executer("chercher_connaissance", {"question": S2, "theme": "T4"}).texte


@base_du_lot
def test_d3_hors_sante_rien_n_est_joint(v2i):
    r = v2i.executer("chercher_connaissance", {"question": "Comment se passe l'alternance en BTS SIO ?", "theme": "T4"})
    assert "deux candidatures en tout" not in r.texte and "enregistrements" not in r.meta


@base_du_lot
def test_d3_levier_regles_absentes_rougit(v2i, levier):
    levier("sante_regles_connaissance_absentes")
    assert "deux candidatures en tout" not in v2i.executer("chercher_connaissance", {"question": S2, "theme": "T4"}).texte


# ── F-HSAN-02 (rebanc du 12/10) : définition citée de « formation non sélective » (code de l'éducation, L612-3, IV) ──
DEFINITION_NS = "- Définition, formation non sélective avec un taux d'accès inférieur à 100 %"


def _fiches_non_selectives(v2i) -> dict[str, str]:
    """Une fiche non sélective par cas (taux sous 100 %, taux à 100 %, sans taux), cherchée dans la base du lot."""
    from src.base_c import outils as bc
    cas = {}
    for (i,) in v2i.base.con.execute("SELECT id FROM formation WHERE selectivite = 'formation non sélective' "
                                     "ORDER BY id"):
        f = bc.lire_fiche(v2i.base, i)
        taux = sorted((k, e["valeur"]) for k, e in f["valeurs"].items() if k.startswith("taux_acces@")
                      and isinstance(e, dict) and e.get("statut") == "disponible" and e.get("valeur") is not None)
        c = "sans_taux" if not taux else ("cent" if float(taux[-1][1]) >= 100 else "sous_cent")
        cas.setdefault(c, i)
        if len(cas) == 3:
            return cas
    raise AssertionError(f"cas introuvables dans la base : {cas}")


@base_du_lot
def test_fhsan02_definition_citee_quand_le_taux_est_sous_100(v2i):
    cas = _fiches_non_selectives(v2i)
    t = _t(v2i, "lire_fiche", id=cas["sous_cent"])
    ligne = [l for l in t.splitlines() if l.startswith(DEFINITION_NS)]
    assert len(ligne) == 1, t[:400]
    d = ligne[0]
    for mot in ("candidatures dépassent les places", "prononce les inscriptions", "projet de formation",
                "acquis de la formation antérieure", "compétences", "caractéristiques de la formation",
                "article L612-3, IV", "« IV.-Pour l'accès aux formations autres que celles prévues au VI",
                "sha256 822d91cd210e"):
        assert mot in d, mot
    assert not re.search(r"sélection|concours", d, re.I)                  # ni « sélection » (VI) ni « concours »
    assert DEFINITION_NS not in _t(v2i, "lire_fiche", id=cas["cent"])
    assert DEFINITION_NS not in _t(v2i, "lire_fiche", id=cas["sans_taux"])


@base_du_lot
def test_fhsan02_definition_une_fois_par_appel(v2i):
    t = _t(v2i, "lire_fiche", ids=["psup:29185", PASS_LILLE_MEDICAMENT])
    assert t.count(DEFINITION_NS) == 1


@base_du_lot
def test_fhsan02_levier_sans_definition_rougit(v2i, levier):
    levier("non_selective_sans_definition")
    assert DEFINITION_NS not in _t(v2i, "lire_fiche", id=_fiches_non_selectives(v2i)["sous_cent"])
