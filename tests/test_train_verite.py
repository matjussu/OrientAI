"""Train « vérité » (ordre 2026-11-30-2035) : témoins sur la base servie 9956b97769a3 (sautés sans base, hors git).

Chaque correctif a son levier (`ORIENTIA_SABOTAGE_V2`) qui remet le comportement d'avant ; le témoin rougit sous lui, et
a été rejoué sur 71c8bdff (git archive, ref/train-verite-2026-12-01/bruts/*_avant.out) avant le correctif.
"""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
sur_base = pytest.mark.skipif(not BASE.exists(), reason="base C absente (hors git)")


@pytest.fixture(scope="module")
def o():
    from src.eval.couverture.acces import outils_servis
    return outils_servis(str(BASE))


def lire(o, fid: str, detail: bool = False) -> str:
    from src.v2.pipeline import EtatConversation
    return o.executer("lire_fiche", json.dumps({"id": fid, "detail": detail}), EtatConversation()).texte


@pytest.fixture(autouse=True)
def sans_levier(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)


# ── B490/B577 : petit effectif devant les parts ───────────────────────────────────────────────
# Texte validé par Matteo (Telegram 16137), au mot près ; seuil : strictement moins de 10 admis en 2025.
PETIT = "- Ces parts portent sur {n} admis en 2025 : sur un si petit nombre, une part ne décrit pas la formation."


@sur_base
def test_b490_petit_effectif_dit_en_tete_des_parts(o, monkeypatch):
    t = lire(o, "psup:30821", detail=True)                 # ISEN Méditerranée, 3 admis en 2025 (base 9956b97769a3)
    lignes = t.split("\n")
    phrase = PETIT.format(n=3)
    assert lignes.count(phrase) == 1, t
    i = lignes.index(phrase)
    premieres_parts = [k for k, l in enumerate(lignes) if l.startswith(("- Part de boursiers", "- Part de filles",
                                                                       "- Part mention", "- Part sans mention",
                                                                       "- Part d'admis", "- Part des admis dès",
                                                                       "- Part de néo-bacheliers"))]
    assert premieres_parts and i == min(premieres_parts) - 1, t
    assert "Ces parts portent" not in lire(o, "psup:30821")          # vue courte : aucune part, aucune phrase
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "parts_sans_effectif")
    assert "Ces parts portent" not in lire(o, "psup:30821", detail=True)


@sur_base
def test_b490_pas_de_phrase_a_10_admis_et_plus(o):
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    fid = con.execute("SELECT a.id FROM valeur a JOIN valeur p ON p.id = a.id AND p.champ = 'part_femmes' "
                      "AND p.session = '2025' AND p.statut = 'disponible' WHERE a.champ = 'admis_bilan_final' "
                      "AND a.session = '2025' AND a.valeur_num = 10 ORDER BY a.id LIMIT 1").fetchone()[0]
    t = lire(o, fid, detail=True)
    assert "- Part de filles" in t and "Ces parts portent" not in t, (fid, t)


@sur_base
def test_b490_pas_de_phrase_sans_part_2025(o):
    """82 fiches à 0 admis en 2025 ne gardent que des parts de 2023 ou 2024 (relevé du 30/11) : pas de phrase sur 2025."""
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    fid = con.execute("SELECT a.id FROM valeur a WHERE a.champ = 'admis_bilan_final' AND a.session = '2025' "
                      "AND a.valeur_num = 0 AND EXISTS (SELECT 1 FROM valeur p WHERE p.id = a.id AND p.champ = 'part_femmes' "
                      "AND p.statut = 'disponible') ORDER BY a.id LIMIT 1").fetchone()[0]
    t = lire(o, fid, detail=True)
    assert "- Part de filles" in t and "Ces parts portent" not in t, (fid, t)


# ── B784 : parts de 2023 et 2024 sans effectif, fiches à 0 admis en 2025 ─────────────────────────
# Texte retenu par Jarvis (order-unblock 2026-12-01-0950), dans la lignée de B490. La base n'a l'effectif d'admis que pour
# 2025 (mesure du 01/12 sur 06178b961537 : 0 ligne `admis_bilan_final` en 2023 et 2024) ; 82 fiches à 0 admis en 2025,
# dont 54 montrent des parts de 2023 ou 2024.
SANS_ADMIS = ("- Aucun admis en 2025 : les parts de 2023 et 2024 ci-dessous sont données sans leur nombre d'admis, que "
              "nous n'avons pas repris.")
PREFIXES_PARTS = ("- Part de boursiers", "- Part de filles", "- Part mention", "- Part sans mention", "- Part d'admis",
                  "- Part des admis dès", "- Part de néo-bacheliers")


def _zero_admis_2025(con) -> tuple[list[str], list[str]]:
    """(fiches à 0 admis en 2025 avec une part d'admis de 2023 ou 2024, les autres fiches à 0 admis)."""
    from src.v2.outils import PARTS_ADMIS
    q = ",".join("?" * len(PARTS_ADMIS))
    zero = [r[0] for r in con.execute("SELECT id FROM valeur WHERE champ = 'admis_bilan_final' AND session = '2025' "
                                      "AND statut = 'disponible' AND valeur_num = 0 ORDER BY id")]
    avec = {r[0] for r in con.execute(f"SELECT DISTINCT id FROM valeur WHERE statut = 'disponible' AND session IN "
                                      f"('2023', '2024') AND champ IN ({q})", PARTS_ADMIS)}
    return [f for f in zero if f in avec], [f for f in zero if f not in avec]


@sur_base
def test_b784_parts_anciennes_sans_effectif_dites_en_tete(o, monkeypatch):
    t = lire(o, "psup:10891", detail=True)           # BTS, 0 admis en 2025, parts de 2023 et 2024 (base 06178b961537)
    lignes = t.split("\n")
    assert lignes.count(SANS_ADMIS) == 1, t
    i = lignes.index(SANS_ADMIS)
    parts = [k for k, l in enumerate(lignes) if l.startswith(PREFIXES_PARTS)]
    assert parts and i == min(parts) - 1, t
    assert SANS_ADMIS not in lire(o, "psup:10891")       # vue courte : aucune part, aucune ligne
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "parts_anciennes_sans_effectif_muettes")
    assert SANS_ADMIS not in lire(o, "psup:10891", detail=True)


@sur_base
def test_b784_ligne_sur_les_seules_fiches_a_zero_admis_avec_parts_anciennes(o):
    """Toutes les fiches à 0 admis : la ligne sur celles qui montrent une part de 2023 ou 2024, jamais sur les autres ;
    jamais sur une fiche à au moins 1 admis en 2025 (« Aucun admis » y serait faux)."""
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    avec, sans = _zero_admis_2025(con)
    assert len(avec) >= 50 and len(sans) >= 20, (len(avec), len(sans))     # 54 et 28 sur 06178b961537
    manque = [f for f in avec if SANS_ADMIS not in lire(o, f, detail=True)]
    assert not manque, manque
    en_trop = [f for f in sans if SANS_ADMIS in lire(o, f, detail=True)]
    assert not en_trop, en_trop
    un_admis = [r[0] for r in con.execute(
        "SELECT a.id FROM valeur a WHERE a.champ = 'admis_bilan_final' AND a.session = '2025' AND a.valeur_num "
        "BETWEEN 1 AND 9 AND EXISTS (SELECT 1 FROM valeur p WHERE p.id = a.id AND p.champ = 'part_femmes' "
        "AND p.session IN ('2023', '2024') AND p.statut = 'disponible') ORDER BY a.id LIMIT 20")]
    assert un_admis and not [f for f in un_admis if SANS_ADMIS in lire(o, f, detail=True)], un_admis


# ── B496/B543 : deux lignes InserJeunes de même libellé ──────────────────────────────────────────
# Texte retenu par Jarvis (order-unblock du 30/11, structure de LOT-VERITE-1.md). psup:10270 : BTS opticien lunetier,
# voie scolaire, codes MEFSTAT11 32211033107 et 32221033107, chiffres différents (base 9956b97769a3).
DEUX = ("- La source (InserJeunes) publie deux lignes pour ce BTS en {regime} dans cet établissement, sous deux codes de "
        "formation qu'elle ne nomme pas, avec des chiffres différents (les deux lignes ci-dessus) : rien ne dit ce qui les "
        "distingue.")


@sur_base
@pytest.mark.parametrize("detail", [False, True])
def test_b496_deux_lignes_dites(o, monkeypatch, detail):
    """Depuis le lot 3 M1 (ordre 2026-12-10-1750, texte de Jarvis du 10/12) : chaque ligne porte son numéro au périmètre
    (« Première des deux séries ... », « Deuxième ... ») ; la phrase d'avant (`PHRASE_DEUX_LIGNES`) ne revient qu'avec le
    levier `insertion_m1_avant` (le levier `insertion_deux_lignes_muette` ne joue plus que sur ce chemin d'avant)."""
    lignes = [lg for lg in lire(o, "psup:10270", detail=detail).split("\n") if lg.startswith("- Insertion (InserJeunes")]
    assert len(lignes) == 2 and lignes[0].split(" : ")[0] == lignes[1].split(" : ")[0], lignes
    assert "Première des deux séries de chiffres publiées pour ce BTS" in lignes[0]
    assert "Deuxième des deux séries de chiffres publiées pour ce BTS" in lignes[1]
    phrase = DEUX.format(regime="voie scolaire")
    assert phrase not in lire(o, "psup:10270", detail=detail)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "insertion_m1_avant")
    avant = lire(o, "psup:10270", detail=detail).split("\n")
    assert avant.count(phrase) == 1, avant
    i = avant.index(phrase)
    assert avant[i - 1].startswith("- Insertion (InserJeunes") and avant[i - 2].startswith("- Insertion (InserJeunes")


# ── Taux d'accès : la phrase validée par Matteo (Telegram 16149), N = valeur de la session la plus récente ─────────────
# Choix (a) + (b) arbitré par Jarvis le 30/11 : une définition par espace, jamais « N % » littéral, rien sans taux.
PSUP = ("Sur tous les candidats qui ont postulé à cette formation, {n} % ont reçu une proposition d'admission, ou en "
        "auraient reçu une s'ils n'étaient pas déjà partis ailleurs. Certains l'ont acceptée, d'autres l'ont refusée.")
MASTER = ("Sur toutes les candidatures reçues par cette formation, {n} % ont reçu une proposition d'admission, ou en "
          "auraient reçu une si le candidat n'était pas déjà parti ailleurs. Certains l'ont acceptée, d'autres l'ont "
          "refusée.")


def ligne_taux(t: str) -> str:
    (l,) = [x for x in t.split("\n") if x.startswith("- Taux d'accès : ")]
    return l


def test_phrases_du_code_sont_celles_du_test():
    from src.v2 import outils as O
    assert O.TAUX_ACCES_PSUP == PSUP.format(n="N") and O.TAUX_ACCES_MASTER == MASTER.format(n="N")


@sur_base
def test_taux_acces_phrase_parcoursup_avec_la_valeur_de_la_ligne(o, monkeypatch):
    l = ligne_taux(lire(o, "psup:35520"))              # 44 % (2025) ; 53 % (2024) ; 47 % (2023), base 9956b97769a3
    assert l.startswith("- Taux d'accès : 44 % (session 2025"), l
    assert "Définition : " + PSUP.format(n=44) + " Ne dit pas : " in l, l
    assert "dernier appelé" not in l and "N %" not in l and "Pour un master" not in l, l
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "taux_acces_definition_avant")
    avant = ligne_taux(lire(o, "psup:35520"))     # la définition de la base, commune aux deux espaces (ancienne ou neuve)
    assert "Pour un master" in avant and PSUP.format(n=44) not in avant, avant


@sur_base
def test_taux_acces_phrase_master(o):
    l = ligne_taux(lire(o, "mm:0900816NWNGL"))         # 56 % (session 2025)
    assert l.startswith("- Taux d'accès : 56 % (session 2025"), l
    assert "Définition : " + MASTER.format(n=56) + " Ne dit pas : " in l, l
    assert "dernier appelé" not in l and "Parcoursup" not in l.split("Définition : ")[1], l


@sur_base
def test_taux_acces_une_definition_par_espace(o):
    from src.v2.pipeline import EtatConversation
    t = o.executer("lire_fiche", json.dumps({"ids": ["psup:35520", "psup:30821", "mm:0900816NWNGL"]}),
                   EtatConversation()).texte
    assert t.count("Sur tous les candidats qui ont postulé") == 1 and PSUP.format(n=44) in t, t
    assert t.count("Sur toutes les candidatures reçues") == 1 and MASTER.format(n=56) in t, t


@sur_base
@pytest.mark.parametrize("fid", ["psup:28143", "mm:0900816N1CXR"])
def test_taux_acces_sans_valeur_pas_de_phrase(o, fid):
    t = lire(o, fid, detail=True)
    assert "Sur tous les candidats" not in t and "Sur toutes les candidatures" not in t and "N %" not in t, t


def test_taux_acces_definition_de_la_base_porte_les_deux_phrases():
    """La définition du champ (construction de la base) porte les phrases du code, avec leur « N % » de gabarit ; le
    libellé officiel reste avant « En clair : » (non rendu à Claire)."""
    import csv
    from src.v2 import outils as O
    from src.eval.format_d import _definition_courte
    with open(RACINE / "data/reference/champs_etape_c.csv", encoding="utf-8") as fh:
        (d,) = [r["definition"] for r in csv.DictReader(fh, delimiter=";") if r["champ"] == "taux_acces"]
    assert d.startswith("Libellé officiel Parcoursup : rapport entre le nombre de candidats"), d
    clair = _definition_courte({"definition": d})
    assert O.TAUX_ACCES_PSUP in clair and O.TAUX_ACCES_MASTER in clair and "dernier appelé" not in clair, clair


# ── B510 : « par an » restreint à des années nommées (construction, src/collect/couts.py) ───────────────────────────
# Textes recopiés de la source Onisep (data/raw/onisep/ideo_actions_es.csv, sha 8be533eb71b0, relevé du 30/11).
RESTREINTS = [
    "37000 euros en 2026 (11000 euros par an en 1re année et en 2e années, 15000 euros en 3e année)",      # SKEMA
    "37000 euros en 2026 (11000 euros par an en 1ère et 2e année, 15000 euros en 3e année)",
    "23751 euros en 2025 (7917 euros par an en 1re et 2e années)",
    "13700 euros en 2024 (6850 euros par an les 1re et 2e années)",
    "23175 euros en 2026 (6075 euros par an les 3 premières années et 4950 euros la 4e année)",
    "24000 euros en 2025 (8000 euros par an de la 1re à la 3e année)",
    "16240 euros en 2026 (8120 euros par an en 4e et 5e année)",
    "36700 euros en 2026 (4250 euros par an en années 1 et 2, puis 9400 euros par an en années 3, 4 et 5, gratuit en apprentissage)",
    "13500 euros en 2026 (6750 euros par an pour la 1er et 2e année, gratuit en apprentissage)",
    "25000 euros en 2026 (8000 euros par an les deux premières années, 9000 euros en 3e année)",
]
NON_RESTREINTS = [
    "22500 euros en 2024 (7500 euros par an en cycle ingénieur de 3 ans)",
    "1202 euros en 2024 (601 euros par an pour les 2 années à l'école d'architecture)",
    "24000 euros en 2026 (8000 euros par an. Les années en apprentissage sont gratuites)",
    "10000 euros en 2026 (5000 euros par an, gratuit en apprentissage)",
    "42450 euros en 2025 (8490 euros par an, à partir de la 4e année gratuit si apprentissage)",
    # Un second « par an », plus loin, restreint : le premier, celui qui est lu, ne l'est pas (faux positifs du 30/11).
    "45300 euros en 2026 (15100 euros par an, 15500 euros par an pour une admission en 2e ou 3e année)",
    "de 29240 euros jusqu'à 42630 euros en 2026 (12900 euros par an en admission principale et 2430 euros de frais de "
    "service aux étudiants, et 27300 euros en deuxième année. 27000 euros par an en admission parallèle en 2e année et "
    "2240 euros de frais de service aux étudiants.)",
]


@pytest.mark.parametrize("texte", RESTREINTS)
def test_b510_par_an_restreint_non_lu_comme_annuel(texte, monkeypatch):
    from src.collect.couts import lire_cout_onisep
    monkeypatch.delenv("ORIENTIA_SABOTAGE_COUTS", raising=False)
    lu = lire_cout_onisep(texte)
    assert lu.annuel_eur is None and lu.total_eur is not None, texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_COUTS", "par_an_restreint_garde")
    assert lire_cout_onisep(texte).annuel_eur is not None


@pytest.mark.parametrize("texte", NON_RESTREINTS)
def test_b510_par_an_entier_garde(texte, monkeypatch):
    from src.collect.couts import lire_cout_onisep
    monkeypatch.delenv("ORIENTIA_SABOTAGE_COUTS", raising=False)
    assert lire_cout_onisep(texte).annuel_eur is not None, texte


# ── B647 : devenir d'une fiche sans ligne relue, pris à ses sœurs du même RNCP (construction, controles_v3b) ─────────
# Clés relevées dans la base 9956b97769a3 (champ ecole_cle) le 30/11. Cinq reçoivent la ligne InserSup unique de leurs
# sœurs ; ESRA Rennes a deux sœurs aux lignes différentes (rien à choisir) ; UTC et Sports Management School ont leur
# diplôme délivré par une autre école (D6 : jamais le devenir de l'école délivrante sur un lieu partenaire) ; BSB Lyon a
# SA ligne relue, qu'InserSup ne publie pas (« effectif sous 20, même cumulé ») : la source a parlé, on ne la remplace pas.
RECOIVENT = {"AF.10549|0142124H": ("0760168V", "M000050"), "AF.84300|0922973G": ("0760168V", "M000050"),
             "AF.73289|0922369A": ("0922369A", "M000091"), "AF.32386|0510088U": ("0760167U", "M000153")}
ECARTEES = ["AF.124067|0352252H", "AF.125697|0601223D", "AF.57525|0756500H", "AF.101835|0694373D"]


def test_b647_couple_soeur_sur_les_tables_gelees(monkeypatch):
    from src.collect import controles_v3b as C
    monkeypatch.delenv("ORIENTIA_SABOTAGE_C", raising=False)
    T = C.tables()
    for cle, couple in RECOIVENT.items():
        assert C.couple_insersup(T, cle) is None, cle                  # aucune ligne relue pour la fiche elle-même
        s = C.couple_soeur(T, cle)
        assert s is not None and s[1:3] == couple and T["actions"][s[3]]["rncp"] == T["actions"][cle]["rncp"], (cle, s)
    for cle in ECARTEES:
        assert C.couple_soeur(T, cle) is None, cle


def test_b647_devenir_de_la_soeur_avec_provenance_et_mention(monkeypatch):
    from src.collect import controles_v3b as C
    from src.collect.ecoles_v3b import EcolesV3b
    monkeypatch.delenv("ORIENTIA_SABOTAGE_C", raising=False)
    T = C.tables()
    e = EcolesV3b([], [], [], T)
    neoma = e._devenir("AF.32386|0510088U", T["actions"]["AF.32386|0510088U"])
    assert (neoma["uai"], neoma["diplome"]) == ("0760167U", "M000153") and neoma["mention"] == C.MENTION_TOUS_CAMPUS
    assert neoma["provenance"]["rncp"] == T["actions"]["AF.32386|0510088U"]["rncp"]
    emlv = e._devenir("AF.73289|0922369A", T["actions"]["AF.73289|0922369A"])
    assert emlv["uai"] == "0922369A" and "mention" not in emlv                  # même UAI que le lieu : B523 ne joue pas
    for cle in ECARTEES:
        assert e._devenir(cle, T["actions"][cle]) is None
    e.sabotage = "devenir_soeur_ignore"
    assert e._devenir("AF.32386|0510088U", T["actions"]["AF.32386|0510088U"]) is None


def test_b647_controle_t_emploi_accepte_la_soeur_et_rougit_sinon(monkeypatch):
    from src.collect import controles_v3b as C
    from src.collect.ecoles_v3b import EcolesV3b
    monkeypatch.delenv("ORIENTIA_SABOTAGE_C", raising=False)
    T = C.tables()
    cle = "AF.32386|0510088U"                                                           # NEOMA Reims
    d = EcolesV3b([], [], [], T)._devenir(cle, T["actions"][cle])
    fs = lambda dev: {"psup:26128": {"ecole_cle": (None, cle), "ecole_devenir_12m": (None, json.dumps(dev))}}  # noqa: E731
    assert C.t_emploi(None, T, fs(d)) == []
    faux = {**d, "provenance": {**d["provenance"], "cle": "AF.10549|0142124H"}}
    assert any("B647" in x for x in C.t_emploi(None, T, fs(faux)))
    sans = {k: v for k, v in d.items() if k != "provenance"}
    assert any("hors des tables relues" in x for x in C.t_emploi(None, T, fs(sans)))
