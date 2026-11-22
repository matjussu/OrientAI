"""Lot Dauphine, version v2t : ce que les outils de src/v2 rendent sur la base du lot.

Lisent la base locale (`data/processed/base_etape_c.sqlite`) : ignorés si elle ne porte pas de fiche `univ:` (base
d'avant le lot, ou CI). Chaque garantie est jouée sous son levier `ORIENTIA_SABOTAGE_V2` et doit y rougir (règle 9).
Charge la base complète : au tour de Jarvis.
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path

import pytest

from src.v2.outils import Outils

RACINE = Path(__file__).resolve().parents[2]
BASE = RACINE / "data/processed/base_etape_c.sqlite"


def _base_v2t() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT count(*) FROM formation WHERE espace = 'univ'").fetchone()[0] > 0


pytestmark = pytest.mark.skipif(not _base_v2t(), reason="base du lot Dauphine (fiches univ:) absente")
L2 = {"Mathématiques-Informatique - 2e année de Licence", "Mathématiques-Économie - 2e année de Licence"}
L3 = {"Informatique et Mathématiques pour la Décision et les Données", "MIAGE", "Mathématiques appliquées"}


def _outils(monkeypatch, levier: str | None = None) -> Outils:
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", levier)
    else:
        monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    o = Outils(chemin_base=BASE, conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_perimetre()
    return o


def _annees(texte: str) -> list[str]:
    return [l.split(" : ", 1)[0] for l in texte.splitlines() if re.match(r"^(\de|1re) année de (licence|master) : ", l)]


def _temoin_vert(o: Outils) -> bool:
    """Témoin corrigé par Matteo (13835) : après la L1 MIDO, les deux L2 puis les trois L3, sous leurs intitulés, dans
    l'ordre des années ; et le contrôle positif (licence nationale psup:10001) garde ses 59 suites."""
    r = o.executer("suites", {"id": "psup:25821"})
    pa = r.meta.get("par_annee") or {}
    noms = {i: f["intitule"] for i, f in o.par_id.items()}
    l2 = {noms[i] for i in pa.get("2e année de licence", [])}
    l3 = {noms[i].split(" - ")[0] for i in pa.get("3e année de licence", [])}
    ordre = _annees(r.texte)[:2] == ["2e année de licence", "3e année de licence"]
    controle = o.executer("suites", {"id": "psup:10001"}).meta.get("nb") == 59
    return l2 == L2 and l3 == L3 and ordre and controle and "selon" in r.texte.lower()


def test_temoin_l1_mido_vert(monkeypatch):
    assert _temoin_vert(_outils(monkeypatch))


def test_temoin_rougit_si_l_ordre_des_annees_est_perdu(monkeypatch):
    assert not _temoin_vert(_outils(monkeypatch, "ordre_perdu"))


def test_suites_sans_mention_nationale_dit_la_vraie_raison(monkeypatch):
    """B326 : la L1 de Londres (psup:25819) n'a ni mention nationale ni page de suite lue sur le site."""
    r = _outils(monkeypatch).executer("suites", {"id": "psup:25819"})
    assert r.meta.get("raison") == "sans_mention_nationale"
    assert "rangées en maths" not in r.texte


def _rang_mido(o: Outils) -> int | None:
    r = o.executer("trouver_formation", {"texte": "L2 MIDO Dauphine"})
    ids = re.findall(r"\[((?:psup|psup_app|mm|univ):[A-Za-z0-9]+)\]", r.texte)
    return ids.index("univ:df136697919") + 1 if "univ:df136697919" in ids else None


def test_alias_mido_trouve_la_l2(monkeypatch):
    assert _rang_mido(_outils(monkeypatch)) is not None


def test_alias_mido_rougit_sans_l_alias(monkeypatch):
    assert _rang_mido(_outils(monkeypatch, "alias_site_ignore")) is None


def test_fiches_du_site_hors_rangement_lu():
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        # Train V3b (19/11) : seules les fiches neuves d'école (univ:e…) entrent dans rangement_lu, par les règles V3B-NSF
        # validées par Matteo (15782) : 146 lignes, 144 principales et 2 secondaires (base finale 6c6761484548). Les
        # fiches nées du site d'une université en restent dehors.
        assert con.execute("SELECT count(*) FROM rangement_lu WHERE id LIKE 'univ:%' AND id NOT LIKE 'univ:e%'").fetchone()[0] == 0
        assert con.execute("SELECT count(*) FROM rangement_lu WHERE id LIKE 'univ:e%'").fetchone()[0] == 146


# ── F1, recherche (B329) : les fiches du site dans la même sortie, désignables, écartées par un filtre sur un chiffre

def test_f1_recherche_masters_rend_les_fiches_du_site_designables(monkeypatch):
    o = _outils(monkeypatch)
    r = o.executer("chercher_masters", {"mention_contient": "Finance", "departements": ["75"]})
    site = r.meta.get("site") or []
    assert "univ:d4dd8ad0ceb" in site and "univ:d4dd8ad0ceb" in r.ids
    assert "selon l'université" in r.texte


def test_f1_recherche_par_domaine_trouve_la_l2_mido(monkeypatch):
    o = _outils(monkeypatch)
    r = o.executer("chercher_formations", {"domaines": ["info"], "departements": ["75"], "limite": 50})
    assert "univ:df136697919" in (r.meta.get("site") or [])


@pytest.mark.parametrize("levier", [None, "univ_classee_sans_valeur"])
def test_f1_filtre_sur_un_chiffre_ecarte_les_fiches_du_site(monkeypatch, levier):
    o = _outils(monkeypatch, levier)
    r = o.executer("chercher_masters", {"mention_contient": "Finance", "departements": ["75"], "capacite_min": 10})
    listees = "univ:d4dd8ad0ceb" in (r.meta.get("site") or [])
    assert listees == bool(levier)
    if not levier:
        assert r.meta.get("site_ecartees", 0) > 0


def test_f1_suites_rend_des_ids_designables(monkeypatch):
    r = _outils(monkeypatch).executer("suites", {"id": "psup:25821"})
    assert "univ:df136697919" in r.ids


# ── Recette v2t, R1 du 30/10 (results/multiversion/2026-10-30_recette_v2t/RAPPORT_R1.md)

FINANCE_M1 = "univ:d4dd8ad0ceb"     # 250 places selon l'université (Q5, Q10)
IASD = "univ:d7ed030ed84"           # métiers cités par la page (Q8)
MIAGE_M1 = "mm:2500012P38ZU"        # 48 places MonMaster, 80 selon l'université (Q6, U7)


def test_d_r1_1_capacite_du_site_adossee_au_verificateur(monkeypatch):
    """D-R1-1 : la phrase « 250 places » d'une fiche du site est adossée (elle était retirée à Q5 et Q10)."""
    from src.v2 import verificateur as vf
    r = _outils(monkeypatch).executer("lire_fiche", {"id": FINANCE_M1, "detail": True})
    assert (250.0, "places") in {(v["valeur"], v["unite"]) for v in r.valeurs}
    assert not vf.verifier("M1 Finance : 250 places selon l'université.", r.valeurs)["non_adosses"]


@pytest.mark.parametrize("levier", [None, "capacite_site_hors_essentiel"])
def test_k_t4_capacite_du_site_dans_l_essentiel(monkeypatch, levier):
    """K-T4 : sans `detail`, la fiche MonMaster montre sa capacité ET celle de l'université, chacune sous son nom."""
    t = _outils(monkeypatch, levier).executer("lire_fiche", {"id": MIAGE_M1}).texte
    vert = "Capacité d'accueil : 48 places" in t and "Capacité (selon l'université) : 80" in t
    assert vert is (levier is None), t[:600]


@pytest.mark.parametrize("levier", [None, "metiers_site_ignores"])
def test_d_r1_3_metiers_d_une_fiche_du_site(monkeypatch, levier):
    """D-R1-3 : metiers sur une fiche du site rend les métiers que la page cite, dits cités par l'université ; sous
    le levier, la réponse « pas de métiers » de Q8 revient."""
    t = _outils(monkeypatch, levier).executer("metiers", {"id": IASD}).texte
    vert = "Data scientist" in t and "selon l'université" in t and "dauphine.psl.eu" in t
    assert vert is (levier is None), t[:400]


def test_d_r1_3_aucun_metier_pour_la_l1_mido(monkeypatch):
    """K-T1 : la L1 n'a pas de métier par le site ; aucune fiche du site n'est une L1."""
    o = _outils(monkeypatch)
    assert not [i for i, s in o.site.items() if s["annee"] == "L1"]
    assert o._metiers_site("psup:25821") is None


@pytest.mark.parametrize("levier", [None, "grade_elargi"])
def test_d_r1_2_seules_les_fiches_qui_disent_le_grade_entrent_sous_le_filtre(monkeypatch, levier):
    """D-R1-2 (go de Jarvis du 30/10) : sous types=licence, une fiche « autre » n'entre que si son intitulé ou son
    libellé de type dit le grade de licence. Sous `grade_elargi` (toute fiche « autre »), le test rougit."""
    o = _outils(monkeypatch, levier)
    dit = {"licence": ("grade de licence",)}
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        lu = {i: (t, f"{a} {b}".lower()) for i, t, a, b in con.execute(
            "SELECT id, type, intitule, COALESCE(type_libelle, '') FROM formation WHERE type = 'autre'")}
    hors = [(t, i) for t, ids in o.grade.items() for i in ids
            if lu.get(i, ("?", ""))[0] != "autre" or not any(m in lu[i][1] for m in dit[t])]
    assert o.grade["licence"] and set(o.grade) == {"licence"}
    assert (not hors) is (levier is None), hors[:5]


@pytest.mark.parametrize("levier", [None, "grade_ignore"])
def test_d_r1_2_q2_licence_de_dauphine_trouvee_sous_le_filtre(monkeypatch, levier):
    """Q2 de R1 : « licence Mathématiques-Informatique Dauphine », types=['licence'], à Paris. Une fiche de Dauphine
    (la L1 psup:25821 ou une fiche du site) sort ; sous `grade_ignore`, aucune (19 ex aequo d'autres universités)."""
    r = _outils(monkeypatch, levier).executer("trouver_formation", {
        "texte": "licence Mathématiques-Informatique Dauphine", "types": ["licence"], "commune": "Paris"})
    dauphine = [i for i in r.ids if i == "psup:25821" or i.startswith("univ:")]
    assert bool(dauphine) is (levier is None), r.texte[:800]
