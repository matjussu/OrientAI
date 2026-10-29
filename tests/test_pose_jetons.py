"""Voie (b) : l'appel qui pose les jetons sur une rédaction v8, et les contrôles du code (`src/v2/pose_jetons.py`,
`docs/chiffres/CONCEPTION-voie-b.md`, décision de Matteo 13790).

Garanties, chacune avec son levier (`ORIENTIA_SABOTAGE_V2`, règle 9) :
- P1, mot pour mot : une sortie qui change, ajoute ou retire un mot est rejetée, et la réponse v8 est servie telle
  quelle (levier `mot_pour_mot_ignore`) ; le texte servi est construit depuis l'entrée, jamais depuis la sortie ;
- P2, concordance : un jeton dont le nombre remplacé ne dit pas sa valeur ne sert jamais de nombre ; il devient « chiffre
  à vérifier sur sa fiche officielle ». Témoin : Saint-Charles (44 %) écrit avec le 47 % d'Aix, la paire fausse des
  bancs (levier `concordance_ignoree`) ;
- P3, l'appel est agnostique du modèle : le modèle et ses réglages passent tels quels au SDK.
Valeurs réelles reprises de `tests/test_chiffres_designes.py`. Aucun appel d'API.
"""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from src.v2 import chiffres as ch
from src.v2 import pose_jetons as pj
from tests.test_chiffres_designes import AIX, IDS, PAR_ID, SC, VALEURS


@pytest.fixture(autouse=True)
def propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)


ENTREE = ("**Licences d'informatique**\n"
          "- Saint-Charles [[psup:39214]] : 60 places, et une proposition à 44 % des candidats.\n"
          "- Montperrin [[psup:39213]] : 50 places ; environ 2 900 candidats ont postulé.")
SORTIE = ("**Licences d'informatique**\n"
          "- Saint-Charles [[psup:39214]] : [[psup:39214#Places]], et une proposition à [[psup:39214#Taux d'accès]] des "
          "candidats.\n"
          "- Montperrin [[psup:39213]] : [[psup:39213#Places]] ; [[psup:39213#Candidats ayant postulé]] candidats ont "
          "postulé.")


# ─────────────────────────── P1 : mot pour mot ───────────────────────────

def test_p1_sortie_fidele_acceptee_et_rendue_par_le_code():
    r = pj.appliquer(ENTREE, SORTIE, VALEURS, IDS)
    assert r["ok"] and not r["repli"] and all(p["concorde"] for p in r["paires"])
    assert [p["ecrit"] for p in r["paires"]] == ["60 places", "44 %", "50 places", "environ 2 900"]
    rendu = ch.rendre(r["texte"], VALEURS, IDS, PAR_ID)[0]
    assert "60 places" in rendu and "44 %" in rendu and "environ 2 900 candidats ont postulé" in rendu
    assert "[[psup:39214#" not in rendu


@pytest.mark.parametrize("sortie", [
    SORTIE.replace("une proposition", "une réponse positive"),          # mot changé
    SORTIE.replace(" des candidats", " des candidats, ce qui est peu"),   # fait ajouté
    SORTIE.replace("**Licences d'informatique**\n", ""),                  # ligne retirée
])
def test_p1_texte_change_rejete_et_v8_servie(sortie):
    r = pj.appliquer(ENTREE, sortie, VALEURS, IDS)
    assert not r["ok"] and r["repli"] and r["texte"] == ENTREE


def test_p1_falsification_mot_pour_mot_ignore(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "mot_pour_mot_ignore")
    assert pj.controler(ENTREE, SORTIE.replace("une proposition", "une réponse positive"), VALEURS, IDS)["ok"]


def test_p1_mise_en_page_de_la_sortie_jamais_servie():
    """La sortie a perdu un retour à la ligne : acceptée (un blanc vaut un blanc), mais le texte servi garde celui de
    l'entrée."""
    r = pj.appliquer(ENTREE, SORTIE.replace("**\n- Saint", "** - Saint"), VALEURS, IDS)
    assert r["ok"] and r["texte"].startswith("**Licences d'informatique**\n- Saint-Charles [[psup:39214]] : "
                                             "[[psup:39214#Places]]")


@pytest.mark.parametrize("sortie, motif", [
    (SORTIE.replace("[[psup:39214#Places]]", "[[psup:39214|Places]]"), "autre forme"),
    (SORTIE.replace("psup:39213#Places", "psup:99999#Places"), "non rendu"),
    (SORTIE.replace("[[psup:39214#Places]]", "[[psup:39214#Effectif]]"), "libelle_inconnu"),
    (SORTIE.replace("[[psup:39214#Places]], et une proposition à", "[[psup:39214#Places]]"), "texte changé"),
    (SORTIE.replace("[[psup:39214#Places]], et une proposition à [[psup:39214#Taux d'accès]]",
                    "[[psup:39214#Places]][[psup:39214#Taux d'accès]]"), "accolés"),
])
def test_p1_jeton_mal_forme_ou_capture_impossible_rejete(sortie, motif):
    r = pj.controler(ENTREE, sortie, VALEURS, IDS)
    assert not r["ok"] and motif.split()[0] in r["motif"]


def test_p1_capture_trop_large_rejetee():
    entree = "Saint-Charles [[psup:39214]] : une proposition à 44 % des candidats, ce qui est dans la moyenne basse."
    sortie = "Saint-Charles [[psup:39214]] : une proposition à [[psup:39214#Taux d'accès]]."
    r = pj.controler(entree, sortie, VALEURS, IDS)
    assert not r["ok"] and r["motif"] == "texte changé"


def test_p1_environ_laisse_hors_du_jeton_jamais_ecrit_deux_fois():
    entree = "Montperrin [[psup:39213]] : environ 2 900 candidats."
    sortie = "Montperrin [[psup:39213]] : environ [[psup:39213#Candidats ayant postulé]] candidats."
    r = pj.appliquer(entree, sortie, VALEURS, IDS)
    assert r["ok"] and r["texte"] == "Montperrin [[psup:39213]] : [[psup:39213#Candidats ayant postulé]] candidats."
    assert "environ environ" not in ch.rendre(r["texte"], VALEURS, IDS, PAR_ID)[0]


def test_p1_aucun_jeton_texte_identique_garde():
    r = pj.appliquer("Aucun chiffre ici.", "Aucun chiffre ici.", VALEURS, IDS)
    assert r["ok"] and not r["repli"] and r["texte"] == "Aucun chiffre ici."


# ─────────────────────────── P2 : concordance ───────────────────────────

SC_FAUX = "Saint-Charles [[psup:39214]] a fait une proposition à 47 % des candidats."
SC_FAUX_JETON = "Saint-Charles [[psup:39214]] a fait une proposition à [[psup:39214#Taux d'accès]] des candidats."


def test_p2_saint_charles_avec_le_47_d_aix_jamais_servi():
    r = pj.appliquer(SC_FAUX, SC_FAUX_JETON, VALEURS, IDS)
    (p,) = r["paires"]
    assert r["ok"] and not p["concorde"] and p["dit"] == 47 and p["valeur"] == 44
    assert ch.FICHE in r["texte"] and "47" not in r["texte"] and "[[psup:39214#" not in r["texte"]


def test_p2_falsification_concordance_ignoree(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "concordance_ignoree")
    r = pj.appliquer(SC_FAUX, SC_FAUX_JETON, VALEURS, IDS)
    assert r["paires"][0]["concorde"] and ch.FICHE not in r["texte"]


@pytest.mark.parametrize("ecrit, jeton, concorde", [
    ("2 sur 5", "[[psup:39214#Taux d'accès@2024~]]", True),      # 40 %, fraction exacte
    ("1 sur 2", "[[psup:39213#Taux d'accès~]]", False),          # 47 % : 3 points, au-delà de 2,5
    ("44 %", "[[psup:39214#Taux d'accès]]", True),
    ("45 %", "[[psup:39214#Taux d'accès]]", False),               # pourcentage à l'unité
    ("environ 2 900", "[[psup:39213#Candidats ayant postulé]]", True),
    ("2 700", "[[psup:39213#Candidats ayant postulé]]", False),
    ("178 €", "[[psup:39214#Droits d'inscription annuels]]", True),
    ("environ 2 300 €", "[[psup:39214#Insertion, salaire net mensuel médian à 12 mois]]", True),
])
def test_p2_tolerance_de_l_arrondi(ecrit, jeton, concorde):
    entree = f"Saint-Charles [[psup:39214]] et Montperrin [[psup:39213]] : {ecrit}, à retenir."
    sortie = f"Saint-Charles [[psup:39214]] et Montperrin [[psup:39213]] : {jeton}, à retenir."
    r = pj.controler(entree, sortie, VALEURS, IDS)
    assert r["ok"], r["motif"]
    assert r["paires"][0]["concorde"] is concorde


def test_p2_fraction_sur_une_valeur_qui_n_est_pas_un_pourcentage():
    r = pj.controler("Montperrin [[psup:39213]] : 1 sur 2 places.", "Montperrin [[psup:39213]] : [[psup:39213#Places]] "
                     "places.", VALEURS, IDS)
    assert r["ok"] and not r["paires"][0]["concorde"]


# ─────────────────────────── P3 : l'appel, agnostique du modèle ───────────────────────────

class Client:
    def __init__(self, sortie):
        self.recu, self.sortie = None, sortie
        self.chat = self

    def complete(self, **kw):
        self.recu = kw
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=self.sortie))])


@pytest.mark.parametrize("modele, reglages", [("glm-5.3", {"reasoning_effort": "low", "max_tokens": 4000}),
                                              ("mistral-small-3.2-24b-instruct-2506", {"max_tokens": 4000})])
def test_p3_modele_et_reglages_passes_tels_quels(modele, reglages):
    c = Client(f"  {SORTIE}\n")
    r = pj.poser(c, modele, ENTREE, VALEURS, timeout_ms=20_000, **reglages)
    assert c.recu["model"] == modele and c.recu["timeout_ms"] == 20_000
    assert {k: c.recu[k] for k in reglages} == reglages
    assert r["sortie"] == SORTIE and isinstance(r["secondes"], float)
    systeme, demande = c.recu["messages"]
    assert systeme["content"] == pj.CONSIGNE and ENTREE in demande["content"]


def test_p3_liste_des_valeurs_formations_seules_sans_doublon():
    lignes = pj.liste_valeurs(VALEURS + VALEURS).splitlines()
    assert len(lignes) == len(set(lignes))
    assert f"{SC} | Taux d'accès | 2025 | 44 %" in lignes and f"{SC} | Taux d'accès | 2024 | 40 %" in lignes
    assert f"{AIX} | Candidats ayant postulé | 2025 | environ 2 900" in lignes
    assert not any(x.startswith("s-") for x in lignes)                 # chiffre national : jamais un jeton de formation
    assert f"{SC} | Insertion, salaire net mensuel médian à 12 mois | - | environ 2 300 €" in lignes


def test_p1_pres_de_garde_son_sens():
    """« près de » n'est retiré que s'il s'agit d'« environ » que le code écrira lui-même."""
    r = pj.appliquer("Saint-Charles [[psup:39214]] : près de 44 % des candidats.",
                     "Saint-Charles [[psup:39214]] : près de [[psup:39214#Taux d'accès]] des candidats.", VALEURS, IDS)
    assert r["ok"] and r["texte"] == "Saint-Charles [[psup:39214]] : près de [[psup:39214#Taux d'accès]] des candidats."
