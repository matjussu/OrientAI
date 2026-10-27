"""Banc de recette du 12/10 (ordre 2026-10-12-1748) : la version v2i du lanceur démarre seulement sur les empreintes
d'ATTENDU (la garde de la prod, `src.api.v2.verifier_empreintes`), le garde du budget compte le coût facturé, et la
réserve par conversation est tenue. Chaque garantie a son levier (règle 9). Zéro réseau, aucun modèle appelé."""
import json

import pytest

from src.api import v2 as sv2
from src.eval.multiversion import lanceur

RACINE = sv2.RACINE
BASE = RACINE / "data/processed/base_etape_c.sqlite"


@pytest.fixture
def v2i_env(monkeypatch):
    monkeypatch.setattr(sv2, "VERSION", "v2i")
    for k in ("ORIENTIA_SABOTAGE_PROD", "ORIENTIA_SABOTAGE_V2", "ORIENTIA_BASE_C_PATH"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("MISTRAL_API_KEY", "cle-factice-jamais-appelee")


def _construire():
    from src.eval.multiversion.versions.v2i import V2I
    return V2I()


def test_v2i_refuse_une_base_qui_n_est_pas_celle_mesuree(v2i_env, tmp_path, monkeypatch):
    fausse = tmp_path / "base_etape_c.sqlite"
    fausse.write_bytes(b"pas la base mesuree")
    monkeypatch.setenv("ORIENTIA_BASE_C_PATH", str(fausse))
    with pytest.raises(sv2.V2Indisponible, match="base_sha256"):
        _construire()


def test_levier_empreinte_ignoree_fait_passer_la_fausse_base(v2i_env, tmp_path, monkeypatch):
    """Témoin du test précédent : la garde coupée par le levier de la prod, la même fausse base n'est plus refusée pour
    son empreinte (elle échoue plus loin, ou pas du tout). Le refus mesuré ci-dessus vient donc bien de la garde."""
    fausse = tmp_path / "base_etape_c.sqlite"
    fausse.write_bytes(b"pas la base mesuree")
    monkeypatch.setenv("ORIENTIA_BASE_C_PATH", str(fausse))
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "empreinte_ignoree")
    try:
        _construire()
    except sv2.V2Indisponible as e:
        assert "base_sha256" not in str(e)
    except Exception:  # noqa: BLE001 - la fausse base casse plus loin (lecture SQLite) : la garde l'a laissée passer
        pass


def test_v2i_refuse_une_autre_version_servie(v2i_env, monkeypatch):
    monkeypatch.setattr(sv2, "VERSION", "v2h")
    with pytest.raises(SystemExit, match="v2i"):
        _construire()


@pytest.mark.skipif(not BASE.exists(), reason="base C absente (hors git)")
def test_la_v2i_ne_demarre_plus_sur_ce_code(v2i_env):
    """Lot v2 (ordre 2026-10-13-1305) : ce code sert la v2j ; la v2i exige le code de la prod v1.1-fiches (43f463190956)
    et refuse de démarrer au lieu de servir sous son nom un code modifié depuis (B1)."""
    with pytest.raises(sv2.V2Indisponible, match="43f463190956"):
        _construire()


@pytest.mark.skipif(not BASE.exists(), reason="base C absente (hors git)")
def test_empreintes_de_la_v2q_egales_a_attendu(monkeypatch):
    """Sur la vraie base : la version v2q du lanceur démarre et ses empreintes sont celles d'ATTENDU_V2Q, une par une ;
    la v2p, dont le code a changé (v2q), refuse de démarrer, comme la v2l."""
    monkeypatch.setattr(sv2, "VERSION", "v2q")
    for k in ("ORIENTIA_SABOTAGE_PROD", "ORIENTIA_SABOTAGE_V2", "ORIENTIA_BASE_C_PATH", "ORIENTIA_SABOTAGE_ROUTEUR"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("MISTRAL_API_KEY", "cle-factice-jamais-appelee")
    from src.eval.multiversion.versions.v2l import V2L
    from src.eval.multiversion.versions.v2p import V2P
    from src.eval.multiversion.versions.v2q import V2Q
    if sv2._sha256_fichier(BASE) != sv2.ATTENDU_V2Q["base_sha256"]:
        pytest.skip("la base locale n'est pas la base de la v2q mesurée")
    e = V2Q().empreinte()
    assert e["version"] == "v2q" and e["prompt"] == "v8"
    for k in ("src_v2_sha", "prompt_fichier_sha", "corpus_sha"):
        assert e[k] == sv2.ATTENDU_V2Q[k], k
    assert e["base_sha_fichier"] == sv2.ATTENDU_V2Q["base_sha256"][:12]
    monkeypatch.setattr(sv2, "VERSION", "v2p")
    with pytest.raises(sv2.V2Indisponible, match="1fdc4860dbb1"):
        V2P()
    monkeypatch.setattr(sv2, "VERSION", "v2l")
    with pytest.raises(sv2.V2Indisponible, match="d10e3f72768e"):
        V2L()


def test_v2j_refuse_une_autre_version_servie(monkeypatch):
    monkeypatch.setattr(sv2, "VERSION", "v2i")
    from src.eval.multiversion.versions.v2j import V2J
    with pytest.raises(SystemExit, match="v2j"):
        V2J()


def test_arret_p6_au_dela_de_10_pour_cent_d_erreurs():
    from src.eval.multiversion.versions.v2i import V2I
    tours = [{"id": f"c{i}", "turn": 0, "error": "x" if i < 7 else None} for i in range(79)]
    assert V2I.arret(tours) is None                          # 7 sur 79 : 8,9 %
    tours[7]["error"] = "x"
    assert "erreur technique" in V2I.arret(tours)            # 8 sur 79 : 10,1 %
    assert V2I.arret([{"id": "c", "turn": 0, "error": None, "trace": {"garantie_adosses": False}}]) is None


# ───────────────────────── garde du budget : coût facturé et réserve ─────────────────────────

class Facturee:
    """Tour au tarif plein 0,0184 USD (10 000 tokens d'entrée à 1,4, 1 000 de sortie à 4,4), facturé 0,009."""
    nom = "facturee"
    fils = 1
    modeles = ["zai-glm-5-3"]
    GARDE_FACTUREE = True

    def __init__(self, facture=0.009):
        self.facture = facture

    def empreinte(self):
        return {"x": 1}

    def ask(self, question, history):
        return {"reponse": "r", "sources": [], "source_positions": [], "modele": "zai-glm-5-3",
                "usage": {"zai-glm-5-3": {"entree": 10_000, "sortie": 1_000, "non_mesures": 0}},
                "cout_facture_usd": self.facture}


@pytest.fixture
def resultats(tmp_path, monkeypatch):
    monkeypatch.setattr(lanceur, "RESULTATS", tmp_path)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_LANCEUR", raising=False)
    return tmp_path


PLAFOND = {"openai": 9.5, "mistral": 0.80}   # 67 tours : 0,603 facturé, 1,2328 au tarif plein


def test_garde_facture_joue_tout_sous_le_plafond(resultats):
    stats = lanceur.jouer(Facturee(), "lot0", "t", log=lambda *_: None, plafonds=PLAFOND)
    budget = json.loads((resultats / "t/budget.json").read_text())
    assert stats["arret"] is None and stats["tours_joues"] == 67
    assert round(budget["depense_usd"]["mistral"], 6) == round(67 * 0.009, 6)
    assert stats["cout_facture_usd"] == round(67 * 0.009, 6) and stats["garde"] == "facture"


def test_levier_garde_tarif_plein_arrete_avant_la_fin(resultats, monkeypatch):
    """Témoin : le garde remis au tarif plein, le même banc s'arrête sous le même plafond (le test précédent mesure donc
    bien le garde facturé, pas un plafond trop large)."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_LANCEUR", "garde_tarif_plein")
    stats = lanceur.jouer(Facturee(), "lot0", "t", log=lambda *_: None, plafonds=PLAFOND)
    assert stats["arret"] and stats["restantes"] > 0


def test_tour_sans_cout_facture_arrete_le_lanceur(resultats):
    stats = lanceur.jouer(Facturee(facture=None), "lot0", "t", log=lambda *_: None, plafonds=PLAFOND)
    assert "sans usage mesuré" in stats["arret"]


def test_reserve_par_conversation_tenue(resultats):
    """Réserve 0,5 sous un plafond de 0,8 : le garde s'arrête dès que dépensé + 0,5 dépasserait 0,8 ; il décide avant
    chaque conversation, donc la dernière lancée peut ajouter au plus une conversation (3 tours au plus au lot 0)."""
    stats = lanceur.jouer(Facturee(), "lot0", "t", log=lambda *_: None, plafonds=PLAFOND,
                          reserves={"mistral": 0.5})
    budget = json.loads((resultats / "t/budget.json").read_text())
    assert stats["arret"] and budget["depense_usd"]["mistral"] <= 0.30 + 3 * 0.009 + 1e-9


def test_temoin_sans_reserve_le_meme_banc_va_plus_loin(resultats):
    lanceur.jouer(Facturee(), "lot0", "t", log=lambda *_: None, plafonds=PLAFOND)
    assert json.loads((resultats / "t/budget.json").read_text())["depense_usd"]["mistral"] > 0.30 + 3 * 0.009


# ───────────────────────── juge : cartes figées (lecture S) et cartes du jour (lecture A) ─────────────────────────

def _cartes_figees(tmp_path, sans=None):
    from src.eval.multiversion.mesures import EXPOSITION
    expo = json.loads(EXPOSITION.read_text(encoding="utf-8"))["conversations"]
    cartes = {cid: f"FIGEE {cid}" for cid, c in expo.items() if c["exposees"] and cid != sans}
    p = tmp_path / "cartes.json"
    p.write_text(json.dumps({"cartes": cartes}), encoding="utf-8")
    return p


def test_cartes_figees_refusent_une_conversation_a_fiches_manquante(tmp_path):
    from src.eval.multiversion import juge
    with pytest.raises(SystemExit, match="V-INF-01"):
        juge.charger_cartes_figees(_cartes_figees(tmp_path, sans="V-INF-01"))


def test_preparer_cartes_figees_et_cartes_du_jour_par_version(tmp_path, monkeypatch):
    from src.eval.multiversion import juge
    monkeypatch.setattr(juge, "RESULTATS", tmp_path)
    monkeypatch.setattr(juge, "_cartes_vertical", lambda: {"V-INF-01": ["DUJOUR V-INF-01"]})
    # Le banc vertical vit hors dépôt (lanceur.BANCS) : absent du runner, il faisait échouer la CI de #261 (run
    # 38274403586, FileNotFoundError). Le test ne lit que l'item V-INF-01 : un banc factice suffit, les autres sont lus.
    vrai = lanceur.charger_banc
    monkeypatch.setattr(lanceur, "charger_banc", lambda b: ([{"id": "V-INF-01", "persona": "p", "tags": []}], "f")
                        if b == "vertical" else vrai(b))
    tag = tmp_path / "t"
    tag.mkdir()
    rec = {"id": "V-INF-01", "turn": 0, "question": "q", "history": [], "answer": "réponse", "error": None}
    for v in ("s", "a"):
        (tag / f"{v}__vertical.jsonl").write_text(json.dumps(rec) + "\n", encoding="utf-8")
    juge.preparer("t", "g", ("vertical",), "jj", True, _cartes_figees(tmp_path), ("a",))
    mapping = json.loads((tag / "jj/label_mapping.json").read_text())
    prompts = {mapping[t["oid"]]["version"]: t["prompt"] for t in json.loads(
        (tag / "jj/lots/vertical_001.json").read_text())["taches"]}
    assert "FIGEE V-INF-01" in prompts["s"] and "DUJOUR" not in prompts["s"]
    assert "DUJOUR V-INF-01" in prompts["a"] and "FIGEE" not in prompts["a"]
