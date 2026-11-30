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


# ── B496/B543 : deux lignes InserJeunes de même libellé ──────────────────────────────────────────
# Texte retenu par Jarvis (order-unblock du 30/11, structure de LOT-VERITE-1.md). psup:10270 : BTS opticien lunetier,
# voie scolaire, codes MEFSTAT11 32211033107 et 32221033107, chiffres différents (base 9956b97769a3).
DEUX = ("- La source (InserJeunes) publie deux lignes pour ce BTS en {regime} dans cet établissement, sous deux codes de "
        "formation qu'elle ne nomme pas, avec des chiffres différents (les deux lignes ci-dessus) : rien ne dit ce qui les "
        "distingue.")


@sur_base
@pytest.mark.parametrize("detail", [False, True])
def test_b496_deux_lignes_dites(o, monkeypatch, detail):
    lignes = lire(o, "psup:10270", detail=detail).split("\n")
    phrase = DEUX.format(regime="voie scolaire")
    assert lignes.count(phrase) == 1, lignes
    i = lignes.index(phrase)
    assert lignes[i - 1].startswith("- Insertion (InserJeunes") and lignes[i - 2].startswith("- Insertion (InserJeunes")
    assert lignes[i - 1].split(" : ")[0] == lignes[i - 2].split(" : ")[0]          # même libellé, chiffres différents
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "insertion_deux_lignes_muette")
    assert "rien ne dit ce qui les distingue" not in lire(o, "psup:10270", detail=detail)

