"""Fiche d'école, variante B (ordre 2026-11-21-1625) : bloc `ecole` de `GET /v2/fiches` (src/api/fiche_ecole.py).

Le contrat (docs/catalogue/v3b/fiche_ecole_b/CONTRACT.md) est vérifié contre ses vecteurs, écrits par un script
indépendant du module (`extraire_vecteurs.py`) : même base, même sortie. Chaque garantie a son levier
`ORIENTIA_SABOTAGE_PROD`, qui la casse ; le contrôle de la garantie doit alors rougir, et le test l'exige.

Base : `V3B_BASE_CONSTRUITE`, sinon `data/processed/base_etape_c.sqlite`, lue en lecture seule, et seulement si son
empreinte est celle des vecteurs (sinon sauté, avec la raison : une autre base rendrait d'autres valeurs).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
from pathlib import Path

import pytest

from src.api import fiche_ecole as FE
from src.api import fiches as F

RACINE = Path(__file__).resolve().parents[2]
VECTEURS = json.loads((RACINE / "docs/catalogue/v3b/fiche_ecole_b/vecteurs.json").read_text(encoding="utf-8"))
SHA = VECTEURS["_origine"]["base_sha_fichier"]
BASE = Path(os.environ.get("V3B_BASE_CONSTRUITE") or RACINE / "data/processed/base_etape_c.sqlite")


def _sha_base() -> str | None:
    if not BASE.is_file():
        return None
    h = hashlib.sha256()
    with BASE.open("rb") as fh:
        for bloc in iter(lambda: fh.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()[:12]


_SHA_LOCAL = _sha_base()
avec_base = pytest.mark.skipif(_SHA_LOCAL != SHA, reason=f"base locale {_SHA_LOCAL} au lieu de {SHA} (vecteurs)")


@pytest.fixture()
def con(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    FE._charger.cache_clear()
    c = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    yield c
    c.close()
    FE._charger.cache_clear()


def _ecole(con, id_: str, base_sha: str | None = SHA) -> dict:
    return F.lire(con, [id_], base_sha=base_sha)["fiches"][0]["ecole"]


def test_le_fichier_est_dans_l_image_et_tire_de_la_base_des_vecteurs():
    from tests.api.test_image_fichiers import hors_image
    chemin = str(FE.REF.relative_to(RACINE))
    assert hors_image({chemin}, (RACINE / "Dockerfile").read_text(), (RACINE / ".dockerignore").read_text()) == []
    assert not chemin.startswith("src/v2/"), "hors de src/v2 : src_v2_sha ne bouge pas"
    ref = json.loads(FE.REF.read_text(encoding="utf-8"))
    assert ref["_origine"]["base_sha_fichier"] == SHA
    assert len(ref["fiches"]) == 379
    assert {e["prix"]["statut"] for e in ref["fiches"].values()} == {"total", "partiel", "fourchette", "premiere_annee", "non_publie"}


@avec_base
@pytest.mark.parametrize("v", VECTEURS["vecteurs"], ids=lambda v: v["id"])
def test_vecteurs_du_contrat(con, v):
    b = _ecole(con, v["id"])
    assert b["mode"] == "reference"
    # `prix.texte` (la phrase de la base) n'est pas dans l'oracle, qui lit la structure de l'Onisep.
    b = {**b, "prix": {k: x for k, x in b["prix"].items() if k != "texte"}}
    assert {k: b[k] for k in v["ecole"]} == v["ecole"]


@avec_base
def test_etendue_du_titre_reference_et_base_seule(con):
    ids = [r[0] for r in con.execute("SELECT id FROM valeur WHERE champ = 'ecole_cle'")]
    ref = [b["ecole"] for i in range(0, len(ids), 50) for b in F.lire(con, ids[i:i + 50], base_sha=SHA)["fiches"]]
    seul = [b["ecole"] for i in range(0, len(ids), 50) for b in F.lire(con, ids[i:i + 50], base_sha="autre")["fiches"]]
    assert len(ref) == len(seul) == 379
    # Mesures du 21/11 (conception, sections 1 et 3) : 217 titres typés avec le fichier, 155 sans lui.
    assert sum(1 for b in ref if b["titre"]["type"]) == 217
    assert sum(1 for b in seul if b["titre"]["type"]) == 155
    assert {b["mode"] for b in seul} == {"base_seule"} and all(b["niveau"] is None and b["titre"]["intitule"] is None for b in seul)
    assert not any("BBA" in b["titre"]["libelle"] for b in ref)


def _garde_tient(con) -> bool:
    b = _ecole(con, "psup:26156", base_sha="0123456789ab")
    return b["mode"] == "base_seule" and b["titre"]["intitule"] is None


@avec_base
def test_garde_d_empreinte_et_son_levier(con, monkeypatch):
    assert _garde_tient(con)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fiche_ecole_sans_garde")
    assert not _garde_tient(con)


def _cle_verifiee(con, monkeypatch) -> bool:
    ref = json.loads(FE.REF.read_text(encoding="utf-8"))
    ref["fiches"]["psup:26156"]["cle"] = "AF.0|0000000X"
    monkeypatch.setattr(FE, "reference", lambda: {**ref, "_sha": "test"})
    return _ecole(con, "psup:26156")["mode"] == "base_seule"


@avec_base
def test_cle_d_ecole_verifiee_et_son_levier(con, monkeypatch):
    assert _cle_verifiee(con, monkeypatch)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fiche_ecole_cle_ignoree")
    assert not _cle_verifiee(con, monkeypatch)


@avec_base
def test_fiche_absente_du_fichier(con, monkeypatch):
    ref = json.loads(FE.REF.read_text(encoding="utf-8"))
    del ref["fiches"]["psup:26156"]
    monkeypatch.setattr(FE, "reference", lambda: {**ref, "_sha": "test"})
    assert _ecole(con, "psup:26156")["mode"] == "base_seule"
    assert _ecole(con, "psup:26129")["mode"] == "reference"


@avec_base
def test_fichier_absent_sans_erreur_et_son_levier(con, monkeypatch, tmp_path):
    monkeypatch.setattr(FE, "REF", tmp_path / "absent.json")
    FE._charger.cache_clear()
    assert _ecole(con, "psup:26156")["mode"] == "base_seule"
    assert FE.sante(SHA) == {"fichier": None, "actif": False}
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fiche_ecole_absent_plante")
    FE._charger.cache_clear()
    with pytest.raises(OSError):
        _ecole(con, "psup:26156")


@avec_base
def test_aucun_rncp_dans_valeur_et_son_levier(con, monkeypatch):
    ids = [r[0] for r in con.execute("SELECT id FROM valeur WHERE champ = 'ecole_cle'")]
    valeurs = lambda: [b["ecole"]["valeur"] for i in range(0, len(ids), 50) for b in F.lire(con, ids[i:i + 50], base_sha=SHA)["fiches"]]
    assert len(valeurs()) == 379 and not any(re.search(r"RNCP\d", x) for x in valeurs())
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "ecole_rncp_dans_valeur")
    assert sum(1 for x in valeurs() if re.search(r"RNCP\d", x)) == 379


@avec_base
def test_absence_jamais_zero_et_son_levier(con, monkeypatch):
    # psup:48261 : une porte « non communiqué par l'école », sans nombre (mesure du 21/11, seule de la base).
    nombres = lambda: [x["nombre"] for x in _ecole(con, "psup:48261")["places"]["voies"]]
    assert None in nombres() and 0 not in nombres()
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "ecole_absent_en_zero")
    assert None not in nombres() and 0 in nombres()


def test_sante_temoin_de_deploiement(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    FE._charger.cache_clear()
    s = FE.sante(SHA)
    assert s == {"fichier": FE.sha_fichier(FE.REF), "base_attendue": SHA, "actif": True}
    assert FE.sante("autre")["actif"] is False and FE.sante(None)["actif"] is False


@avec_base
def test_fiche_sans_ecole_cle_inchangee(con):
    f = F.lire(con, ["psup:25821"], base_sha=SHA)["fiches"][0]
    assert "ecole" not in f and "selon_ecole" not in f


@avec_base
def test_selon_ecole_garde_ses_lignes(con):
    f = F.lire(con, ["psup:26156"], base_sha=SHA)["fiches"][0]
    assert any(l.startswith("Que deviennent les 596 diplômés") for l in f["selon_ecole"]["lignes"])
    assert any("(RNCP40810)" in l for l in f["selon_ecole"]["lignes"]), "Claire garde ses phrases telles quelles"


@avec_base
def test_portes_entree_et_roles_v2(con):
    """Relecture E1, B1 et C9 : chaque porte dit son entrée (bac+N) et son rôle ; TBS (entrée après un bac+3) a sa porte AST2
    à l'entrée 3, et ses portes BCE à l'entrée 2 ; la part « Campus Paris » d'ISC est une part de sa porte (egalite_partie)."""
    tbs = {x["voie"]: x for x in _ecole(con, "univ:ea785331ae9")["places"]["voies"]}
    assert tbs["Concours propre AST2"]["entree_bac_plus"] == 3 and tbs["BCE"]["entree_bac_plus"] == 2
    assert tbs["Concours international"]["internationale"] is True
    isc = {x["voie"]: x for x in _ecole(con, "psup:51917")["places"]["voies"]}
    assert isc["Campus Paris"]["role"] == "egalite_partie" and isc["Concours propre"]["role"] == "egalite"


@avec_base
def test_reference_juridique_hors_de_la_phrase(con):
    """Relecture E2, C10 : « (Code de l'éducation, D. 613-38 à D. 613-45) » sort de la phrase et va en `valeur_reference`
    (140 fiches, mesure du 21/11)."""
    ids = [r[0] for r in con.execute("SELECT id FROM valeur WHERE champ = 'ecole_cle'")]
    bs = [b["ecole"] for i in range(0, len(ids), 50) for b in F.lire(con, ids[i:i + 50], base_sha=SHA)["fiches"]]
    assert not any("Code de l'éducation" in b["valeur"] for b in bs)
    assert sum(1 for b in bs if b["valeur_reference"]) == 140


@avec_base
def test_repli_du_titre_et_precision(con):
    assert _ecole(con, "psup:12043")["titre"]["libelle"].startswith("Diplôme d'école visé par l'État, ")
    assert _ecole(con, "psup:51917")["titre"]["precision"] == "Parcours Sport-Etudes (Football)"


@avec_base
def test_gratuite_lue_dans_la_base(con):
    """Relecture E1, C6 : la gratuité vient de la base (`cout.gratuit_*`, 20 fiches), comme la phrase de Claire."""
    assert _ecole(con, "psup:26268")["prix"]["gratuit_apprentissage"] == "en_apprentissage"
    assert _ecole(con, "psup_app:48138")["prix"]["gratuit_apprentissage"] == "pour_l_apprenti"
    ids = [r[0] for r in con.execute("SELECT id FROM valeur WHERE champ = 'ecole_cle'")]
    bs = [b["ecole"] for i in range(0, len(ids), 50) for b in F.lire(con, ids[i:i + 50], base_sha=SHA)["fiches"]]
    assert sum(1 for b in bs if b["prix"] and b["prix"]["gratuit_apprentissage"]) == 20


@avec_base
@pytest.mark.parametrize("levier", ["ecole_porte_sans_annee", "ecole_code_dans_valeur", "ecole_delivre_ignore"])
def test_leviers_v2_font_rougir_les_vecteurs(con, monkeypatch, levier):
    """Chaque mécanisme de la version 2 a son levier : sous lui, au moins un vecteur du contrat n'est plus rendu."""
    def ecarts() -> int:
        n = 0
        for v in VECTEURS["vecteurs"]:
            b = _ecole(con, v["id"])
            b = {**b, "prix": {k: x for k, x in b["prix"].items() if k != "texte"}}
            n += {k: b[k] for k in v["ecole"]} != v["ecole"]
        return n
    assert ecarts() == 0
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", levier)
    assert ecarts() > 0


@avec_base
def test_precision_track_et_cursus_v3(con):
    """Contre-relecture R3 (21/11) : « track » et « cursus » sont des parcours ; la parenthèse reste entière. 27 fiches."""
    assert _ecole(con, "psup:50683")["titre"]["precision"] == "European track"
    assert _ecole(con, "psup:50586")["titre"]["precision"] == "cursus francophone"
    assert _ecole(con, "psup:52355")["titre"]["precision"].endswith("(Parcours Anglophone)")
    ref = json.loads(FE.REF.read_text(encoding="utf-8"))
    assert sum(1 for e in ref["fiches"].values() if e["precision"]) == 27


@avec_base
def test_arrondi_par_an_a_la_demi_centaine_superieure(con):
    """Contre-relecture E1 N3 : 28 900 € sur 2 ans font 14 450, arrondi à 14 500 (et non 14 400, arrondi au pair)."""
    assert _ecole(con, "univ:e622e70ead2")["prix"]["par_an_eur"] == 14500



@avec_base
def test_delivre_par_v3_chaque_phrase_de_la_base_suit_le_gabarit(con):
    """B571 (contrat version 3, ordre 2026-11-24-0720) : chaque `ecole_delivre_par` de la base se lit (aucune phrase
    perdue en silence), et compte attendu : 8 fiches sur 6c6761484548 (une preuve sur zéro fiche ne prouve rien)."""
    from src.v2 import rendu_v3b as R
    phrases = con.execute("SELECT id, valeur_texte FROM valeur WHERE champ = 'ecole_delivre_par'").fetchall()
    assert len(phrases) == 8
    assert [i for i, t in phrases if R.delivreur(t) is None] == []
    for i, _ in phrases:
        b = _ecole(con, i)
        assert b["delivre_par"] and b["titre"]["libelle"].lower().endswith(f"délivré par {b['delivre_par']['nom']}".lower()), i


# ── B733 (29/11) : la référence suit la base que le code attend ───────────────────────────────────────────────────────
def _suit_la_base(origine: dict, attendu: dict) -> bool:
    return origine.get("base_sha_fichier") == attendu["base_sha256"][:12]


def test_reference_et_vecteurs_tires_de_la_base_attendue_par_le_code():
    """Mesure du 29/11 (lot B733) : la base neuve 9956b97769a3 servie avec une référence tirée de 6c6761484548 éteint la
    fiche d'école sans erreur (`fiche_ecole._entree`) et fait SAUTER 40 tests de ce fichier ; rien ne comparait la
    référence à `ATTENDU`, l'empreinte que le code exige de la base servie. Ce test ne dépend d'aucune base locale."""
    from src.api import v2 as sv2
    ref = json.loads(FE.REF.read_text(encoding="utf-8"))
    assert _suit_la_base(ref["_origine"], sv2.ATTENDU) and _suit_la_base(VECTEURS["_origine"], sv2.ATTENDU)
    # Le contrôle sait échouer : une référence tirée d'une autre base est refusée.
    assert not _suit_la_base({**ref["_origine"], "base_sha_fichier": "6c6761484548"}, sv2.ATTENDU)
