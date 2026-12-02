"""Fiches justes (ordre 2026-11-24-0720), sans base : B654 (fiche de concours avec ses valeurs et sa portée, fiche comptée
dans l'étape) et B589a (jointure insensible à la ponctuation). Chaque garantie a son levier (`ORIENTIA_SABOTAGE_V2`).

Les lignes de places sont recopiées de la base servie 6c6761484548 (relevé du 24/11, valeurs `ecole_places_2026`,
programmes n = 1, 2, 6 de `concours:bce` et n = 20 de `concours:ecricome_prepa`) : la forme est celle de la base, pas une
forme imaginée. Les tests sur la base entière sont dans `tests/test_ecoles_moteur.py` (sautés sans `V3B_BASE_TRAVAIL`).
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from src.v2 import ecoles as E
from src.v2 import pipeline as P


def _lignes(*xs):
    return json.dumps([{"n": x[0], "page": 5, "colonne": x[3] if len(x) > 3 else "prepa", "libelle": x[1], "nombre": x[2],
                        "annexe": 2, "debut_programme": 3, "sortie_programme": 5} for x in xs], ensure_ascii=False)


BCE = {"nom": "BCE", "nature": "concours_commun", "places": 1070, "portes": 3, "non_comptees": [],
       "phrase": "Les candidats sont invités à se reporter aux communications des banques d'épreuves.",
       "source": "document du ministère des places 2026",
       "ecoles": [{"ecole_programme": "Audencia Business School Nantes (programme grande école)", "n": 1, "places": 525},
                  {"ecole_programme": "Brest Business School (BBS) (programme grande école)", "n": 2, "places": 20},
                  {"ecole_programme": "emlyon Business School (programme grande école)", "n": 6, "places": 525}]}
ECRICOME = {"nom": "Ecricome Prépa", "nature": "concours_commun", "places": 120, "portes": 1,
            "non_comptees": [{"libelle": "ECRICOME Littéraires", "n": 20, "nombre": 15, "raison": "libellé"},
                             {"libelle": "Concours Ecricome", "n": 181, "nombre": 320, "raison": "libellé"}],
            "phrase": "Voir les banques.", "source": "document",
            "ecoles": [{"ecole_programme": "EM Strasbourg (programme grande école)", "n": 20, "places": 120}]}
# Tremplin partage ses numéros de ligne avec Ecricome Prépa (base servie, n = 20 à 24) ; son total est fait des lignes
# d'admission sur titres (180 pour EM Strasbourg). Relecture R1 du 24/11, bloquant.
TREMPLIN = {"nom": "Ecricome Tremplin Bac+2 et Tremplin Bac+3", "nature": "concours_commun", "places": 180, "portes": 1,
            "non_comptees": [], "phrase": "Voir les banques.", "source": "document",
            "ecoles": [{"ecole_programme": "EM Strasbourg (programme grande école)", "n": 20, "places": 180}]}
SESAME = {"nom": "Sésame", "nature": "concours_commun", "places": 290, "portes": 1, "non_comptees": [],
          "phrase": "Voir les banques.", "source": "document",
          "ecoles": [{"ecole_programme": "ESSEC (bachelor)", "n": 40, "places": 290}]}


def outils():
    val = {
        "univ:audencia1": {"ecole_places_2026": (None, _lignes((1, "BCE", 525), (1, "Littéraires", 90)))},
        "univ:audencia2": {"ecole_places_2026": (None, _lignes((1, "BCE", 525), (1, "Littéraires", 90)))},  # même ligne
        "univ:brest": {"ecole_places_2026": (None, _lignes((2, "BCE", 20)))},
        "univ:emlyon": {"ecole_places_2026": (None, _lignes((6, "BCE, ECG+ECT", 525), (6, "Littéraires", 40)))},
        "univ:strasbourg": {"ecole_places_2026": (None, _lignes((20, "ECRICOME PREPA", 120),
                                                                (20, "ECRICOME Littéraires", 15),
                                                                (20, "ECRICOME TREMPLIN", 180, "ast_2e_annee")))},
    }
    return SimpleNamespace(ecole_val=val, concours={"concours:bce": BCE, "concours:ecricome_prepa": ECRICOME,
                                                    "concours:sesame": SESAME, "concours:ecricome_tremplin": TREMPLIN},
                           concours_alias={"concours:bce": ["bce", "concours bce"],
                                           "concours:ecricome_tremplin": ["tremplin", "concours tremplin"]},
                           places_source={"id": "mesr_places_concours_2026"})


@pytest.fixture(autouse=True)
def sans_levier(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)


# ─────────────────────────── B654 : portée et valeurs ───────────────────────────

def test_portee_bce_dit_les_litteraires_et_la_ligne_precisee():
    r = E.lire_concours(outils(), "concours:bce")
    lignes = r.texte.split("\n")
    portee = lignes[3]          # [fiche], nom, places, PUIS la portée
    assert portee.startswith("Ce total compte les lignes « BCE » du document des places 2026.")
    assert ("Pour 2 de ces programmes, le même document donne à part des places « Littéraires » : 130 en tout "
            "(Audencia Business School Nantes (programme grande école) : 90 ; emlyon Business School (programme grande "
            "école) : 40), non comprises dans ce total. Le document ne dit pas à quelle ligne, « BCE » ou « Littéraires », "
            "se rattache une prépa B/L.") in portee
    assert portee.endswith("Le document ne répartit les places d'aucune ligne comptée entre les voies de prépa (ECG, ECT, "
                           "B/L...) ; une seule ligne comptée dit à quelles voies elle s'adresse : emlyon Business School "
                           "(programme grande école), « BCE, ECG+ECT ».")
    assert "toutes voies" not in r.texte


def test_ligne_portee_par_deux_fiches_comptee_une_fois():
    r = E.lire_concours(outils(), "concours:bce")
    assert "130 en tout" in r.texte and "220 en tout" not in r.texte


def test_portee_ecricome_et_concours_sans_prepa():
    o = outils()
    assert "« Littéraires » : 15 en tout" in E.lire_concours(o, "concours:ecricome_prepa").texte
    assert "lignes « ECRICOME PREPA »" in E.lire_concours(o, "concours:ecricome_prepa").texte
    sesame = E.lire_concours(o, "concours:sesame")
    assert "Ce total compte" not in sesame.texte and "voie de prépa" not in sesame.texte


def test_chaque_nombre_ecrit_est_declare():
    r = E.lire_concours(outils(), "concours:bce")
    declares = {v["valeur"] for v in r.valeurs}
    assert {1070.0, 525.0, 20.0, 130.0, 90.0, 40.0} <= declares
    assert all(v["unite"] == "places" and v["id"] == "concours:bce" and v["source_id"] == "mesr_places_concours_2026"
               and v["libelle"] for v in r.valeurs)


@pytest.mark.parametrize("levier,temoin", [
    ("concours_sans_valeurs", lambda r: r.valeurs != []),
    ("concours_sans_portee", lambda r: "Ce total compte les lignes" in r.texte),
])
def test_falsification_b654(monkeypatch, levier, temoin):
    assert temoin(E.lire_concours(outils(), "concours:bce"))
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", levier)
    assert not temoin(E.lire_concours(outils(), "concours:bce"))


def test_chercher_connaissance_recoit_valeurs_et_compte():
    r = P_resultat()
    r = E.apres_outil(outils(), "chercher_connaissance", SimpleNamespace(question="places en école après une B/L, BCE"), r)
    assert "[fiche concours:bce]" in r.texte and r.meta["concours_joints"] == ["concours:bce"]
    assert any(v["id"] == "concours:bce" for v in r.valeurs) and r.valeurs[0]["id"] == "corpus"


def P_resultat():
    from src.v2.outils import Resultat
    return Resultat(texte="Aucune section du corpus de procédures ne répond.", valeurs=[{"id": "corpus", "valeur": 1.0}],
                    meta={"sections": []})


def test_etape_dit_la_fiche_de_concours(monkeypatch):
    from src.v2.outils import Resultat
    r = E.apres_outil(outils(), "chercher_connaissance", SimpleNamespace(question="la BCE"), P_resultat())
    from src.v2 import phrases as ph   # B810 : textes de fin réécrits, règle de B654 et levier inchangés

    def fin(res):
        return ph.etape("chercher_connaissance", {"question": "la BCE"}, res, ph.Affichage()).fin
    assert fin(r) == "J'ai trouvé les règles du concours"
    deux = Resultat(texte="", meta={**r.meta, "sections": ["s1", "s2"]})   # deux extraits et la fiche jointe
    assert fin(deux) == "J'ai trouvé la règle officielle"
    sans = P_resultat()
    assert fin(sans) == "Rien d'officiel là-dessus, je te le dirai"
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "concours_non_compte")
    assert fin(r) == "Rien d'officiel là-dessus, je te le dirai"


# ─────────────────────────── B589a : ponctuation ───────────────────────────

def test_q07_tremplin_suivi_d_une_virgule(monkeypatch):
    q = "Admissions parallèles en école de commerce : concours AST, Tremplin, Passerelle, après BTS ou BUT"
    assert E.concours_nommes(outils(), q) == ["concours:ecricome_tremplin"]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "concours_ponctuation")
    assert E.concours_nommes(outils(), q) == []


def test_pas_de_jointure_sur_un_bout_de_mot():
    assert E.concours_nommes(outils(), "les abces du tremplinage") == []
    assert E.concours_nommes(outils(), "c'est quoi la BCE ?") == ["concours:bce"]


# ─────────────────────────── B571 : diplôme délivré par une autre école ───────────────────────────
# Phrases recopiées de la base servie 6c6761484548 (valeurs `ecole_delivre_par`, relevé du 24/11).
HEC = ("Le diplôme est délivré par l'École polytechnique ; la formation a lieu à École des Hautes Études Commerciales de "
       "Paris.")
BESIGN = ("Le diplôme est délivré par L'École de design Nantes Atlantique ; la formation a lieu à Besign - The Sustainable "
          "Design School.")


def test_delivreur_lit_le_gabarit_et_met_l_article_en_minuscule():
    from src.v2 import rendu_v3b as R
    assert R.delivreur(HEC) == ("l'École polytechnique", "École des Hautes Études Commerciales de Paris")
    assert R.delivreur(BESIGN)[0] == "l'École de design Nantes Atlantique"
    assert R.delivreur(None) is None and R.delivreur("Le diplôme est délivré par X.") is None


def test_bloc_du_site_titre_et_delivre_par(monkeypatch):
    from src.api import fiche_ecole as F
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    d = F.delivre_par(HEC, "École des Hautes Études Commerciales de Paris")
    assert d == {"nom": "l'École polytechnique", "lieu": "École des Hautes Études Commerciales de Paris"}
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "ecole_delivre_ignore")
    assert F.delivre_par(HEC, "École des Hautes Études Commerciales de Paris") is None


def _o_hec():
    return SimpleNamespace(ecole_val={"univ:ebb1200083c": {"ecole_delivre_par": (None, HEC)}, "univ:autre": {}},
                           par_id={"univ:ebb1200083c": {"intitule": "École des Hautes Études Commerciales de Paris : Master "
                                                        "of Science and Technology, entrée après un bac+3",
                                                        "etablissement": "École des Hautes Études Commerciales de Paris",
                                                        "commune": "Jouy-en-Josas"}})


def test_marque_delivre_dans_les_listes_de_claire(monkeypatch):
    o = _o_hec()
    assert E.marque_delivre(o, "univ:ebb1200083c") == "diplôme délivré par l'École polytechnique"
    assert E.marque_delivre(o, "univ:autre") is None
    assert "(diplôme délivré par l'École polytechnique) | École des Hautes" in E._ligne(o, "univ:ebb1200083c")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "delivre_hors_titre")
    assert E.marque_delivre(o, "univ:ebb1200083c") is None
    assert "délivré" not in E._ligne(o, "univ:ebb1200083c")


# ─────────────────────────── B570 : même diplôme, plusieurs fiches ───────────────────────────
# Valeurs recopiées de la base servie 6c6761484548 (S-07, Troyes ; relevé du 24/11).
def _o_troyes():
    return SimpleNamespace(
        ecole_val={"univ:e15ab80c1f1": {"ecole_rncp": (None, "RNCP36682"), "ecole_entree": (
                       None, "On y entre après une prépa ou un bac+2, pour 3 ans ; on en sort à bac+5.")},
                   "univ:ed326d6f471": {"ecole_rncp": (None, "RNCP36682"), "ecole_entree": (
                       None, "On y entre après un bac+3, pour 2 ans ; on en sort à bac+5.")},
                   "psup:18079": {"ecole_rncp": (None, "RNCP40727"), "ecole_entree": (
                       None, "On y entre après le bac, pour 3 ans ; on en sort à bac+3.")},
                   "psup_app:52974": {"ecole_rncp": (None, "RNCP40727"), "ecole_entree": (
                       None, "On y entre après le bac, pour 3 ans ; on en sort à bac+3.")}},
        par_id={"univ:e15ab80c1f1": {"etablissement": "South Champagne Business School - Y SCHOOLS TROYES"},
                "univ:ed326d6f471": {"etablissement": "École Supérieure de Tourisme - Y SCHOOLS TROYES"},
                "psup:18079": {"etablissement": "Brest Business School"},
                "psup_app:52974": {"etablissement": "Brest Business School"}})


def test_s07_meme_diplome_dit_avec_entree_et_ecole(monkeypatch):
    note = E.note_meme_diplome(_o_troyes(), ["univ:e15ab80c1f1", "psup:13420", "univ:ed326d6f471"])
    assert note == ("Même diplôme, plusieurs fiches de cette liste : [univ:e15ab80c1f1] entrée après une prépa ou un "
                    "bac+2, 3 ans, lieu de la formation : South Champagne Business School - Y SCHOOLS TROYES ; "
                    "[univ:ed326d6f471] entrée après un bac+3, 2 ans, lieu de la formation : École Supérieure de Tourisme - "
                    "Y SCHOOLS TROYES. Ce sont des entrées ou des lieux "
                    "d'un même diplôme, pas des diplômes différents ; le prix publié peut différer d'une entrée ou d'un lieu à "
                    "l'autre.")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "meme_diplome_muet")
    assert E.note_meme_diplome(_o_troyes(), ["univ:e15ab80c1f1", "univ:ed326d6f471"]) is None


def test_rien_quand_rien_ne_distingue_ou_une_seule_fiche():
    o = _o_troyes()
    assert E.note_meme_diplome(o, ["psup:18079", "psup_app:52974"]) is None      # Brest : même entrée, même école
    assert E.note_meme_diplome(o, ["univ:e15ab80c1f1"]) is None


# ─────────────────────────── B572a : titre du gabarit vide de Parcoursup ───────────────────────────
def test_formation_bac_plus_3_prend_le_libelle_du_type(monkeypatch):
    from src.v2.outils import intitule_lisible
    isen = {"intitule": "Formation Bac + 3", "type_libelle": "Bachelor d'une école d'ingénieurs, recrutement post-bac (bac + 3)"}
    assert intitule_lisible(isen) == "Bachelor d'une école d'ingénieurs, entrée après le bac, diplôme de niveau bac + 3"
    precis = {"intitule": "Formation des écoles de commerce et de management Bac + 4 - International",
              "type_libelle": "École de commerce, recrutement post-bac"}
    assert intitule_lisible(precis) == precis["intitule"]                  # un intitulé plus précis reste
    assert intitule_lisible({"intitule": "Formation Bac + 3", "type_libelle": None}) == "Formation Bac + 3"
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "intitule_gabarit_vide")
    assert intitule_lisible(isen) == "Formation Bac + 3"


# ─────────────────────────── B572, Q2 (a) : le coût de la base dans la vue courte ───────────────────────────
def _v(statut="disponible", rattachement="onisep_uai_intitule"):
    return {"statut": statut, "rattachement": rattachement}


def test_prix_prive_court(monkeypatch):
    from src.v2.outils import prix_prive_court
    # psup:30821 (ISEN Toulon), champs relevés sur la base servie le 24/11.
    isen = {"cout": _v(), "cout.scolarite_total_eur": _v(), "cout.texte_source": _v(), "cout.gratuit_en_apprentissage": _v(),
            "taux_acces@2025": _v()}
    assert prix_prive_court({"statut": "Privé"}, isen) == {"cout.scolarite_total_eur", "cout.texte_source"}
    voisin = {k: _v(rattachement="onisep_uai_famille") for k in isen}
    assert prix_prive_court({"statut": "Privé"}, voisin) == set()        # R3 : jamais le coût d'une autre formation
    assert prix_prive_court({"statut": "Public"}, isen) == set()                     # Q2 (a) : fiches privées seulement
    assert prix_prive_court({"statut": "Privé"}, {"cout.texte_source": _v()}) == set()   # aucun montant chiffré
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "prix_prive_cache")
    assert prix_prive_court({"statut": "Privé"}, isen) == set()


# ─────────────────────────── Q3 (A) : renvoi vers la couche 1, une fois par tour ───────────────────────────
def _o_couche1():
    return SimpleNamespace(
        ecole_val={"a": {"ecole_cle": (None, "x"), "ecole_rncp_type": (None, "Diplôme visé"), "ecole_prix": (11000, "t")},
                   "b": {"ecole_cle": (None, "y"), "ecole_rncp_type": (None, "Diplôme visé grade de licence")},
                   "c": {"ecole_cle": (None, "z"), "ecole_rncp_type": (None, "Diplôme conférant le grade de Master"),
                         "ecole_prix": (None, "entre 26 000 et 38 400 euros")}},
        concours={"concours:bce": BCE, "concours:sesame": SESAME}, concours_alias={})


def test_renvoi_une_fois_par_tour_en_t3_ou_t5(monkeypatch):
    from src.v2.pipeline import EtatConversation
    o, etat = _o_couche1(), EtatConversation()
    etat.messages_eleve.append("c'est quoi un bachelor ?")
    r1 = E.apres_outil(o, "chercher_connaissance", SimpleNamespace(question="bachelor", theme="T5"), P_resultat(), etat)
    assert "Aussi en fiches" in r1.texte and "3 formations d'écoles privées" in r1.texte
    assert "(1 visées par l'État sans grade, 1 au grade de licence, 1 au grade de master)" in r1.texte
    assert "pour 2 d'entre elles, leur prix" in r1.texte and "BCE [concours:bce], Sésame [concours:sesame]" in r1.texte
    assert {v["valeur"] for v in r1.valeurs if v["id"] == "couche1"} == {3.0, 1.0, 2.0}
    r2 = E.apres_outil(o, "chercher_connaissance", SimpleNamespace(question="concours", theme="T3"), P_resultat(), etat)
    assert "Aussi en fiches" not in r2.texte                                   # même tour : une seule fois
    etat.messages_eleve.append("et après un BTS ?")
    r3 = E.apres_outil(o, "chercher_connaissance", SimpleNamespace(question="BTS", theme="T3"), P_resultat(), etat)
    assert "Aussi en fiches" in r3.texte                                       # tour suivant : de nouveau
    r4 = E.apres_outil(o, "chercher_connaissance", SimpleNamespace(question="calendrier", theme="T1"), P_resultat(),
                       EtatConversation())
    assert "Aussi en fiches" not in r4.texte                                   # autre thème : rien
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "renvoi_couche1_absent")
    r5 = E.apres_outil(o, "chercher_connaissance", SimpleNamespace(question="bachelor", theme="T5"), P_resultat(),
                       EtatConversation())
    assert "Aussi en fiches" not in r5.texte


def test_tremplin_sans_portee_de_prepa(monkeypatch):
    """Relecture R1 du 24/11, bloquant : la portée suit les lignes réellement comptées, pas le numéro de ligne partagé."""
    t = E.lire_concours(outils(), "concours:ecricome_tremplin").texte
    assert "Ce total compte" not in t and "Littéraires" not in t and "voie de prépa" not in t


def test_litteraires_pas_repetees_dans_cite_aussi():
    t = E.lire_concours(outils(), "concours:ecricome_prepa").texte
    assert t.count("« ECRICOME Littéraires »") == 0 and "« Littéraires » : 15 en tout" in t
    assert "« Concours Ecricome » (320 places" in t                    # une ligne non portée par la portée reste


def test_cout_voisin_retire(monkeypatch):
    from src.v2.outils import RAISON_COUT_VOISIN, sans_cout_voisin
    v = lambda **k: {"statut": "disponible", "rattachement": "onisep_uai_famille", "valeur": 1, **k}   # noqa: E731
    fiche = {"formation": {"id": "psup:31372"}, "valeurs": {"cout": v(valeur=3), "cout.scolarite_total_eur": v(valeur=2979),
                                                           "cout.texte_source": v(valeur="2979 euros en 2025"),
                                                           "taux_acces@2025": {"statut": "disponible", "valeur": 20}}}
    f = sans_cout_voisin(fiche)
    assert set(f["valeurs"]) == {"cout", "taux_acces@2025"}
    assert f["valeurs"]["cout"]["statut"] == "non_disponible" and f["valeurs"]["cout"]["raison"] == RAISON_COUT_VOISIN
    propre = {"formation": {"id": "x"}, "valeurs": {"cout.scolarite_total_eur": {**v(), "rattachement": "onisep_uai_intitule"}}}
    assert sans_cout_voisin(propre) is propre
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "cout_voisin_garde")
    assert sans_cout_voisin(fiche) is fiche


def test_cout_partage_par_des_fiches_indiscernables(monkeypatch):
    """R3 du 24/11 (Q2-06) : ISEN Marseille (psup:30821) et Toulon (psup:39031) partagent la seule ligne Onisep de l'UAI."""
    from src.v2.outils import prix_prive_court
    isen = {"cout.scolarite_total_eur": _v(), "cout.texte_source": _v()}
    assert prix_prive_court({"id": "psup:30821", "statut": "Privé"}, isen, {"psup:30821", "psup:39031"}) == set()
    assert prix_prive_court({"id": "psup:30821", "statut": "Privé"}, isen) != set()
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "cout_partage_garde")
    assert prix_prive_court({"id": "psup:30821", "statut": "Privé"}, isen, {"psup:30821"}) != set()


def test_cite_aussi_sans_ligne_d_une_autre_annexe(monkeypatch):
    """Contre-relecture R1 du 24/11 : « Concours Ecricome » (Rennes, annexe 3) hors de la fiche Ecricome Prépa (annexe 2)."""
    o = outils()
    o.ecole_val["univ:rennes"] = {"ecole_places_2026": (None, json.dumps([{"n": 181, "colonne": "principale", "libelle":
                                  "Concours Ecricome", "nombre": 320, "annexe": 3}]))}
    assert "Concours Ecricome" not in E.lire_concours(o, "concours:ecricome_prepa").texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "cite_autre_annexe")
    o2 = outils()
    o2.ecole_val["univ:rennes"] = o.ecole_val["univ:rennes"]
    assert "Concours Ecricome" in E.lire_concours(o2, "concours:ecricome_prepa").texte


def test_b699_cout_partage_retire_en_detail(monkeypatch):
    from src.v2.outils import RAISON_COUT_PARTAGE, sans_cout_voisin
    v = {"statut": "disponible", "rattachement": "onisep_uai_intitule", "valeur": 7500}
    fiche = {"formation": {"id": "psup:30821"}, "valeurs": {"cout": {**v, "valeur": 3}, "cout.scolarite_total_eur": v}}
    f = sans_cout_voisin(fiche, {"psup:30821", "psup:39031"})
    assert set(f["valeurs"]) == {"cout"} and f["valeurs"]["cout"]["raison"] == RAISON_COUT_PARTAGE
    assert sans_cout_voisin(fiche) is fiche
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "cout_partage_garde")
    assert sans_cout_voisin(fiche, {"psup:30821"}) is fiche


# ─────────────────────────── FJ-04 du banc ciblé : la règle de titre partout ───────────────────────────
def test_fj04_designation_et_nom_affiche_suivent_la_regle_de_titre(monkeypatch):
    """Banc ciblé du 24/11, FJ-04 : la réponse écrivait « Formation Bac + 3 et Formation Bac + 3 », la désignation
    (designation.nom_carte) et le nom du site (forme.nom_affiche) gardant l'intitulé brut. Lignes de la base servie."""
    from src.api import forme
    from src.v2 import designation as des
    isen = [{"id": i, "intitule": "Formation Bac + 3", "espace": "psup", "specialite": None,
             "type_libelle": "Bachelor d'une école d'ingénieurs, recrutement post-bac (bac + 3)"}
            for i in ("psup:30821", "psup:39031")]
    attendu = "Bachelor d'une école d'ingénieurs, entrée après le bac, diplôme de niveau bac + 3"
    t = des.retirer("Deux fiches : [[psup:30821]] et [[psup:39031]].", {f["id"]: des.nom_carte(f) for f in isen})
    assert t == f"Deux fiches : {attendu} et {attendu}."
    assert all(forme.nom_affiche(f) == des.nom_carte(f) == attendu for f in isen)
    autre = {"intitule": "BTS - Services - Tourisme", "espace": "psup", "specialite": None, "type_libelle": "BTS"}
    assert forme.nom_affiche(autre) == des.nom_carte(autre) == "BTS - Services - Tourisme"
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "intitule_gabarit_vide")
    assert "Formation Bac + 3 et Formation Bac + 3" in des.retirer(
        "Deux fiches : [[psup:30821]] et [[psup:39031]].", {f["id"]: des.nom_carte(f) for f in isen})
    assert forme.nom_affiche(isen[0]) == "Formation Bac + 3"


# ─────────────────────────── B711 : statut du lieu dans l'en-tête ───────────────────────────
# Ordre 2026-11-30-2035. psup:43298 (UTC, diplôme EDHEC) disait « Public » en tête, puis « 64 800 euros pour les 4 ans » :
# le statut est celui de l'établissement du lieu, pas de l'école qui délivre. 8 fiches portent `ecole_delivre_par` dans
# la base 9956b97769a3 (relevé du 30/11), 2 « Public » et 6 « Privé ». Le statut du délivreur n'est pas en base (B697).
def test_b711_statut_du_lieu_tu_quand_une_autre_ecole_delivre(monkeypatch):
    o = _o_hec()
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    assert E.statut_entete(o, "univ:ebb1200083c", "Privé") is None
    assert E.statut_entete(o, "univ:autre", "Privé") == "Privé"
    assert E.statut_entete(o, "univ:absente", "Public") == "Public"
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "statut_du_lieu_garde")
    assert E.statut_entete(o, "univ:ebb1200083c", "Privé") == "Privé"
