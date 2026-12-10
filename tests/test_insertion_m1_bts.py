"""Lot 3 M1 (ordre 2026-12-10-1750) : les phrases d'insertion des BTS (InserJeunes), fabriquées par `src/v2/insertion_m1.py`
et rendues à l'identique à Claire (`lire_fiche`) et au site (`GET /v2/fiches`, `insertion.phrases` et `autres_phrases`).

Textes attendus : section 11 de `docs/verite/m1-phrases/CONCEPTION.md`, validés par Matteo le 10/12 (16548, 16550), choix B1
à B8 et séries tranchés par Jarvis le 10/12. Garanties et leviers :
- même texte, à l'octet, pour Claire et le site, sur toutes les fiches InserJeunes de la base servie (B859) : levier
  `fiches_phrase_recomposee` (ORIENTIA_SABOTAGE_PROD) ;
- mêmes lignes des deux côtés (B859) : levier `insertion_m1_avant` (ORIENTIA_SABOTAGE_V2, lire_fiche rend toutes les lignes) ;
- une fiche à option ne lit que son option (B858, 17 fiches de `bts_mesures.json`) : levier `bts_toutes_options`.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from src.v2 import insertion_m1 as m
from tests.test_insertion_m1 import BASE, servie

RACINE = Path(__file__).resolve().parents[1]


def L(**k) -> dict:
    """Une ligne InserJeunes, colonnes de `insertion_lue` utiles seulement."""
    return {"dispositif": "InserJeunes", "rang": 1, "regime": "voie scolaire", "diplome": "BTS gestion de la pme",
            "perimetre_json": None, "taux_emploi_12m": None, "taux_poursuite_etudes": None} | k


def un(**k) -> dict:
    (lg, ph), = m.phrases_bts("BTS - Services - Gestion de la PME", [L(**k)])
    return ph


# ── La table des cas, sans base (tourne en CI) ──

def test_bobigny_texte_valide():
    ph = un(regime="apprentissage", taux_emploi_12m=50.0, taux_poursuite_etudes=46.0)
    assert m.textes(ph) == ["50 % de ceux qui arrêtent leurs études sont en emploi ; 46 % poursuivent.",
                            "Un an après la sortie, emploi salarié en France. Poursuivre compte aussi ceux qui redoublent.",
                            "Chiffres des apprentis de ce CFA, promotions 2023 et 2024 réunies, diplômés ou non."]
    assert ph["cas"] == "emploi_et_poursuite"
    assert ph["ecrits"] == {"taux_emploi_12m": (50.0, "pct"), "taux_poursuite_etudes": (46.0, "pct")}


def test_poursuite_seule_extremes_et_lycee():
    ph = un(taux_poursuite_etudes=50.0)
    assert m.textes(ph) == ["Taux d'emploi non publié ; 50 % poursuivent leurs études.",
                            "Poursuivre compte aussi ceux qui redoublent.",
                            "Chiffres des promotions 2023 et 2024 réunies, diplômés ou non."]
    assert un(taux_poursuite_etudes=3.0)["phrase"] == "Taux d'emploi non publié ; 3 % poursuivent leurs études."
    assert un(taux_poursuite_etudes=100.0)["phrase"] == ("Tous poursuivent leurs études : il n'y a donc pas de taux "
                                                          "d'emploi.")
    assert un(taux_poursuite_etudes=100.0)["precision"] is None
    assert un(taux_emploi_12m=82.0, taux_poursuite_etudes=0.0)["phrase"] == (
        "82 % de ceux qui sortent de ce BTS sont en emploi ; aucun ne poursuit ses études.")
    assert un(taux_emploi_12m=82.0, taux_poursuite_etudes=97.0)["phrase"].endswith("; 97 % poursuivent.")


def test_sans_chiffre_ou_emploi_seul_sans_phrase():
    assert m.phrases_bts("BTS X", [L(), L(taux_emploi_12m=80.0)]) == []


def test_ancien_bts_nomme():
    pj = json.dumps({"predecesseur": "prédécesseur du BTS CIEL option A, dernière session en 2024"})
    ph = un(perimetre_json=pj, taux_emploi_12m=47.0, taux_poursuite_etudes=45.0)
    assert ph["perimetre"] == ("Chiffres de l'ancien BTS Systèmes numériques option A, que ce BTS remplace, promotions 2023 "
                               "et 2024 réunies, diplômés ou non.")


def test_options_differentes_nommees_series_numerotees():
    a = L(rang=1, diplome="BTS sio option a infrastructure", taux_poursuite_etudes=40.0)
    b = L(rang=2, diplome="BTS sio option b solutions logicielles", taux_poursuite_etudes=46.0)
    pers = [p["perimetre"] for _, p in m.phrases_bts("BTS - Services - SIO", [b, a])]
    assert pers == ["Chiffres de l'option A, promotions 2023 et 2024 réunies, diplômés ou non.",
                    "Chiffres de l'option B, promotions 2023 et 2024 réunies, diplômés ou non."]
    # Option A sans chiffre : l'option B reste nommée (Amiens, psup:10167).
    assert [p["perimetre"] for _, p in m.phrases_bts("BTS SIO", [L(rang=1, diplome=a["diplome"]), b])] == [pers[1]]
    s1 = L(rang=1, regime="apprentissage", taux_poursuite_etudes=39.0)
    s2 = L(rang=2, regime="apprentissage", taux_emploi_12m=91.0, taux_poursuite_etudes=34.0)
    assert [p["perimetre"] for _, p in m.phrases_bts("BTS X", [s1, s2])] == [
        "Première des deux séries de chiffres publiées pour ce BTS, des apprentis de ce CFA, promotions 2023 et 2024 "
        "réunies, diplômés ou non.",
        "Deuxième des deux séries de chiffres publiées pour ce BTS, des apprentis de ce CFA, promotions 2023 et 2024 "
        "réunies, diplômés ou non."]
    # Une série vide ne compte pas : la seule chiffrée n'est pas numérotée.
    assert m.phrases_bts("BTS X", [L(rang=1), s2])[0][1]["perimetre"] == (
        "Chiffres des apprentis de ce CFA, promotions 2023 et 2024 réunies, diplômés ou non.")


def test_option_de_la_fiche_seule(monkeypatch):
    a = L(rang=1, diplome="BTS maintenance des vehicules option a voitures particulieres", taux_emploi_12m=81.0,
          taux_poursuite_etudes=12.0)
    c = L(rang=3, diplome="BTS maintenance des vehicules option c motocycles", taux_emploi_12m=94.0,
          taux_poursuite_etudes=23.0)
    intitule = "BTS - Production - Maintenance des véhicules option motocycles - en apprentissage"
    assert [p["phrase"][:4] for _, p in m.phrases_bts(intitule, [a, c])] == ["94 %"]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "bts_toutes_options")
    assert [p["phrase"][:4] for _, p in m.phrases_bts(intitule, [a, c])] == ["81 %", "94 %"]


# ── Base servie ──

@pytest.fixture(scope="module")
def con():
    c = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    yield c
    c.close()


@pytest.fixture(scope="module")
def o():
    from src.v2.outils import Outils
    o = Outils(conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_licence_pro()
    o.activer_perimetre()
    return o


def _site(con, ids: list[str]) -> dict[str, list[str]]:
    from src.api import fiches
    out = {}
    for f in fiches.lire(con, ids)["fiches"]:
        ins = f.get("insertion") or {}
        if ins.get("dispositif") == "InserJeunes":
            out[f["id"]] = [" ".join(x for x in (p["phrase"], p["precision"], p["perimetre"]) if x)
                            for p in [ins["phrases"], *ins.get("autres_phrases", [])]]
        else:
            out[f["id"]] = []
    return out


def _claire(o, id_: str) -> list[str]:
    return [lg.split(") : ", 1)[1] for lg in o.executer("lire_fiche", {"id": id_}).texte.splitlines()
            if lg.startswith("- Insertion (InserJeunes")]


def ecarts_claire_site(o, con, ids: list[str]) -> list[str]:
    site = {}
    for k in range(0, len(ids), 50):
        site |= _site(con, ids[k:k + 50])
    return [i for i in ids if _claire(o, i) != site[i]]


def _ids_inserjeunes(con) -> list[str]:
    return [r[0] for r in con.execute("SELECT DISTINCT id FROM insertion_lue WHERE dispositif = 'InserJeunes' ORDER BY id")]


REELS = {
    "psup_app:46220": ["50 % de ceux qui arrêtent leurs études sont en emploi ; 46 % poursuivent. Un an après la sortie, "
                       "emploi salarié en France. Poursuivre compte aussi ceux qui redoublent. Chiffres des apprentis de "
                       "ce CFA, promotions 2023 et 2024 réunies, diplômés ou non."],
    "psup:10053": ["47 % de ceux qui arrêtent leurs études sont en emploi ; 45 % poursuivent. Un an après la sortie, emploi "
                   "salarié en France. Poursuivre compte aussi ceux qui redoublent. Chiffres de l'ancien BTS Systèmes "
                   "numériques option A, que ce BTS remplace, promotions 2023 et 2024 réunies, diplômés ou non."],
    "psup:10167": ["Taux d'emploi non publié ; 46 % poursuivent leurs études. Poursuivre compte aussi ceux qui redoublent. "
                   "Chiffres de l'option B, promotions 2023 et 2024 réunies, diplômés ou non."],
    "psup:10270": ["Taux d'emploi non publié ; 84 % poursuivent leurs études. Poursuivre compte aussi ceux qui redoublent. "
                   "Première des deux séries de chiffres publiées pour ce BTS, promotions 2023 et 2024 réunies, diplômés "
                   "ou non.",
                   "94 % de ceux qui arrêtent leurs études sont en emploi ; 69 % poursuivent. Un an après la sortie, emploi "
                   "salarié en France. Poursuivre compte aussi ceux qui redoublent. Deuxième des deux séries de chiffres "
                   "publiées pour ce BTS, promotions 2023 et 2024 réunies, diplômés ou non."],
}


@servie
@pytest.mark.parametrize("id_", list(REELS))
def test_reels_mot_pour_mot_site_et_claire(o, con, id_):
    assert _site(con, [id_])[id_] == REELS[id_]
    assert _claire(o, id_) == REELS[id_]


def _ids_b859(con) -> list[str]:
    """Les 303 fiches à plusieurs lignes InserJeunes (B859), plus une par cas et par forme de périmètre, tirées de la base."""
    ids = [r[0] for r in con.execute("SELECT id FROM insertion_lue WHERE dispositif = 'InserJeunes' GROUP BY id "
                                     "HAVING count(*) > 1 ORDER BY id")]
    vus = set()
    for i in _ids_inserjeunes(con):
        for _, p in m.bts_de(con, i):
            t = p["perimetre"]
            cle = (p["cas"], "séries" in t, "option" in t, "ancien" in t, "CFA" in t)
            if cle not in vus:
                vus.add(cle)
                ids.append(i)
    return list(dict.fromkeys(ids))


@servie
def test_b859_memes_lignes_meme_texte(o, con):
    """Mêmes lignes, même texte à l'octet, pour Claire et pour le site. Mesure complète du 10/12 sur les 4 298 fiches à
    ligne InserJeunes de la base servie : 0 écart (6 min, d'où l'échantillon ici : les 303 à plusieurs lignes et un id par
    cas et forme de périmètre)."""
    ids = _ids_b859(con)
    assert len(ids) >= 303 + 8                    # une preuve sur zéro élément ne prouve rien (règle 9)
    assert ecarts_claire_site(o, con, ids) == []


@servie
def test_b859_levier_phrase_recomposee_fait_rougir(o, con, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fiches_phrase_recomposee")
    assert ecarts_claire_site(o, con, ["psup_app:46220"]) == ["psup_app:46220"]


@servie
def test_b859_levier_avant_fait_rougir(o, con, monkeypatch):
    """Amiens (psup:10167) : avant, la conversation lisait l'option B et le site « pas de chiffres »."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "insertion_m1_avant")
    assert ecarts_claire_site(o, con, ["psup:10167", "psup:10270"]) == ["psup:10167", "psup:10270"]


B858 = json.loads((RACINE / "docs/verite/m1-phrases/bts_mesures.json").read_text(encoding="utf-8"))["options"]["ids"]
B858_IDS = sorted(i for k, v in B858.items() if "AUTRE" in k or "aucune ligne de son option" in k for i in v)


@servie
def test_b858_option_de_la_fiche_seule(con, monkeypatch):
    assert len(B858_IDS) == 17
    for i in B858_IDS:
        intitule = con.execute("SELECT intitule FROM formation WHERE id = ?", (i,)).fetchone()[0]
        for lg, _ in m.bts_de(con, i):
            assert m.meme_option(m.option(intitule), m.option(lg["diplome"])) is not False, i
    assert _site(con, ["psup_app:17223"])["psup_app:17223"][0].startswith("94 % ")      # option C, pas l'option A
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "bts_toutes_options")
    assert _site(con, ["psup_app:17223"])["psup_app:17223"][0].startswith("81 % ")


@servie
def test_comptes_de_la_base_servie(con):
    """Base servie 06178b961537, mesure du 10/12 : chaque ligne chiffrée a sa phrase ; 4 088 fiches à une ligne, 171 à
    deux, 28 à trois ; 11 sans ligne chiffrée (et sans `insertion` sur le site)."""
    nb, cas = {}, {}
    for i in _ids_inserjeunes(con):
        b = m.bts_de(con, i)
        nb[len(b)] = nb.get(len(b), 0) + 1
        for _, p in b:
            cas[p["cas"]] = cas.get(p["cas"], 0) + 1
    assert nb == {1: 4088, 2: 171, 3: 28, 0: 11}
    assert cas == {"emploi_et_poursuite": 2234, "poursuite_seule": 2275, "personne_ne_poursuit": 4, "tous_poursuivent": 1}


# ── B860 : les deux séries de même libellé, nommées (ordre 2026-12-10-2040, textes de Matteo 16581 et 16582) ──

NOUVEAU, ANCIEN = "Nouveau programme de ce BTS, depuis 2024.", "Ancien programme de ce BTS, jusqu'en 2023."
DEUX_ANS, UN_AN = "BTS préparé en deux ans.", "BTS préparé en un an."


def test_b860_table_tiree_de_la_mesure(tmp_path):
    """La table servie est exactement celle que `table_noms.py` tire de la mesure de #395 (aucune ligne tapée)."""
    import subprocess
    import sys
    sortie = tmp_path / "t.json"
    subprocess.run([sys.executable, str(RACINE / "docs/verite/m1-phrases/series/table_noms.py"), str(sortie)],
                   check=True, capture_output=True)
    assert json.loads(sortie.read_text())["fiches"] == m.SERIES_NOMMEES
    assert len(m.SERIES_NOMMEES) == 60
    assert sorted(v for t in m.SERIES_NOMMEES.values() for v in t.values()).count("nouveau") == 56


def _perimetres(con, id_: str) -> list[str]:
    return [p["perimetre"] for _, p in m.bts_de(con, id_)]


@servie
def test_b860_noms_et_ordre(o, con):
    """Source : ancien programme en tête (psup:10975, psup_app:13774) et un an en tête (psup:4317) ; affiché : le
    nouveau programme, le BTS en deux ans, d'abord, et rien d'autre sur la ligne de périmètre. Claire et le site d'accord."""
    for i in ("psup:10975", "psup_app:13774", "psup:11069"):
        assert _perimetres(con, i) == [NOUVEAU, ANCIEN], i
    for i in ("psup:4317", "psup:6260"):
        assert _perimetres(con, i) == [DEUX_ANS, UN_AN], i
    assert m._code_formation(m.bts_de(con, "psup_app:13774")[0][0]) == "32025014"     # le nouveau code, en tête
    ids = ["psup:10975", "psup_app:13774", "psup:4317", "psup:20909"]
    assert ecarts_claire_site(o, con, ids) == []
    assert _site(con, ["psup_app:13774"])["psup_app:13774"][0].startswith("91 % ")


@servie
def test_b860_hors_table_numerotee(con):
    """1re et 2e année (psup:10270) et le cas non établi (psup_app:34050) restent numérotés ; une fiche inconnue de la
    table aussi, à lignes identiques."""
    assert _perimetres(con, "psup:10270")[0].startswith("Première des deux séries")
    assert _perimetres(con, "psup_app:34050")[0].startswith("Première des deux séries")
    lignes = [dict(lg, id="inconnue:1") for lg, _ in m.bts_de(con, "psup:10975")]
    assert [p["perimetre"][:8] for _, p in m.phrases_bts("BTS", lignes)] == ["Première", "Deuxième"]


@servie
def test_b860_levier_fait_rougir(con, monkeypatch):
    """Levier `bts_series_numerotees` : la numérotation et l'ordre de la source reviennent."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "bts_series_numerotees")
    assert _perimetres(con, "psup_app:13774")[0].startswith("Première des deux séries")
    assert m._code_formation(m.bts_de(con, "psup_app:13774")[0][0]) == "32025010"
