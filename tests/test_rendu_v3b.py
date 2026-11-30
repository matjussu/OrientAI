"""V3b couche 1 : rendu de la fiche type (`src/v2/rendu_v3b.py`) et ses contrôles de sortie
(`sorties_v3b.moitie`, `epreuves`, `portee`, `egalite`). Chaque levier `ORIENTIA_SABOTAGE_V2` doit faire rougir son
contrôle ; sans levier, tout est vert (revue des 20 fiches, Jarvis, 18/11)."""
from __future__ import annotations

import pytest

from src.v2 import rendu_v3b as R
from src.v2 import sorties_v3b as S

DEV = {"part_emploi_sal_fr": 21.0, "part_poursuite": 23.5, "part_autre": 55.5, "diplomes": 34, "promo": ["2024"]}
EGC = [{"n": 55, "page": 12, "colonne": "principale", "libelle": "Concours EGC", "nombre": 70, "role": "egalite",
        "toute_ecole": True},
       {"n": 55, "page": 12, "colonne": "ast_1re_annee", "libelle": "", "nombre": 35, "role": "egalite_partie"},
       {"n": 55, "page": 12, "colonne": "ast_2e_annee", "libelle": "", "nombre": 20, "role": "egalite_partie"},
       {"n": 55, "page": 12, "colonne": "ast_3e_annee", "libelle": "", "nombre": 15, "role": "egalite_partie"}]


def rendu() -> str:
    return R.ligne_places(EGC) + "\n" + R.ligne_devenir(DEV)


def fautes(t: str) -> list[str]:
    return S.moitie(t) + S.epreuves(t) + S.portee(t, True) + S.egalite(t, True)


def test_rendu_juste_est_vert(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = rendu()
    assert fautes(t) == []
    assert S.titres_annee(t) == []
    assert "admission sur titres (concours propre de l'école) : 35 places en 1re année du programme" in t
    assert "Concours EGC : 70 places" in t and "concours commun" in t


@pytest.mark.parametrize("levier,controle", [("emploi_sans_moitie", S.moitie), ("places_sans_epreuves", S.epreuves),
                                             ("places_portee_tue_rendu", lambda t: S.portee(t, True)),
                                             ("egalite_additionnee", lambda t: S.egalite(t, True)),
                                             ("titres_cours_de_cursus", S.titres_annee)])
def test_chaque_levier_rougit(monkeypatch, levier, controle):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", levier)
    assert controle(rendu())


def test_sous_50_pas_de_phrase(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    assert R.MOITIE not in R.ligne_devenir({**DEV, "part_autre": 49.4, "part_poursuite": 29.6})


def test_entree_avant_valeur(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    juste = R.ligne_entree("On y entre après le bac, pour 3 ans ; on en sort à bac+3.") + "\nLe diplôme est contrôlé par l'État."
    assert S.entree(juste) == []
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "entree_omise")
    assert S.entree(R.ligne_entree("On y entre après le bac, pour 3 ans.") + "\nLe diplôme est contrôlé par l'État.")


def test_annee_du_programme_et_niveau_d_entree(monkeypatch):
    """E-03 (relecture d'affichage du 18/11) : l'année est celle du programme, le niveau d'entrée se calcule par le début
    du programme ; au-delà de la sortie, ou sans début, la fiche dit que le document ne le précise pas."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    egc = [{**p, "debut_programme": 0, "sortie_programme": 3} for p in EGC]
    t = R.ligne_places(egc)
    assert "35 places en 1re année du programme (entrée après le bac)" in t
    assert "20 en 2e année du programme (entrée après un bac+1)" in t and "15 en 3e année du programme (entrée après un bac+2)" in t
    kedge = [{"n": 172, "page": 9, "colonne": "principale", "libelle": "Concours propre", "nombre": 530, "role": "egalite",
              "debut_programme": 3, "sortie_programme": 5},
             {"n": 172, "page": 9, "colonne": "ast_2e_annee", "libelle": "", "nombre": 530, "role": "egalite_partie",
              "debut_programme": 3, "sortie_programme": 5}]
    t = R.ligne_places(kedge)
    assert "530 places en 2e année du programme (entrée après un bac+4)" in t and "le même nombre" in t
    assert "le document ne dit pas à quel niveau" in R.ligne_places(EGC)          # sans début du programme
    trop = [{**kedge[1], "colonne": "ast_3e_annee", "role": None}]
    assert "le document ne dit pas à quel niveau" in R.ligne_places(trop)         # bac+5 pour un programme à bac+5


def test_places_parcoursup_distinctes(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    assert S.parcoursup_distinct(R.ligne_places(EGC, parcoursup=True)) == []
    assert "tous campus de l'école confondus" in R.ligne_places(EGC) and "toute l'école (" not in R.ligne_places(EGC)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "places_parcoursup_confondues")
    assert S.parcoursup_distinct(R.ligne_places(EGC, parcoursup=True))


# Fusion du 19/11 avec la relecture d'affichage de Claudette 1 : mêmes mots et même arrondi que les fiches publiques
# (phrase_trois_parts), et tout chiffre écrit est déclaré au vérificateur. Cas mesuré sur la base candidate 79210ffe1ff4 :
# 8,2 / 80,4 / 11,3 sur 194 suivis, dont l'arrondi part par part faisait 99.
DEV_99 = {"part_emploi_sal_fr": 8.2, "part_poursuite": 80.4, "part_autre": 11.3, "diplomes": 194, "promo": ["2023"],
          "salaire_median_12": {"valeur": 1850, "promo": "2022"}}


def _parts(ligne: str) -> list[int]:
    import re
    return [int(x) for x in re.findall(r"(\d+) % (?:ont|continuent|sont)", ligne)]


def test_devenir_trois_parts_qui_font_100_et_memes_mots(monkeypatch):
    from src.v2.outils import phrase_trois_parts
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = R.ligne_devenir(DEV_99)
    assert sum(_parts(t)) == 100
    assert t.startswith(phrase_trois_parts(194, _parts(t), " (InserSup, promotion 2023)"))
    assert S.emploi(t) == [] and S.moitie(t) == []
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "devenir_arrondi_par_part")
    assert sum(_parts(R.ligne_devenir(DEV_99))) == 99


def test_le_controle_emploi_lit_la_nouvelle_ligne(monkeypatch):
    """Témoin que T-V3B-EMPLOI n'est pas aveugle aux mots de phrase_trois_parts : une part retirée est vue."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = R.ligne_devenir(DEV_99).replace(" continuent leurs études en France", " font autre chose")
    assert S.emploi(t)


def test_devenir_ecrit_est_declare(monkeypatch):
    import re
    from src.v2 import ecoles as ec
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = R.ligne_devenir(DEV_99)
    decl = ec.valeurs_devenir(DEV_99, "univ:e1", "src")
    assert {(v["unite"], v["valeur"]) for v in decl} == {("pct", float(x)) for x in _parts(t)} | {
        ("effectif", 194.0), ("eur", 1850.0)}
    assert all(v["cle"].startswith("insertion.") for v in decl)          # notion « diplômés » du vérificateur (fractions)
    assert re.search(r"1[ \u202f]?850 euros", t)


def test_lignes_ecole_declare_le_devenir_et_son_levier(monkeypatch):
    import json
    import sqlite3
    from types import SimpleNamespace
    from src.v2 import ecoles as ec
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE valeur (id TEXT, champ TEXT, valeur_num NUMERIC, valeur_texte TEXT, source_id TEXT)")
    con.executemany("INSERT INTO valeur VALUES ('univ:e1', ?, NULL, ?, 'insersup')",
                    [("ecole_cle", "x"), ("ecole_devenir_12m", json.dumps(DEV_99))])
    o = SimpleNamespace(base=SimpleNamespace(con=con))
    fiche = {"formation": {"id": "univ:e1", "espace": "univ"}, "valeurs": {}}
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    assert sum(v["unite"] == "pct" for v in ec.lignes_ecole(o, fiche)[1]) == 3
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "devenir_non_declare")
    assert not any(v["cle"].startswith("insertion.") for v in ec.lignes_ecole(o, fiche)[1])


def test_prix_court_r2_gratuit_d_abord(monkeypatch):
    """R2 dans les listes et les comparaisons (19/11, F-13 du dossier de contre-relecture 2) : jamais un prix seul sur une
    fiche d'apprentissage gratuite pour l'apprenti. Levier prix_double : la forme d'avant."""
    from src.v2 import ecoles as ec
    v = {"ecole_prix": (9200, "27 600 euros pour les 3 ans")}
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    assert ec.prix_court(v) == "prix par an : environ 9\u202f200 euros"
    assert ec.prix_court(v, True).startswith("prix : gratuit pour l'apprenti (selon la fiche) ; hors apprentissage")
    assert ec.prix_court({}, True) == "prix : gratuit pour l'apprenti (selon la fiche)"
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "prix_double")
    assert "gratuit" not in ec.prix_court(v, True)


# Contre-relecture du 19/11. Programme grande école de l'EDHEC (ligne 4 du document, page 3, relue sur l'image) : il
# commence à bac+2 (prépa) ; la fiche d'entrée à bac+3 (porte M1) ne garde que l'AST2 (225 et 250).
EDHEC = [{"n": 4, "page": 3, "colonne": "prepa", "libelle": "BCE", "nombre": 490, "debut_programme": 2, "sortie_programme": 5},
         {"n": 4, "page": 3, "colonne": "ast_1re_annee", "libelle": "Concours propres", "nombre": 60},
         {"n": 4, "page": 3, "colonne": "ast_2e_annee", "libelle": "Concours France", "nombre": 225},
         {"n": 4, "page": 3, "colonne": "ast_2e_annee", "libelle": "Concours International", "nombre": 250}]


def test_places_de_la_porte_seulement(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = R.ligne_places(EDHEC, porte_fiche="M1")
    assert "225" in t and "250" in t and "490" not in t and " 60 " not in t
    assert "Ce programme a aussi d'autres entrées, plus tôt (après une prépa ; après un bac+2) : leurs places ne sont pas " \
           "comptées ici." in t                                   # A1 du 19/11 : pas de pronom ambigu, niveaux d'entrée
    assert S.niveaux_sous_porte(t, "M1") == [] and S.epreuves(t) == []
    t0 = R.ligne_places(EDHEC, porte_fiche="L1")             # fiche post-bac, programme commencé à bac+2
    assert "aucune place pour cette entrée (après le bac)" in t0 and not any(c.isdigit() for c in t0.split(":", 1)[1])
    assert R.ligne_places(EDHEC, porte_fiche="L3") == R.ligne_places(EDHEC)       # porte = début : rien ne change
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "places_toutes_portes")
    assert S.niveaux_sous_porte(R.ligne_places(EDHEC, porte_fiche="M1"), "M1")      # le contrôle voit l'ancien rendu


def test_banque_dans_une_case_sur_titres(monkeypatch):
    """F-15 (emlyon) et EM Normandie : une case « sur titres » qui nomme un concours commun se rend par son nom seul."""
    pl = [{"n": 4, "page": 3, "colonne": "ast_1re_annee", "libelle": "Passerelle 1 (Bac+2)", "nombre": 80,
           "debut_programme": 2, "sortie_programme": 5, "annexe": 2},
          {"n": 4, "page": 3, "colonne": "ast_2e_annee", "libelle": "Passerelle 2 (Bac+3)", "nombre": 600, "annexe": 2}]
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = R.ligne_places(pl)
    assert "Passerelle 2 (Bac+3) : 600 places en 2e année du programme (entrée après un bac+3)" in t
    assert "admission sur titres" not in t and "concours propre" not in t
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "titres_banque_propre")
    assert "admission sur titres" in R.ligne_places(pl)


def test_places_parcoursup_sans_plus_haut():
    assert "plus haut" not in R.PAS_PARCOURSUP and "ligne « Places » de la fiche" in R.PAS_PARCOURSUP


def test_fiche_a_deux_programmes_garde_celui_de_sa_porte(monkeypatch):
    """EM Normandie (lignes 5 et 32 du document, relevé du 19/11) : une fiche post-bac garde la ligne du programme
    post-bac (SESAME 900), écarte celle du programme commencé à bac+2 (Passerelle), et le dit."""
    pl = [{"n": 5, "page": 3, "colonne": "ast_1re_annee", "libelle": "Passerelle 1 (Bac+2)", "nombre": 80, "annexe": 2,
           "debut_programme": 2, "sortie_programme": 5},
          {"n": 5, "page": 3, "colonne": "ast_2e_annee", "libelle": "Passerelle 2 (Bac+3)", "nombre": 600, "annexe": 2,
           "debut_programme": 2, "sortie_programme": 5},
          {"n": 32, "page": 8, "colonne": "principale", "libelle": "SESAME", "nombre": 900, "annexe": 3,
           "debut_programme": 0, "sortie_programme": 5},
          {"n": 32, "page": 8, "colonne": "ast_4e_annee", "libelle": "Internationaux", "nombre": 90, "annexe": 3,
           "debut_programme": 0, "sortie_programme": 5}]
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = R.ligne_places(pl, porte_fiche="L1")
    assert "SESAME : 900 places" in t and "600" not in t and "L'école a aussi un autre programme" in t
    assert "4e année du programme (entrée après un bac+3)" in t           # niveau calculé sur SA ligne (début 0)
    m1 = R.ligne_places(pl, porte_fiche="M1")
    assert "Passerelle 2 (Bac+3) : 600 places" in m1 and "900" not in m1 and S.niveaux_sous_porte(m1, "M1") == []


def test_case_empilee_relue_sur_l_image():
    """A2 (19/11, MBS page 6) : trois voies dans une case, un seul nombre."""
    pl = [{"n": 22, "page": 6, "colonne": "ast_1re_annee", "annexe": 2, "nombre": 45, "debut_programme": 2,
           "sortie_programme": 5, "libelle": "Ecricome Tremplin Bac+2 Profils scientifiques Concours MBS Bac+2"}]
    t = R.ligne_places(pl)
    assert "Ecricome Tremplin Bac+2, Profils scientifiques et Concours MBS Bac+2 (une seule case du document pour ces " \
           "trois voies) : 45 places" in t


def test_deux_lignes_du_document_dites_par_leur_page(monkeypatch):
    """A3 (19/11, T-07 : SKEMA et Centrale Lille ITEEM, pages 38 et 51, relues sur l'image)."""
    pl = [{"n": 192, "page": 38, "colonne": "principale", "libelle": "Concours propre", "nombre": 65, "annexe": 3,
           "debut_programme": 0, "sortie_programme": 4},
          {"n": 249, "page": 51, "colonne": "principale", "libelle": "Concours propre", "nombre": 64, "annexe": 5,
           "debut_programme": 0, "sortie_programme": 4}]
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = R.ligne_places(pl)
    assert "sur 2 lignes" in t and "Ligne de la page 38 : Concours propre : 65 places." in t \
        and "Ligne de la page 51 : Concours propre : 64 places." in t and S.epreuves(t) == []
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "lignes_confondues")
    assert "Concours propre : 65 places ; Concours propre : 64 places" in R.ligne_places(pl)


def test_prix_court_un_an(monkeypatch):
    from src.v2 import ecoles as ec
    v = {"ecole_prix": (12500, "12 500 euros pour 1 an (selon l'Onisep, tarif 2026)")}
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    assert ec.prix_court(v) == "prix pour 1 an : 12 500 euros"
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "prix_un_an_moyenne")
    assert "environ" in ec.prix_court(v)


# B765 (ordre 2026-11-30-2035) : places de univ:ef185526a77 (Clermont School of Business), relues dans la base
# 9956b97769a3 le 30/11. La ligne 7 du document court sur les pages 3 et 4 : c'est UNE ligne du document.
CLERMONT = [{"n": 7, "page": 3, "colonne": "prepa", "libelle": "BCE (campus Clermont)", "nombre": 40, "annexe": 2,
             "debut_programme": 2, "sortie_programme": 5, "campus": "Clermont-Ferrand"},
            {"n": 7, "page": 3, "colonne": "ast_1re_annee", "libelle": "Concours propre AST 1", "nombre": 40, "annexe": 2,
             "debut_programme": 2, "sortie_programme": 5},
            {"n": 7, "page": 4, "colonne": "ast_1re_annee", "libelle": "Admissions internationales", "nombre": 10,
             "annexe": 2, "debut_programme": 2, "sortie_programme": 5},
            {"n": 7, "page": 3, "colonne": "ast_2e_annee", "libelle": "Concours propre AST 2", "nombre": 400, "annexe": 2,
             "debut_programme": 2, "sortie_programme": 5},
            {"n": 7, "page": 4, "colonne": "ast_2e_annee", "libelle": "Admissions internationales", "nombre": 190,
             "annexe": 2, "debut_programme": 2, "sortie_programme": 5}]


def test_b765_une_ligne_du_document_sur_deux_pages_est_dite_une_fois(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = R.ligne_places(CLERMONT, porte_fiche="L3")
    assert "Ligne de la page" not in t and "lignes" not in t, t
    for n in ("BCE (campus Clermont) : 40 places", "Concours propre AST 1 : 40 places", "190 places", "400 places"):
        assert t.count(n) == 1, (n, t)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "ligne_par_page")           # l'ancien compte par (page, n)
    assert "Ligne de la page 3" in R.ligne_places(CLERMONT, porte_fiche="L3")


def test_b765_deux_lignes_dont_une_sur_deux_pages(monkeypatch):
    """Une ligne à cheval reste UNE ligne quand le document donne aussi le programme sur une autre ligne."""
    autre = {"n": 9, "page": 5, "colonne": "principale", "libelle": "Concours propre", "nombre": 12, "annexe": 2,
             "debut_programme": 2, "sortie_programme": 5}
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = R.ligne_places(CLERMONT + [autre], porte_fiche="L3")
    assert "sur 2 lignes" in t and "Ligne des pages 3 et 4 : " in t and "Ligne de la page 5 : " in t, t
    assert t.count("190 places") == 1 and t.count("12 places") == 1, t
