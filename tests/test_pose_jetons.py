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


def test_p1_jeton_d_une_autre_forme_rejette_la_sortie():
    r = pj.controler(ENTREE, SORTIE.replace("[[psup:39214#Places]]", "[[psup:39214|Places]]"), VALEURS, IDS)
    assert not r["ok"] and "autre forme" in r["motif"]


def test_p1_jetons_accoles_rejettent_la_sortie():
    sortie = SORTIE.replace("[[psup:39214#Places]], et une proposition à [[psup:39214#Taux d'accès]]",
                            "[[psup:39214#Places]][[psup:39214#Taux d'accès]]")
    assert pj.controler(ENTREE, sortie, VALEURS, IDS)["motif"] == "jetons accolés"


@pytest.mark.parametrize("sortie, motif, garde", [
    (SORTIE.replace("psup:39213#Places", "psup:99999#Places"), "non rendu", "50 places"),
    (SORTIE.replace("[[psup:39214#Places]]", "[[psup:39214#Effectif]]"), "libelle_inconnu", "60 places"),
])
def test_p1_jeton_fautif_ecarte_seul_son_nombre_v8_reste(sortie, motif, garde):
    """Sonde du 29/10 : un seul jeton ambigu rejetait 17 jetons justes. Le jeton fautif est écarté seul ; le nombre de la
    v8 reste à sa place, sous le vérificateur d'aujourd'hui."""
    r = pj.appliquer(ENTREE, sortie, VALEURS, IDS)
    assert r["ok"] and not r["repli"] and motif in r["motif"] and garde in r["texte"]
    assert len(r["paires"]) == 3


def test_p2_plus_de_garde_son_sens_et_concorde():
    """Sonde du 29/10, V-INF-03.0 : « plus de 8 sur 10 » pour 87 % est juste."""
    r = pj.appliquer("La Salle [[psup:39214]] : plus de 4 sur 10 des candidats.",
                     "La Salle [[psup:39214]] : [[psup:39214#Taux d'accès~]] des candidats.", VALEURS, IDS)
    # B298 : concordant derrière « plus de », la phrase v8 est gardée (le code y écrirait 44 %, faux après « plus de »)
    assert r["paires"][0]["concorde"] and r["texte"] == "La Salle [[psup:39214]] : plus de 4 sur 10 des candidats."
    r = pj.controler("La Salle [[psup:39214]] : plus de 1 sur 2 des candidats.",
                     "La Salle [[psup:39214]] : [[psup:39214#Taux d'accès~]] des candidats.", VALEURS, IDS)
    assert not r["paires"][0]["concorde"]                  # 44 % n'est pas « plus de 1 sur 2 »


def test_p2_fraction_coupee_par_le_modele_lue_entiere():
    """Sonde du 29/10, V-INF-10.0 : « 3 candidats sur [[...]] » ; la valeur dite est 3 sur 4, pas 4."""
    r = pj.appliquer("Saint-Charles [[psup:39214]] : en 2024, 2 candidats sur 5 ont reçu une proposition.",
                     "Saint-Charles [[psup:39214]] : en 2024, 2 candidats sur [[psup:39214#Taux d'accès@2024~]] ont "
                     "reçu une proposition.", VALEURS, IDS)
    (p,) = r["paires"]
    assert p["ecrit"] == "2 candidats sur 5" and p["dit"] == 40 and p["concorde"]
    assert "sur [[" not in r["texte"]


def test_p3_libelle_complet_quand_deux_notions_partagent_le_nom_court():
    v = VALEURS + [{"valeur": 30.0, "unite": "pct", "id": SC, "cle": "acces_terminales_generale@2025",
                    "source_id": "s", "libelle": "Accès des terminales (générale)"},
                   {"valeur": 12.0, "unite": "pct", "id": SC, "cle": "acces_terminales_techno@2025",
                    "source_id": "s", "libelle": "Accès des terminales (technologique)"}]
    lignes = pj.liste_valeurs(v).splitlines()
    assert f"{SC} | Accès des terminales (générale) | 2025 | 30 %" in lignes
    assert f"{SC} | Taux d'accès | 2025 | 44 %" in lignes                 # sans collision : le nom court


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
    assert r["ok"] and r["texte"] == "Saint-Charles [[psup:39214]] : près de 44 % des candidats."


def test_p1_zone_du_modele_plus_large_que_le_nombre_texte_de_l_entree_garde():
    """Sonde du 29/10 : le modèle remplace « 540 candidats » ou « taux d'accès 51 % » en bloc. La zone contient un seul
    nombre : seul ce nombre est remplacé, dans l'entrée, et les mots de la zone restent."""
    entree = "Montperrin [[psup:39213]] : 50 places, et un taux d'accès de 47 % en 2025."
    sortie = "Montperrin [[psup:39213]] : [[psup:39213#Places]], et un [[psup:39213#Taux d'accès]]."
    r = pj.appliquer(entree, sortie, VALEURS, IDS)
    assert r["ok"] and [p["ecrit"] for p in r["paires"]] == ["50 places", "47 %"]
    assert r["texte"] == ("Montperrin [[psup:39213]] : [[psup:39213#Places]], et un taux d'accès de "
                          "[[psup:39213#Taux d'accès]] en 2025.")


def test_p1_deux_jetons_separes_d_un_espace_ne_deplacent_aucun_mot():
    """Le cas qui rougissait avec une capture large : chaque zone a un seul nombre, et le texte servi reste l'entrée."""
    sortie = SORTIE.replace("[[psup:39214#Places]], et une proposition à [[psup:39214#Taux d'accès]]",
                            "[[psup:39214#Places]] [[psup:39214#Taux d'accès]]")
    r = pj.appliquer(ENTREE, sortie, VALEURS, IDS)
    assert r["ok"] and all(p["concorde"] for p in r["paires"])
    rendu = ch.rendre(r["texte"], VALEURS, IDS, PAR_ID)[0]
    assert "Saint-Charles [[psup:39214]] : 60 places, et une proposition à 44 % des candidats." in rendu


def test_p1_zone_a_deux_nombres_rejetee():
    entree = "Saint-Charles [[psup:39214]] : 60 places et 44 % des candidats."
    sortie = "Saint-Charles [[psup:39214]] : [[psup:39214#Places]] des candidats."
    r = pj.appliquer(entree, sortie, VALEURS, IDS)
    assert r["ok"] and "2 nombres" in r["motif"] and r["texte"] == entree      # écarté seul, la v8 reste


def test_p1_zone_qui_avale_un_marqueur_rejetee():
    entree = "Les deux autres [[psup:39214]] [[psup:39213]] : 44 % et 47 %."
    sortie = "Les deux autres [[psup:39214#Places]] [[psup:39213]] : [[psup:39214#Taux d'accès]] et [[psup:39213#Taux d'accès]]."
    assert not pj.controler(entree, sortie, VALEURS, IDS)["ok"]


def test_p2_plus_de_laisse_hors_du_jeton_lu_dans_l_entree():
    r = pj.appliquer("La Salle [[psup:39214]] : 44 % (plus de 4 sur 10).",
                     "La Salle [[psup:39214]] : [[psup:39214#Taux d'accès]] (plus de [[psup:39214#Taux d'accès~]]).",
                     VALEURS, IDS)
    assert all(p["concorde"] for p in r["paires"])


@pytest.mark.parametrize("ecrit, concorde", [("un peu moins d'2 sur 5", False), ("un peu plus d'2 sur 5", True),
                                             ("un peu moins de 1 sur 2", True)])
def test_p2_modificateur_avec_elision(ecrit, concorde):
    """Sonde du 29/10, V-INF-03.0 : « un peu moins d'1 sur 2 » pour 44 % est juste ; 44 % n'est pas « moins de 2 sur 5 »."""
    e = f"Saint-Charles [[psup:39214]] : {ecrit} des candidats."
    sortie = e.replace(ecrit.split("d'")[-1].split("de ")[-1], "[[psup:39214#Taux d'accès~]]")
    r = pj.controler(e, sortie, VALEURS, IDS)
    assert r["ok"] and r["paires"][0]["concorde"] is concorde



def test_b297_discordant_derriere_un_modificateur_phrase_entiere():
    """Éclaireur du 29/10, V-INF-11.0 : « Près d'1 candidat sur 2 » pour 44 %. Jamais « Près d'(chiffre ...) »."""
    r = pj.appliquer("- Saint-Charles [[psup:39214]] : 60 places. Près d'1 candidat sur 2 a reçu une proposition.",
                     "- Saint-Charles [[psup:39214]] : 60 places. Près d'[[psup:39214#Taux d'accès~]] a reçu une "
                     "proposition.", VALEURS, IDS)
    assert not r["paires"][0]["concorde"]
    assert r["texte"].endswith(f"60 places. Une part des candidats {ch.FICHE} a reçu une proposition.")
    assert "Près d" not in r["texte"]


def test_b298_elision_jamais_devant_une_valeur_du_code():
    """Éclaireur du 29/10 : « plus d'56 % ». Concordant derrière « un peu moins d' », la v8 reste."""
    e = "Montperrin [[psup:39213]] : un peu moins d'1 sur 2 des candidats."
    r = pj.appliquer(e, e.replace("1 sur 2", "[[psup:39213#Taux d'accès~]]"), VALEURS, IDS)
    assert r["paires"][0]["concorde"] and r["paires"][0].get("garde_v8") and r["texte"] == e


def test_b298_falsification_modificateur_garde(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "modificateur_garde")
    e = "Montperrin [[psup:39213]] : un peu moins d'1 sur 2 des candidats."
    r = pj.appliquer(e, e.replace("1 sur 2", "[[psup:39213#Taux d'accès~]]"), VALEURS, IDS)
    assert "d'[[psup:39213#" in r["texte"]                          # le défaut « plus d'56 % » revient


B303_ENTREE = "Saint-Charles [[psup:39214]] : une proposition à 6 candidats sur 10 (62 %)."
B303_SORTIE = ("Saint-Charles [[psup:39214]] : une proposition à [[psup:39214#Taux d'accès~]] "
               "([[psup:39214#Taux d'accès]]).")


def test_b303_nombre_discordant_entre_parentheses_jamais_double_parenthese():
    """Éclaireur 2 du 29/10, V-INF-06.0 : « (62 %) » pour 51 % devenait « ((chiffre à vérifier ...)) »."""
    r = pj.appliquer(B303_ENTREE, B303_SORTIE, VALEURS, IDS)
    assert not any(p["concorde"] for p in r["paires"])
    assert "((" not in r["texte"] and "))" not in r["texte"] and ch.FICHE in r["texte"]


def test_b303_falsification_parenthese_doublee(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "parenthese_doublee")
    assert "((" in pj.appliquer(B303_ENTREE, B303_SORTIE, VALEURS, IDS)["texte"]
