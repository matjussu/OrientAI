"""Relecture indépendante de l'affichage sur la base du train V3b (18/11), sept constats renvoyés à la PR B.

Rapports : ~/projets/_orientai-ref/v3b-relecture-affichage/RAPPORT-conformite.md (sorties S-01 à S-38). Un bloc par
point : le témoin de l'écart relevé, la correction, et le levier qui rend le comportement d'avant et fait rougir le
témoin. Les témoins moteur lisent la base de contrôle de la PR B (lien data/processed/base_etape_c.sqlite) ; ceux de la
construction lisent une base jetable.
"""
from __future__ import annotations

import ast
import sqlite3
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
BASE = RACINE / "data/processed/base_etape_c.sqlite"


def _base_train1() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM lien WHERE nature = 'poursuite_onisep' LIMIT 1").fetchone() is not None


base_du_train = pytest.mark.skipif(not _base_train1(), reason="base du train 1 absente")


@pytest.fixture(scope="module")
def o():
    from src.v2.outils import Outils
    o = Outils(conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_licence_pro()
    o.activer_perimetre()
    return o


@pytest.fixture
def sabote(monkeypatch):
    def poser(levier: str | None, variable: str = "ORIENTIA_SABOTAGE_V2"):
        if levier:
            monkeypatch.setenv(variable, levier)
        else:
            monkeypatch.delenv(variable, raising=False)
    poser(None)
    poser(None, "ORIENTIA_SABOTAGE_C")
    return poser


def _base_textes(tmp_path, raisons: list[str], libelles: list[str]) -> sqlite3.Connection:
    con = sqlite3.connect(tmp_path / "t.sqlite")
    con.execute("CREATE TABLE valeur (id TEXT, raison TEXT)")
    con.execute("CREATE TABLE source (source_id TEXT, libelle TEXT)")
    con.executemany("INSERT INTO valeur VALUES ('x', ?)", [(r,) for r in raisons])
    con.executemany("INSERT INTO source VALUES ('s', ?)", [(l,) for l in libelles])
    return con


def _chaines(fichier: Path) -> list[str]:
    """Les chaînes d'un module Python que le code peut écrire (docstrings exclues), f-strings comprises."""
    arbre = ast.parse(fichier.read_text(encoding="utf-8"))
    docs = {id(n.body[0].value) for n in ast.walk(arbre)
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and n.body
            and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    return [n.value for n in ast.walk(arbre) if isinstance(n, ast.Constant) and isinstance(n.value, str)
            and id(n) not in docs]


# ── Point 1 : une raison d'absence d'insertion ne donne jamais une cause (S-14, S-34) ───────────────────────────────
def test_p1_controle_cause_sur_une_base(tmp_path):
    from src.collect.jargon import controler
    propre = _base_textes(tmp_path, ["aucune ligne InserJeunes trouvée pour ce BTS dans ce lycée"], ["MESR (SIES)"])
    assert "T-CAUSE" not in controler(propre)
    propre.execute("INSERT INTO valeur VALUES ('y', 'InserSup ne diffuse aucun taux (6 sortants, effectif trop faible)')")
    assert [f[1] for f in controler(propre)["T-CAUSE"]] == ["effectif trop faible"]


def test_p1_controle_vide_rougit(tmp_path):
    from src.collect.jargon import controler
    assert controler(_base_textes(tmp_path, [], ["MESR (SIES)"]))["T-CAUSE"][0][0] == "*"


def test_p1_falsification(tmp_path):
    from src.collect.base_etape_c import SABOTAGES
    from src.collect.jargon import controler, saboter_cause
    assert "cause_affirmee" in SABOTAGES
    con = _base_textes(tmp_path, ["aucune ligne InserJeunes trouvée pour ce BTS dans ce lycée"], ["MESR (SIES)"])
    saboter_cause(con)
    assert sorted(f[1] for f in controler(con)["T-CAUSE"]) == ["effectif trop faible, hors dispositif"]


def test_p1_aucune_cause_dans_les_raisons_ecrites():
    """Les phrases que la construction (insertion.py) et le moteur (outils.py) peuvent écrire."""
    from src.collect.jargon import causes
    for fichier in ("src/collect/insertion.py", "src/v2/outils.py"):
        assert [t for t in _chaines(RACINE / fichier) if causes(t)] == [], fichier


def test_p1_raison_sans_taux_du_moteur():
    from src.v2.outils import _raison_sans_taux
    assert _raison_sans_taux({"effectif_sortants": 12}) == ("taux non publié par le ministère (12 diplômés sortis des "
                                                            "études, moins de 20)")


# ── Point 6 : « jeu » ne sort d'aucune sortie d'outil, libellés de source compris ─────────────────────────────────────
def test_p6_libelle_de_source(sabote):
    from src.collect.jargon import libelle_source
    assert libelle_source("MESR (SIES), jeu fr-esr-parcoursup, session 2025") == \
        "MESR (SIES), données fr-esr-parcoursup, session 2025"
    assert libelle_source("DEPP-DARES, jeu fr-en-inserjeunes-cfa-formation_fine, BTS en apprentissage") == \
        "DEPP-DARES, données fr-en-inserjeunes-cfa-formation_fine, BTS en apprentissage"
    sabote("jeu_dans_source", "ORIENTIA_SABOTAGE_C")
    assert libelle_source("MESR (SIES), jeu fr-esr-parcoursup, session 2025").endswith("jeu fr-esr-parcoursup, session 2025")


def test_p6_t_jargon_lit_les_libelles_de_source(tmp_path):
    from src.collect.base_etape_c import SABOTAGES
    from src.collect.jargon import controler
    assert "jeu_dans_source" in SABOTAGES
    con = _base_textes(tmp_path, ["aucune ligne"], ["MESR (SIES), jeu fr-esr-parcoursup, session 2025"])
    assert [(f[0], f[1]) for f in controler(con)["T-JARGON"]] == [("source.libelle", "jeu")]


def test_p6_aucun_jeu_dans_les_phrases_du_moteur():
    """« jeux vidéo » (un métier) n'est pas visé : le motif est celui de T-JARGON, appliqué aux phrases écrites."""
    from src.collect.jargon import mots_internes
    for fichier in ("src/v2/outils.py", "src/v2/sante.py", "src/v2/prepas.py", "src/api/fiches.py",
                    "src/eval/format_d.py"):
        fautes = [t for t in _chaines(RACINE / fichier) if "jeu" in mots_internes(t) and "jeux vidéo" not in t]
        assert fautes == [], (fichier, fautes)


# ── Point 2 : le bloc national en trois parts, jamais un taux seul (S-13) ───────────────────────────────────────────
def test_p2_trois_parts_font_cent():
    from src.v2.outils import trois_parts
    assert trois_parts(342, 1536, 2007) == [17, 77, 6]
    assert all(sum(trois_parts(e, p, t)) == 100 for e, p, t in [(1, 1, 3), (0, 5, 7), (10, 0, 10), (333, 333, 1000)])


def _temoin_p2(o) -> bool:
    t = o.executer("lire_fiche", {"id": "psup:28260", "detail": True}).texte
    return ("Chiffre national de la mention, pas celui de cette formation" in t
            and "Que deviennent les 2007 diplômés suivis de cette mention en France, 12 mois après : 17 % ont un emploi "
                "salarié en France ; 77 % continuent leurs études en France ; 6 % sont dans une autre situation" in t
            and "72,61" not in t)


@base_du_train
def test_p2_lire_fiche_dit_les_trois_parts(o, sabote, avant_m1):
    assert _temoin_p2(o)
    r = o.executer("lire_fiche", {"id": "psup:28260", "detail": True})
    nat = sorted(v["valeur"] for v in r.valeurs if v["cle"].startswith("insertion_nationale"))
    assert nat == [6.0, 17.0, 77.0, 2007.0] and all(v["portee"] == "nationale" for v in r.valeurs
                                                   if v["cle"].startswith("insertion_nationale"))


@base_du_train
def test_p2_levier_rend_le_taux_seul_et_rougit(o, sabote, avant_m1):
    sabote("national_taux_seul")
    assert not _temoin_p2(o)


def test_p2_moitie_dite():
    from src.v2.outils import MOITIE, phrase_trois_parts
    assert MOITIE[:-1] in phrase_trois_parts(100, [20, 30, 50]) and MOITIE[:-1] not in phrase_trois_parts(100, [21, 30, 49])


# Grain de l'établissement (décision de Matteo 15782, option A) : licence LLCER de Versailles, 21 sortis, 144 poursuivants,
# 47,62 % d'emploi salarié sur les sortis (mesures/insertion_trois_parts.json de docs/catalogue/revue/relecture-v3b).
LLCER = "Que deviennent les 165 diplômés suivis, 12 mois après : 6 % ont un emploi salarié en France ; 87 % continuent leurs " \
        "études en France ; 7 % sont dans une autre situation que la source ne détaille pas"


def _temoin_p2_etab(o) -> bool:
    ess = o.executer("lire_fiche", {"id": "psup:10002"}).texte
    det = o.executer("lire_fiche", {"id": "psup:10002", "detail": True}).texte
    ligne = next((l for l in det.splitlines() if l.startswith("- Insertion (InserSup")), "")
    return (LLCER in ess and "47,62" not in ess and "57,14" not in ess
            and ligne.index(LLCER) < ligne.index("sur les 21 diplômés sortis des études seulement") and "47,62" not in ligne)


@pytest.fixture
def avant_m1(monkeypatch):
    """M1 (ordre 2026-12-03-1124) : le point 2 (trois parts) est le repli d'avant M1 ; la ligne servie est testée par
    tests/test_insertion_m1.py."""
    import src.v2.outils as so
    monkeypatch.setattr(so.m1, "pour_ligne", lambda *a, **k: None)
    monkeypatch.setattr(so.m1, "national", lambda *a, **k: None)


@base_du_train
def test_p2_etablissement_trois_parts_d_abord(o, sabote, avant_m1):
    assert _temoin_p2_etab(o)
    r = o.executer("lire_fiche", {"id": "psup:10002"})
    assert sorted((v["cle"], v["valeur"]) for v in r.valeurs if v["cle"].startswith(("insertion.part", "insertion.dipl"))) == [
        ("insertion.diplomes_suivis", 165.0), ("insertion.part_autre", 7.0), ("insertion.part_emploi_salarie_fr", 6.0),
        ("insertion.part_poursuite", 87.0)]


@base_du_train
def test_p2_etablissement_levier_rend_le_taux_et_rougit(o, sabote, avant_m1):
    sabote("etablissement_taux_seul")
    assert not _temoin_p2_etab(o)
    assert "47,62" in o.executer("lire_fiche", {"id": "psup:10002"}).texte


def test_p2_secours_ecrit_les_trois_parts():
    """Le secours « fiches » (pipeline._insertion_a_paire) passe par la même fonction."""
    from src.v2.pipeline import _insertion_a_paire
    lib = " (InserSup, promotion 2024, LLCER)"
    par = {f"insertion.{k}": (None, {"valeur": v, "portee": None, "libelle": "Insertion, x" + lib})
           for k, v in (("effectif_sortants", 21), ("effectif_poursuivants", 144), ("taux_emploi_salarie_fr_12m", 47.62))}
    assert LLCER in _insertion_a_paire(par)


# ── Point 3 : homonymes, ce qui les distingue dit sans contradiction (S-09) ───────────────────────────────────────────
S09 = {"types": ["licence"], "communes": ["Paris"], "intitule_contient": "Gestion"}


def _cnam(o) -> list[str]:
    """Les lignes CNAM INTEC d'une liste servie (lues aussi par le point 7)."""
    return [l for l in o.executer("chercher_formations", S09).texte.splitlines() if "CNAM INTEC" in l]


# B733 (29/11) : le témoin d'origine, les 8 licences CNAM INTEC, est désormais séparé par le catalogue en 4 paires (le
# nom Parcoursup nomme le lycée partenaire : Valence, Marseille, Lyon, Metz). Les témoins sont des groupes restés
# homonymes : la sélectivité seule diffère (Sorbonne, double licence Histoire / Information et communication), le lieu
# seul diffère (la paire CNAM de Valence). Le cas « N autres ont la même ligne que celle-ci » n'a plus d'exemple : mesure
# du 29/11 sur la base 9956b97769a3, les 12 groupes où la sélectivité ou le lieu diffèrent ont tous 2 fiches.
def _lignes(o, ids: list[str]) -> list[str]:
    return [l for l in o.executer("comparer", {"ids": ids}).texte.splitlines() if l.startswith("- [")]


def _temoin_p3(o) -> bool:
    sorbonne, cnam = _lignes(o, ["psup:35152", "psup:35166"]), _lignes(o, ["psup:53104", "psup:53120"])
    return (len(sorbonne) == 2 and len(cnam) == 2
            and all("elles diffèrent par la sélectivité dite" in l and "rien ici ne les distingue" not in l
                    and "seule la sélectivité" not in l for l in sorbonne)
            and all("elles diffèrent par le lieu des cours" in l for l in cnam))


@base_du_train
def test_p3_selectivite_et_lieu_sans_contradiction(o, sabote):
    assert _temoin_p3(o)
    l35152, l35166 = _lignes(o, ["psup:35152", "psup:35166"])
    assert "celle-ci : formation sélective" in l35152 and "celle-ci :" not in l35166


@base_du_train
def test_p3_vrais_homonymes_inchanges(o, sabote):
    """Deux fiches que rien ne distingue gardent leur phrase (Sciences Po, double licence Histoire ; Lannion, témoin
    d'origine, est séparé par le catalogue depuis B733)."""
    t = o.executer("comparer", {"ids": ["psup:32552", "psup:32553"]}).texte
    assert t.count("rien ici ne les distingue") == 2


@base_du_train
def test_p3_levier_rend_la_contradiction_et_rougit(o, sabote):
    sabote("homonyme_avant")
    assert not _temoin_p3(o)


# ── Point 4 : le lien de la fiche Parcoursup dit pour ce qu'il est (S-22) ─────────────────────────────────────────────
def _temoin_p4(o) -> bool:
    t = o.executer("suites", {"id": "psup:28998"}).texte
    return ("Lien donné par la fiche Parcoursup pour les places en 2e année" in t and "2026-27-numerus-apertus.pdf ; ce "
            "n'est pas le document dont viennent les places données plus bas" in t)


@base_du_train
def test_p4_lien_d_un_autre_document_dit(o, sabote):
    assert _temoin_p4(o)


@base_du_train
def test_p4_levier_rend_le_lien_d_avant_et_rougit(o, sabote):
    sabote("lien_places_sans_reserve")
    assert not _temoin_p4(o)


# ── Point 5 : une session non disponible ne se colle plus à une session disponible dans une liste (S-10) ────────────
def _ligne_s10(o) -> str:
    t = o.executer("chercher_masters", {"departements": ["75"]}).texte
    return next(l for l in t.splitlines() if "[mm:0900816N1CXR]" in l)


@base_du_train
def test_p5_capacite_sans_non_disponible_accole(o, sabote):
    l = _ligne_s10(o)
    assert "Capacité d'accueil : 26 places" in l and "non disponible (chiffre publié" not in l


@base_du_train
def test_p5_detail_garde_la_session(o, sabote):
    t = o.executer("lire_fiche", {"id": "mm:0900816N1CXR", "detail": True}).texte
    cap = next(l for l in t.splitlines() if l.startswith("- Capacité d'accueil"))
    # B795 (lot rendu vérité 3, 01/12) : la raison « chiffre publié sur la page officielle [...] » se rend « à lire sur
    # la page officielle de la formation (session 2026) : ... » ; la session reste dite.
    assert "à lire sur la page officielle de la formation (session 2026) : " in cap and "26 places" in cap


@base_du_train
def test_p5_levier_rend_la_ligne_d_avant_et_rougit(o, sabote):
    sabote("session_sans_millesime")
    assert "Capacité d'accueil : non disponible (chiffre publié" in _ligne_s10(o)


# ── Point 7 : aucun tiret long dans une sortie d'outil (S-09, S-10, S-31) ─────────────────────────────────────────────
def test_p7_normalisation():
    from src.v2.outils import sans_tiret_long
    assert sans_tiret_long("Comptabilité \u2013 Contrôle \u2014 Audit") == "Comptabilité - Contrôle - Audit"


@base_du_train
def test_p7_sorties_sans_tiret_long(o, sabote):
    assert _cnam(o) and not any(c in "\n".join(_cnam(o)) for c in "\u2013\u2014")
    sabote("tiret_long_garde")
    assert "\u2013" in "\n".join(_cnam(o))


def test_toute_ligne_de_source_passe_par_libelle_source(monkeypatch):
    """Construction du 19/11 refusée par T-JARGON : les sources posées par les modules du graphe (insersup_salaires_2022,
    sise_diplomes_2024_25) gardaient « jeu fr-... ». Elles passent maintenant au même endroit que les autres."""
    from src.collect import base_etape_c as bec
    from src.collect import graphe_annees_ouvertes, graphe_fil_maths
    from src.collect.sources_officielles import charger_verrou
    monkeypatch.delenv("ORIENTIA_SABOTAGE_C", raising=False)
    verrou = charger_verrou()
    brutes = [graphe_fil_maths.source_salaires_2022(verrou), graphe_annees_ouvertes.source_ligne(verrou)]
    assert all("jeu fr-" in s["libelle"] for s in brutes)                   # le cas existe : le test n'est pas vide
    assert not any("jeu fr-" in s["libelle"] for s in bec.sources_montrees(brutes))
    monkeypatch.setenv("ORIENTIA_SABOTAGE_C", "jeu_dans_source")
    assert all("jeu fr-" in s["libelle"] for s in bec.sources_montrees(brutes))
