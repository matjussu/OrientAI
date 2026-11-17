"""Correctifs hors ligne après le rebanc v2i des lots 1-2 (07/10 soir ; relecture de Jarvis, option B en attente du go de
Matteo) : chaque défaut lié au lot a son témoin sur le tour RÉEL du rebanc, rejoué hors ligne (appels d'outil archivés
réexécutés sur la base relue, `chercher_connaissance` relu dans son texte archivé), rouge sous son levier, vert après.

Archives : `results/demo/2026-10-07-couverture-rebanc/reponses_rebanc_v2i_passe{1,2,3}.json`.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sqlite3
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
REBANC = RACINE / "results/demo/2026-10-07-couverture-rebanc"


def _base_relue() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT count(*) FROM metier_lu WHERE de = 'dn:diplome_etat:INFIRMIER'").fetchone()[0] > 0


SANS_BASE = pytest.mark.skipif(not _base_relue(), reason="base relue des lots 1-2 non construite (METIERS_BASE)")


@pytest.fixture(scope="module")
def rejeu():
    if not _base_relue():
        pytest.skip("base relue absente")
    os.environ.setdefault("METIERS_BASE", str(BASE))
    spec = importlib.util.spec_from_file_location("rejeu_0710", RACINE / "docs/metiers/mesures/rejeu_banc_0710.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.Rejeu()


def tour_rejoue(rejeu, passe: int, qid: str, message: int = 1):
    """(tour archivé, état de conversation reconstruit par rejeu des appels des tours 1 à `message`)."""
    from src.v2.pipeline import EtatConversation
    d = json.loads((REBANC / f"reponses_rebanc_v2i_passe{passe}.json").read_text(encoding="utf-8"))
    conv = next(c for c in d["conversations"] if c["id"] == qid)
    etat = EtatConversation()
    for t in conv["tours"][:message]:
        for o in t["outils"]:
            if o.get("execute", True):
                rejeu.executer(o, etat)
    return conv["tours"][message - 1], etat


def rendu(rejeu, tour, etat) -> str:
    from src.v2 import verificateur as vf
    return vf.rendre_citations_v06(tour["reponse_brute"], etat.sections, rejeu.outils.corpus.sources,
                                   etat.metiers_enregistrements, tour["question"])[0]


# ── 1. Identifiant mal formé, P1 Q3.1 ─────────────────────────────────────────────────────────────────────────────
@SANS_BASE
def test_identifiant_mal_forme_jamais_affiche(rejeu, monkeypatch):
    t, etat = tour_rejoue(rejeu, 1, "Q3")
    assert "[[m-039a9a23 → m-65e03a10]]" in t["reponse_brute"]          # la chaîne exacte du rebanc
    assert "[[" not in rendu(rejeu, t, etat)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "crochets_mal_formes_laisses")
    assert "[[m-039a9a23 → m-65e03a10]]" in rendu(rejeu, t, etat)          # le levier rend le défaut du rebanc


def test_crochets_formes_variees():
    from src.v2 import verificateur as vf
    connus = {"m-1": 1, "m-2": 1}
    assert vf.normaliser_crochets("a [[m-1 → m-2]] b", connus) == "a [[m-2]] b"
    assert vf.normaliser_crochets("a [[m-1, m-2]] b", connus) == "a [[m-1]] [[m-2]] b"
    assert vf.normaliser_crochets("a [[ m-1 ]] b", connus) == "a [[m-1]] b"
    assert vf.normaliser_crochets("a [[x → y]] b", connus) == "a  b"
    assert vf.normaliser_crochets("a [[m-1]] b", connus) == "a [[m-1]] b"
    assert vf.normaliser_crochets("a [[mm:1601962N73AH]] b", connus) == "a [[mm:1601962N73AH]] b"
    assert vf.normaliser_crochets("a [[psup:1, m-1]] b", connus) == "a [[psup:1]] [[m-1]] b"


ARCHIVES_DESIGNATION = ("2026-10-06-metiers-v06/reponses_banc_v2i_passe1.json",
                        "2026-10-06-metiers-v06/reponses_banc_v2i_passe2.json",
                        "2026-10-06-metiers-v06/reponses_banc_v2i_passe3.json",
                        "2026-10-07-couverture-rebanc/reponses_rebanc_v2i_passe1.json",
                        "2026-10-07-couverture-rebanc/reponses_rebanc_v2i_passe2.json",
                        "2026-10-07-couverture-rebanc/reponses_rebanc_v2i_passe3.json")


@SANS_BASE
def test_normalisation_ne_change_aucune_formation_designee(rejeu):
    """Revérification du 07/10 soir : la désignation (`pipeline._designer`) lit les marqueurs `[[psup:...]]` /
    `[[mm:...]]` APRÈS `rendre_citations_v06` ; la première version de C1 les retirait (leur deux-points n'est pas dans
    `CITATION`), soit 101 lignes rendues changées sur les bancs maths du 06/10 et le rebanc du 07/10. Sur chaque tour
    archivé, les formations désignées doivent être les mêmes avant et après le rendu des citations, et au moins un tour
    doit en désigner (sinon le test ne prouve rien)."""
    from src.v2 import designation as des
    from src.v2.pipeline import EtatConversation
    tours, designees = 0, 0
    for a in ARCHIVES_DESIGNATION:
        d = json.loads((RACINE / "results/demo" / a).read_text(encoding="utf-8"))
        for c in d["conversations"]:
            etat = EtatConversation()
            for t in c["tours"]:
                for o in t["outils"]:
                    if o.get("execute", True):
                        rejeu.executer(o, etat)
                if not t.get("reponse_brute"):
                    continue
                avant = des.designer(t["reponse_brute"], etat.ids_rendus)["valides"]
                assert des.designer(rendu(rejeu, t, etat), etat.ids_rendus)["valides"] == avant, f"{a} {c['id']}"
                tours += 1
                designees += len(avant)
    assert tours >= 60 and designees >= 20, (tours, designees)


# ── 2. Total des masters compatibles, P2 Q1.1 ──────────────────────────────────────────────────────────────────────
@SANS_BASE
def test_sortie_d_une_licence_dit_le_total_des_masters(rejeu, monkeypatch):
    from src.v2 import metiers as mt
    from src.v2.pipeline import EtatConversation
    t, _ = tour_rejoue(rejeu, 2, "Q1")
    assert "compatible avec 8 mentions de master" in t["reponse_rendue"]    # la faute du rebanc
    (args,) = [o["arguments"] for o in t["outils"] if o["nom"] == "metiers"]
    r = rejeu.outils.executer("metiers", json.dumps(args), EtatConversation())
    # Lot 1 éco-gestion : 9 au lieu de 8, le master « Statistique et économie du risque » (mention éco relue en 13393)
    # est la formation minimale de métiers reliés ; règle T-ECO-ANCIENNES « masters éco compatibles désormais reliés ».
    # Mesuré le 22/10 sur 83e045a43393 et 3bf1c42f6f27.
    # Mesuré le 27/10 sur la base L3 (d85f7f1d4d0c), train P1 (B219) : 25 masters compatibles (le même total que l'outil suites), dont 11 formation minimale de métiers reliés
    # (relectures 13645 : métiers des masters neufs).
    # Train P2 (B232) : sortie regroupée par famille ROME ; B272 (29/10) y remet le total, perdu par le regroupement.
    # Base P2 (7bcdbbe0b031, 29/10) : 25 et 11 inchangés, et `suites` rend aussi « 25 mentions de master compatibles ».
    attendu = mt.V06_FAMILLES_TOTAL_M14.format(n=25, k=11)   # M14, relecture de la prod
    assert attendu in r.texte and mt.V06_SUITES not in r.texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "liste_complete")
    r = rejeu.outils.executer("metiers", json.dumps(args), EtatConversation())
    assert attendu not in r.texte and "25" not in r.texte.split("Métiers dont un master")[0]


# ── 3. Niveau d'accès au métier, P1 Q9.1 ───────────────────────────────────────────────────────────────────────────
@SANS_BASE
def test_niveau_dit_celui_du_metier(rejeu):
    from src.v2.pipeline import EtatConversation
    t, _ = tour_rejoue(rejeu, 1, "Q9")
    assert "accessible avec un niveau bac + 3" in t["reponse_rendue"]       # la faute du rebanc
    (archive,) = [o for o in t["outils"] if o["nom"] == "metiers"]
    assert "niveau d'accès (fiche Onisep) : bac + 3." in archive["texte"]  # la ligne qui l'a induite
    r = rejeu.outils.executer("metiers", json.dumps(archive["arguments"]), EtatConversation())
    assert ("niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en "
            "formation).") in r.texte
    assert "niveau d'accès (fiche Onisep)" not in r.texte


# ── 5. Candidats d'un nom non exact, P3 Q8.1 (B11) ─────────────────────────────────────────────────────────────────
@SANS_BASE
def test_candidats_trouves_par_un_autre_nom_le_disent(rejeu):
    """« ingénieur » : 25 candidats (12 listés, « et 13 autres » : compte juste, mesuré le 07/10 soir), dont 11 qui ne
    portent le mot que dans un autre nom de leur fiche Onisep (actuaire par « ingénieur en assurances »). Le libellé
    disait « dont le nom contient ces mots », et le modèle l'a recopié (P3 Q8.1). Chaque ligne non marquée doit porter
    les mots dans son libellé ; chaque ligne marquée, non."""
    from src.v2 import metiers as mt
    from src.v2.pipeline import EtatConversation
    t, _ = tour_rejoue(rejeu, 3, "Q8")
    (archive,) = [o for o in t["outils"] if o["arguments"] == {"metier": "ingénieur"}]
    assert "Métiers reliés dont le nom contient ces mots :" in archive["texte"] and "(et 13 autres)" in archive["texte"]
    r = rejeu.outils.executer("metiers", json.dumps({"metier": "ingénieur"}), EtatConversation())
    # Lot 1 éco-gestion : 36 candidats (12 listés, « et 24 autres »), les métiers des mentions éco relues en 13393
    # (acheteur, analyste financier...) portant « ingénieur » dans un autre nom ; les 12 premiers sont tous marqués.
    # Mesuré le 22/10 sur 83e045a43393 et 3bf1c42f6f27.
    # Mesuré le 27/10 sur la base L3 (d85f7f1d4d0c), train P1 (B219) : 126 candidats (12 listés, « et 114 autres »), autant que de métiers relus portant « ingénieu » dans un
    # de leurs noms (table des noms, compté à part) ; les 12 premiers restent tous marqués.
    assert mt.NOM_NON_EXACT.format(metier="ingénieur") in r.texte and "(et 114 autres)" in r.texte
    lignes = [lg[2:] for lg in r.texte.split("\n") if lg.startswith("- ")]
    marquees = [lg for lg in lignes if lg.endswith(mt.PAR_AUTRE_NOM)]
    assert len(lignes) == mt.MAX_CANDIDATS and len(marquees) == 12                    # 12 des 12 premiers, mesuré
    assert "actuaire" + mt.PAR_AUTRE_NOM in lignes
    for lg in lignes:
        assert ("ingénieu" in lg.lower().replace(mt.PAR_AUTRE_NOM, "")) == (lg not in marquees), lg
