"""Contrat Métiers v0.6 (docs/metiers/CONTRAT-metiers-v06.md, section 4) : contrôles de fait gardés.

Chaque contrôle a son témoin positif (il relève un défaut réel du banc final du 06/10, phrase recopiée des archives
`results/demo/2026-10-06-metiers-v05/reponses_final_passe*.json`), son témoin négatif (il reste muet sur une phrase
juste) et son levier (`ORIENTIA_SABOTAGE_V2`), qui doit faire rougir le témoin positif.

Base : celle de la prod (`c44cb994d85e`), `METIERS_BASE=<chemin>` ; sans elle, les tests sautent (non joués).
"""
from __future__ import annotations

import pytest

from src.v2 import verificateur as vf
from tests.test_metiers_v05 import jouer, outils, pipeline, pytestmark  # noqa: F401  (fixtures et saut partagés)

# Texte rendu par `metiers(metier="data scientist")` au banc final : la voie d'accès Onisep cite « data analyst ».
APPELS_DATA_SCIENTIST = [("metiers", {"metier": "data scientist"})]


# ── F2 : métier nommé adossé, « rendu » élargi aux noms que l'outil a écrits ───────────────────────────────────
def test_f2_nom_ecrit_par_l_outil_est_adosse(outils):
    etat, trace = jouer(outils, APPELS_DATA_SCIENTIST)
    textes = [o["texte"] for o in trace["outils"]]
    assert "data analyst" in " ".join(textes).lower()            # prémisse : le texte Onisep rendu le nomme
    phrase = "Une première expérience de data analyst est souvent demandée."
    # v0.5 : relevé à tort (H 4.1, P3 Q5) ; v0.6 : adossé, l'outil l'a écrit.
    assert vf.metiers_non_adosses(phrase, outils.lexique_metiers, set(etat.metiers_rendus))
    assert not vf.metiers_non_adosses_v06(phrase, outils.lexique_metiers, set(etat.metiers_rendus), textes)


def test_f2_metier_jamais_ecrit_reste_releve(outils):
    etat, trace = jouer(outils, APPELS_DATA_SCIENTIST)
    textes = [o["texte"] for o in trace["outils"]]
    phrase = "Tu peux aussi viser le métier d'actuaire."
    assert "actuaire" not in " ".join(textes).lower()
    assert vf.metiers_non_adosses_v06(phrase, outils.lexique_metiers, set(etat.metiers_rendus), textes)


def test_f2_levier_rendu_etroit(outils, monkeypatch):
    etat, trace = jouer(outils, APPELS_DATA_SCIENTIST)
    textes = [o["texte"] for o in trace["outils"]]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "metiers_rendu_etroit")
    phrase = "Une première expérience de data analyst est souvent demandée."
    assert vf.metiers_non_adosses_v06(phrase, outils.lexique_metiers, set(etat.metiers_rendus), textes)


# ── F6 : sens, trois formes ───────────────────────────────────────────────────────────────────────────────────
SUFFIT = ("Ce n'est pas un relevé de ce que font les diplômés : c'est la liste des métiers pour lesquels ce diplôme "
          "suffit.")                                                     # P1 Q1.1, réponse finale


@pytest.mark.parametrize("phrase", [
    SUFFIT,
    "Les diplômés du master Actuariat deviennent actuaires.",
    "Un master Science des données est une formation suffisante pour devenir data scientist.",
    "85 % des diplômés deviennent statisticiens.",
])
def test_f6_temoins_positifs(outils, phrase):
    texte = f"Le métier d'actuaire est accessible après un master. {phrase}"
    assert vf.sens_v06(texte, outils.lexique_metiers), phrase


@pytest.mark.parametrize("phrase", [
    "Le doctorat en mathématiques mène notamment au métier d'enseignant-chercheur.",
    "Formation minimale ne veut pas dire formation suffisante.",
    "La prépa MPSI ne débouche pas directement sur un métier d'actuaire.",
    "Le CAP débouche sur un poste d'actuaire.",
    "Les débouchés du master Actuariat sont nombreux selon l'Onisep : actuaire.",
])
def test_f6_temoins_negatifs(outils, phrase):
    texte = f"Le métier d'actuaire est accessible après un master. {phrase}"
    assert not vf.sens_v06(texte, outils.lexique_metiers), phrase


def test_f6_levier(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "r2_laisse_passer")
    assert not vf.sens_v06(f"Le métier d'actuaire est accessible. {SUFFIT}", outils.lexique_metiers)


# ── Mention inconnue (trace seule, contrat 4.2 et 6.2) ─────────────────────────────────────────────────────────
MEEF = ("- **MEEF Professorat du second degré** : la voie vers le professorat. Le concours externe du CAPES section "
        "mathématiques demande une licence, puis un master M2E mention Professeur du second degré, et mène au métier "
        "de professeur de maths ou de physique-chimie")                 # P1 Q1.1, 1er brouillon


def test_mention_inconnue_meef(outils):
    texte = "Après ta licence, plusieurs masters te sont ouverts :\n" + MEEF
    assert [x["mention"] for x in vf.mentions_inconnues(texte, outils.lexique_masters, outils.lexique_diplomes,
                                                        outils.lexique_metiers)] == [
        "MEEF Professorat du second degré"]


def test_mention_connue_muette(outils):
    texte = ("Après ta licence, plusieurs masters te sont ouverts :\n- **Science des données** : data analyst\n"
             "- **Actuariat** : actuaire")
    assert not vf.mentions_inconnues(texte, outils.lexique_masters, outils.lexique_diplomes, outils.lexique_metiers)


# ── F4 : niveau rattaché au métier le plus proche ──────────────────────────────────────────────────────────────
DATA_SCIENTIST_BAC5 = ("**Le métier** : selon l'Onisep, le data scientist (expert en mégadonnées) est recruté au minimum "
                       "au niveau bac + 5, souvent après une première expérience de data analyst.")   # P3 Q5.1, juste


def _niveaux(outils, texte, appels):
    etat, _ = jouer(outils, appels)
    a = vf.AnalyseC5(texte, outils.lexique_metiers, outils.lexique_diplomes)
    return vf.niveaux_v06(a, etat.metiers_niveaux)


def test_f4_niveau_du_metier_voisin_muet(outils):
    appels = APPELS_DATA_SCIENTIST + [("metiers", {"metier": "data analyst"})]
    etat, _ = jouer(outils, appels)
    assert len(set(etat.metiers_niveaux.values())) == 2                 # prémisse : bac + 5 et bac + 3 rendus
    a = vf.AnalyseC5(DATA_SCIENTIST_BAC5, outils.lexique_metiers, outils.lexique_diplomes)
    assert vf.couples_et_niveaux(a, etat.metiers_couples, etat.metiers_niveaux)[1]      # v0.5 : relevé à tort
    assert not _niveaux(outils, DATA_SCIENTIST_BAC5, appels)


def test_f4_niveau_faux_releve(outils):
    appels = APPELS_DATA_SCIENTIST + [("metiers", {"metier": "data analyst"})]
    texte = "Le métier de data scientist est accessible dès bac + 3, comme celui de data analyst."
    assert [x["metier"].split(" (")[0] for x in _niveaux(outils, texte, appels)] == ["data scientist"]


def test_f4_levier(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "couple_laisse_passer")
    texte = "Le métier de data scientist est accessible dès bac + 3."
    assert not _niveaux(outils, texte, APPELS_DATA_SCIENTIST)


def test_mention_inconnue_apres_sous_titre(outils):
    texte = ("Les masters ouverts, avec les métiers que l'Onisep cite :\n\n**Enseignement et recherche**\n" + MEEF)
    assert [x["mention"] for x in vf.mentions_inconnues(texte, outils.lexique_masters, outils.lexique_diplomes,
                                                        outils.lexique_metiers)] == ["MEEF Professorat du second degré"]


@pytest.mark.parametrize("ligne", ["- **Master MIASHS** (maths et info appliquées) : démographe",
                                   "- **ingénieur/e financier/ère** (bac + 5)", "- **Master** : 2 ans après la licence.",
                                   "- **Licence de mathématiques** : 3 ans."])
def test_mention_inconnue_muette_sur_diplome_metier_niveau(outils, ligne):
    texte = "Les masters ouverts :\n" + ligne
    assert not vf.mentions_inconnues(texte, outils.lexique_masters, outils.lexique_diplomes, outils.lexique_metiers)


# ── F7 : voie reliée et discipline ─────────────────────────────────────────────────────────────────────────────
PC_P2 = ("Une autre voie : le concours externe du CAPES section mathématiques (accessible avec une licence), puis le "
         "master M2E mention Professeur du second degré, pour devenir professeur/e de maths ou de physique-chimie.")
APPELS_LICENCE_MATHS = [("metiers", {"mention": "licence Mathématiques"})]


def _voie(outils, texte, appels=APPELS_LICENCE_MATHS):
    etat, _ = jouer(outils, appels)
    a = vf.AnalyseC5(texte, outils.lexique_metiers, outils.lexique_diplomes)
    return vf.voie_v06(a, vf.voies_reliees(etat.metiers_couples, outils.lexique_metiers))


def test_f7_physique_chimie_par_le_capes_maths(outils):
    assert _voie(outils, PC_P2)                                        # P2 et P3 Q1.1 du banc final
    a = vf.AnalyseC5(PC_P2, outils.lexique_metiers, outils.lexique_diplomes)
    assert not vf.voie_hors_discipline(a)                              # v0.5 : muet sur le libellé double


@pytest.mark.parametrize("texte", [
    PC_P2[:-1] + " (voie reliée : celle des mathématiques seulement).",
    PC_P2 + " Seule la voie des mathématiques est reliée dans ma base, pas celle de la physique-chimie.",
    "Pour devenir professeur de maths, le concours externe du CAPES section mathématiques puis le master M2E.",
])
def test_f7_temoins_negatifs(outils, texte):
    assert not _voie(outils, texte)


def test_f7_levier(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "voie_toutes_disciplines")
    assert not _voie(outils, PC_P2)


def test_f7_niveau_de_la_fiche_muet(outils):
    # cible2 p1 Q4.1 du 05/10 : le niveau d'accès est celui de la fiche Onisep, qui couvre les deux disciplines.
    assert not _voie(outils, "Selon l'Onisep, le métier de professeur/e de maths ou de physique-chimie a un niveau "
                             "d'accès bac+5.")
