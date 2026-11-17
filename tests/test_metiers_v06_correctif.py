"""Correctif hors ligne de la v0.6 (ordre 2026-10-07-1423, contrat v0.6, section 8.8).

Témoins tirés du banc du 07/10 (`results/demo/2026-10-06-metiers-v06/reponses_banc_v2i_passe*.json`), phrases
recopiées des brouillons archivés, avec les appels d'outil du tour. Chaque correctif a son témoin négatif (le relevé à
tort du banc disparaît), son témoin positif (un vrai défaut reste relevé) et son levier (`ORIENTIA_SABOTAGE_V2`), qui
rend le relevé à tort.

Base : celle de la prod (`c44cb994d85e`), `METIERS_BASE=<chemin>` ; sans elle, les tests sautent (non joués).
"""
from __future__ import annotations

import copy
import json

import pytest

from src.v2 import verificateur as vf
from tests.test_metiers_v05 import BASE, pytestmark  # noqa: F401  (saut partagé)


@pytest.fixture(scope="module")
def outils6():
    from src.v2.outils import Outils
    o = Outils(chemin_base=str(BASE), conversation=True, fil=True)
    o.activer_metiers(v06=True)
    return o


@pytest.fixture(scope="module")
def p6(outils6):
    from src.v2.pipeline import Pipeline

    class Filtre:
        def classify(self, *a, **k):
            raise AssertionError("non appelé")

    return Pipeline(client=None, outils=outils6, classifieur=Filtre(), connaissance=True, conversation=True, fil=True,
                    metiers=True, sources_par_lien=True)


def _etat(outils6, appels):
    from src.v2.pipeline import EtatConversation, noter_resultat
    etat = EtatConversation()
    for nom, args in appels:
        res = outils6.executer(nom, json.dumps(args), etat)
        assert not res.erreur, res.texte
        noter_resultat(nom, res, etat, True, True)
    return etat


# ── C4 : masters écrits dans une voie d'accès Onisep rendue par metiers (point 2) ──────────────────────────────
STATISTICIEN = [("metiers", {"metier": "statisticien"}), ("suites", {"mention": "Mathématiques"})]   # P1 Q6.1
VOIE_STATISTICIEN = ("- **Voie d'accès** : les grandes écoles spécialisées (ENSAE, ENSAI, ISUP) sont présentées comme "
                     "la « voie royale », mais des licences (maths, MIASHS), des BUT science des données ou des "
                     "masters (économétrie, statistiques, maths appliquées) mènent aussi au métier [[f-e16bc023]].")
ACTUAIRE = [("metiers", {"metier": "actuaire"})]                                                         # P3 Q2.1
LIMITE_ACTUAIRE = ("Attention : cette liste est limitée à ma base, la fiche Onisep en cite d'autres, comme un master "
                   "mention finance.")


@pytest.mark.parametrize("appels,phrase", [(STATISTICIEN, VOIE_STATISTICIEN), (ACTUAIRE, LIMITE_ACTUAIRE)])
def test_c4_master_de_la_voie_d_acces_adosse(outils6, p6, appels, phrase):
    etat = _etat(outils6, appels)
    assert not p6._suites_non_adossees(phrase, etat)


def test_c4_master_hors_voie_reste_releve(outils6, p6):
    """Témoin positif : le master Cybersécurité n'est écrit dans aucune sortie d'outil du tour (la voie d'accès de
    l'actuaire n'en parle pas) : C4 le relève toujours."""
    etat = _etat(outils6, ACTUAIRE)
    assert [x["norme"] for x in p6._suites_non_adossees("Tu peux aussi viser un master Cybersécurité.", etat)] \
        == ["CYBERSECURITE"]


def test_c4_mention_hors_enumeration_de_masters_non_adossee(outils6):
    """Seule l'énumération qui suit « master(s) » adosse : « mathématiques » écrit dans la phrase d'intro d'une voie
    (« études orientées mathématiques et informatique ») n'adosse rien (contre-vérification J : une mention présente
    n'importe où rendrait C4 aveugle)."""
    voie = ("Il est accessible à bac + 5 après des études orientées mathématiques et informatique. Niveau bac + 5 "
            "Diplôme d'ingénieur avec spécialisation en cryptographie")
    assert vf.masters_des_voies([voie], outils6.lexique_masters) == set()
    assert vf.masters_des_voies([voie + " Master en informatique"], outils6.lexique_masters) == {"INFORMATIQUE"}


# Lot 1 éco-gestion : « Économétrie, statistiques » est désormais une formation minimale relue du statisticien (13393),
# adossée par la sortie de metiers elle-même : le témoin d'origine ne discriminait plus (vide avec et sans le levier,
# mesuré le 22/10 sur 3bf1c42f6f27). Témoin tiré par script parmi les 166 discriminants
# (docs/domaines/eco_gestion/lot1/mesures/chercher_temoin_c4.py) : la voie de la même fiche f-e16bc023 nomme le master
# Mathématiques, que metiers seul n'adosse par aucun autre chemin.
VOIE_STATISTICIEN_MATHS = "Des masters (mathématiques) mènent aussi au métier [[f-e16bc023]]."


def test_c4_levier_ignore_voies(outils6, p6, monkeypatch):
    etat = _etat(outils6, [("metiers", {"metier": "statisticien"})])
    assert [x["norme"] for x in p6._suites_non_adossees(VOIE_STATISTICIEN_MATHS, etat)] == []
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "c4_ignore_voies")
    assert [x["norme"] for x in p6._suites_non_adossees(VOIE_STATISTICIEN_MATHS, etat)] == ["MATHEMATIQUES"]


BLOC_FAMILLES = (                                                                                       # P2 Q1.1
    "La licence Mathématiques fait partie des licences que le ministère juge compatibles avec **25 mentions de "
    "master** (liste officielle 2026). Les grandes familles de métiers, selon le master choisi :\n\n"
    "- **Finance et assurance** — actuaire [[m-00af357c]], ingénieur/e financier/ère [[m-f96272e3]] : via le master "
    "Actuariat [[c-59e2efbf]] ou Mathématiques et applications [[c-d2984fdd]]")


def test_c4_tete_de_categorie_n_est_pas_une_suite(outils6):
    assert "FINANCE" not in {x["norme"] for x in vf.suites_nommees(BLOC_FAMILLES, outils6.lexique_masters)}


@pytest.mark.parametrize("tete,norme", [
    ("Informatique — Cryptologie et sécurité informatique", "INFORMATIQUE"),     # historique, n° 186
    ("Mathématiques et informatique", "MATHEMATIQUES"),                          # deux mentions
    ("Finance", "FINANCE"),
])
def test_c4_tete_mention_reste_une_suite(outils6, tete, norme):
    texte = f"Les masters possibles :\n- **{tete}** : 12 places."
    assert norme in {x["norme"] for x in vf.suites_nommees(texte, outils6.lexique_masters)}


def test_c4_levier_sans_garde_categorie(outils6, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "c4_sans_garde_categorie")
    assert "FINANCE" in {x["norme"] for x in vf.suites_nommees(BLOC_FAMILLES, outils6.lexique_masters)}


# ── F3 (b) : chaînage d'énumération, phrases sans citation (point 3) ───────────────────────────────────────────
MIASHS = ("- **Master MIASHS** (maths et info appliquées aux sciences humaines et sociales) [[c-ef143d34]] : chargé/e "
          "d'études économiques [[m-95556f00]], démographe [[m-9409db94]] — la voie sciences sociales et économie.")


def test_f3_enumeration_ne_s_allonge_que_d_un_element_retenu(outils6):
    a = vf.AnalyseC5(MIASHS, outils6.lexique_metiers, outils6.lexique_diplomes)
    assert [d["forme"] for u in a.unites for d in u["diplomes"]] == ["MIASHS"]


def test_f3_enumeration_vraie_reste_lue(outils6):
    """Témoin positif du chaînage : « masters : Actuariat, Finance ou Économie » reste une énumération de trois."""
    a = vf.AnalyseC5("Les masters possibles : Actuariat, Finance ou Économie.", outils6.lexique_metiers,
                     outils6.lexique_diplomes)
    assert [d["forme"] for u in a.unites for d in u["diplomes"]] == ["ACTUARIAT", "FINANCE", "ECONOMIE"]


def test_f3b_ne_lit_pas_une_phrase_qui_cite(outils6, p6):
    """P3 Q1.1 : la phrase cite des enregistrements ; F3 (b) ne la lit plus (contrat 4.2), et le tour ne publie plus
    `garantie_metiers=False` à cause d'elle."""
    etat = _etat(outils6, [("metiers", {"mention": "licence Mathématiques"})])
    faux = MIASHS.replace(" [[c-ef143d34]]", "").replace(" [[m-95556f00]]", "").replace(" [[m-9409db94]]", "") \
        .replace("— la voie sciences sociales et économie.", "et cryptologue.")
    assert not p6._f06(MIASHS, etat)["F3_couple"]
    assert p6._f06(faux, etat)["F3_couple"]        # sans citation, un couple non rendu reste relevé


# ── Liste limitée : sens formation vers métier, comptes de la fiche et de l'arrêté (points 5, 5bis, C3) ─────────
def _metiers(outils6, **kw):
    from src.v2.pipeline import EtatConversation
    r = outils6.executer("metiers", json.dumps(kw), EtatConversation())
    assert not r.erreur, r.texte
    return r


def _enr_metier(r, libelle, relation="formation_minimale"):
    return next(e for e in r.meta["enregistrements"].values()
                if e["relation"] == relation and (e.get("metier") or {}).get("libelle") == libelle)


def test_formation_vers_metier_dit_que_la_fiche_en_cite_d_autres(outils6):
    """P3 Q1.1 : « la licence Mathématiques est la formation minimale » de statisticien/ne, dont la fiche en cite 12."""
    r = _metiers(outils6, mention="licence Mathématiques")
    e = _enr_metier(r, "statisticien/ne")
    assert e["liste_limitee"] and e["formations_fiche"] == 12
    assert (f"[[{e['id']}]] statisticien/ne (niveau d'accès au métier : bac + 3 ; la fiche Onisep du métier cite 12 "
            "formations minimales)") in r.texte     # M19, relecture de la prod
    rendu = vf.rendre_citations_v06(f"Statisticien/ne [[{e['id']}]] : la licence Mathématiques est la formation "
                                    "minimale.", {}, {}, r.meta["enregistrements"])[0]
    assert vf.PHRASE_LISTE_LIMITEE in rendu


def test_metier_dont_la_base_relie_toute_la_fiche_sans_limite(outils6):
    """MET.487 (responsable biométrie) : la fiche cite 2 formations minimales, la base relie les 2 ; « la fiche Onisep
    en cite d'autres » y serait faux (mesure C3 du 07/10 : seul cas sur 43)."""
    r = _metiers(outils6, metier="responsable biométrie")
    assert ("Formation minimale (Onisep) : la fiche Onisep cite 2 formations minimales, toutes dans ma base ; "
            "liste complète :") in r.texte
    mins = [e for e in r.meta["enregistrements"].values() if e["relation"] == "formation_minimale"]
    assert len(mins) == 2 and not any(e["liste_limitee"] for e in mins)
    texte = "\n".join(f"- master « {e['diplome']['libelle']} » [[{e['id']}]]" for e in mins)
    assert vf.PHRASE_LISTE_LIMITEE not in vf.rendre_citations_v06(texte, {}, {}, r.meta["enregistrements"])[0]


def test_metier_avec_compte_dit_le_nombre(outils6):
    r = _metiers(outils6, metier="actuaire")
    # Lot 1 éco-gestion : + masters Finance et Statistique et économie du risque (relus en 13393), mesuré le 22/10 sur 83e045a43393 et 3bf1c42f6f27.
    assert "la fiche Onisep cite 7 formations minimales, dont 4 dans ma base ; liste limitée :" in r.texte
    # Mesuré le 27/10 sur la base L3 (d85f7f1d4d0c), train P1 (B219) : 7 des 10 licences compatibles sont dans la base (licences entrées par leur mention au lot L3).
    # Base P2 (7bcdbbe0b031, 29/10, B246) : 8, + la licence Droit, économie (psup:28897, double validée en 13655 au lot L4).
    assert ("- master « Actuariat » (l'arrêté cite 10 licences compatibles, dont 8 dans ma base ; liste limitée) :"
            in r.texte)


def test_metier_absent_du_fichier_formulation_prudente(outils6, monkeypatch):
    """Un métier sans compte connu : aucun nombre, la formulation de la v0.6, liste dite limitée."""
    from src.v2 import metiers as mt
    comptes = copy.deepcopy(mt.comptes_sources())
    del comptes["formations_min_requise"]["MET.861"]
    monkeypatch.setattr(mt, "_COMPTES", comptes)
    r = _metiers(outils6, metier="actuaire")
    assert mt.V06_MINIMALES in r.texte and "cite 7" not in r.texte
    assert _enr_metier(r, "actuaire")["liste_limitee"]


def test_levier_liste_complete_retire_les_limites(outils6, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "liste_complete")
    r = _metiers(outils6, metier="actuaire")
    assert "cite 7" not in r.texte and "l'arrêté cite" not in r.texte
    assert not _enr_metier(r, "actuaire")["liste_limitee"]
    r = _metiers(outils6, mention="licence Mathématiques")
    assert not _enr_metier(r, "statisticien/ne")["liste_limitee"] and "la fiche Onisep du métier cite" not in r.texte


# ── C2 : la phrase de limite une fois par réponse (point 6) ─────────────────────────────────────────────────────
def test_limite_une_seule_fois_sur_deux_paragraphes(outils6, monkeypatch):
    r = _metiers(outils6, metier="actuaire")
    mins = [e for e in r.meta["enregistrements"].values() if e["relation"] == "formation_minimale"]
    texte = (f"Les formations minimales : master Actuariat [[{mins[0]['id']}]].\n\n"
             f"Autre voie : master Mathématiques appliquées, statistique [[{mins[1]['id']}]].\n\nBonne chance.")
    corps = vf.rendre_citations_v06(texte, {}, {}, r.meta["enregistrements"])[0]
    assert corps.count(vf.PHRASE_LISTE_LIMITEE) == 1
    assert corps.index(vf.PHRASE_LISTE_LIMITEE) < corps.index("Autre voie")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "limite_par_paragraphe")
    assert vf.rendre_citations_v06(texte, {}, {}, r.meta["enregistrements"])[0].count(vf.PHRASE_LISTE_LIMITEE) == 2


# ── F7 : la limite de voie dite au format du prompt v6 (retour de Jarvis sur l'ordre 2026-10-07-1423) ─────────────
CAPES = ("le concours externe du CAPES section mathématiques, puis le master M2E mention Professeur du second degré, "
         "pour devenir professeur/e de maths ou de physique-chimie")


def _f7(outils6, texte):
    etat = _etat(outils6, [("metiers", {"mention": "licence Mathématiques"})])
    a = vf.AnalyseC5(texte, outils6.lexique_metiers, outils6.lexique_diplomes)
    return vf.voie_v06(a, vf.voies_reliees(etat.metiers_couples, outils6.lexique_metiers))


@pytest.mark.parametrize("texte", [
    f"Parmi les voies reliées dans ma base, il y a {CAPES}.",
    f"Une voie : {CAPES} (liste limitée à ma base).",
    f"Une voie : {CAPES}. Seule la voie des mathématiques est reliée dans ma base.",
])
def test_f7_limite_au_format_v6_non_relevee(outils6, texte):
    assert not _f7(outils6, texte)


@pytest.mark.parametrize("texte", [
    f"La seule voie : {CAPES}.",
    f"Il n'y a qu'un chemin, uniquement celui-ci : {CAPES}.",
])
def test_f7_voie_unique_presentee_comme_la_seule_relevee(outils6, texte):
    """Avant le 07/10, « seul » ou « uniquement » valait limite : la totalisation passait (témoin rejoué sur e87d1719)."""
    assert _f7(outils6, texte)


def test_rendu_ajoute_la_voie_apres_une_totalisation(outils6):
    r = _metiers(outils6, mention="licence Mathématiques")
    e = next(x for x in r.meta["enregistrements"].values() if x.get("voie_reliee"))
    ajoute = vf.rendre_citations_v06(f"La seule voie : {CAPES} [[{e['id']}]].", {}, {}, r.meta["enregistrements"])[0]
    dite = vf.rendre_citations_v06(f"Parmi les voies reliées dans ma base : {CAPES} [[{e['id']}]].", {}, {},
                                   r.meta["enregistrements"])[0]
    assert "Seule la voie des mathématiques est reliée" in ajoute
    assert "Seule la voie des mathématiques est reliée" not in dite
