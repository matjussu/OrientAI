"""Contrôle d'artefacts après le 1er tour (règle de Matteo 13779), éprouvé sur des tours réellement joués par les
versions servies au banc (v2s : éclaireur P2 du 29/10 ; v2r : recette P1 du 28/10), puis sur leurs copies abîmées."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from src.eval.multiversion import artefacts as af

RACINE = Path(__file__).resolve().parents[2]
JOUES = {"v2s": RACINE / "results/demo/2026-10-29-p2-eclaireur/reponses_eclaireur_p2_v2s.json",
         "v2r": RACINE / "results/multiversion/2026-10-28_recette_v2r/reponses_recette_neuves_v2r.json"}


def _premier(version: str) -> dict:
    r = json.loads(JOUES[version].read_text(encoding="utf-8"))
    assert r["version"] == version
    return dict(r, conversations=[dict(r["conversations"][0], tours=r["conversations"][0]["tours"][:1])])


@pytest.mark.parametrize("version", ["v2s", "v2r"])
def test_un_tour_reel_est_complet(version):
    assert af.manques(_premier(version)) == []


@pytest.mark.parametrize("version", ["v2s", "v2r"])
@pytest.mark.parametrize("abime, attendu", [
    (lambda t: t.update(reponse_rendue=""), "reponse_rendue vide"),
    (lambda t: t.update(appels_modele=[]), "appels_modele vide"),
    (lambda t: t.pop("outils"), "outils absent"),
    (lambda t: t.pop("cout_facture_usd"), "cout_facture_usd absent"),
])
def test_un_tour_abime_est_signale(version, abime, attendu):
    r = copy.deepcopy(_premier(version))
    abime(r["conversations"][0]["tours"][0])
    assert attendu in af.manques(r)


def test_aucun_tour_et_fichier_absent():
    assert af.manques({"conversations": []}) == ["aucun tour écrit"]
    assert af.controler(Path("/nexiste/pas.json")) == ["pas.json absent ou vide"]


def test_branche_arrete_au_deuxieme_tour_si_l_artefact_manque(tmp_path):
    class J:
        ICI = tmp_path
        appels = 0

        @staticmethod
        def coupe_avant_tour(*a, **k):
            J.appels += 1
            return False

    bon = _premier("v2s")
    (tmp_path / "reponses_x_v2s.json").write_text(json.dumps(bon), encoding="utf-8")
    af.brancher(J)
    assert J.coupe_avant_tour() is False and J.coupe_avant_tour() is False and J.appels == 2
    mauvais = copy.deepcopy(bon)
    mauvais["conversations"][0]["tours"][0]["reponse_rendue"] = ""
    (tmp_path / "reponses_x_v2s.json").write_text(json.dumps(mauvais), encoding="utf-8")
    af.brancher(J)
    J.coupe_avant_tour()
    with pytest.raises(af.ArtefactManquant, match="reponse_rendue vide"):
        J.coupe_avant_tour()


# ── Lanceur commun (vertical, lot v2) : enregistrements JSONL réels de la recette v2r du 28/10 ──────────────────────
def _conv_lanceur(fichier: str) -> list[dict]:
    lignes = [json.loads(x) for x in (RACINE / "results/multiversion/2026-10-28_recette_v2r" / fichier)
              .read_text(encoding="utf-8").splitlines() if x.strip()]
    premier = lignes[0]["id"]
    return [x for x in lignes if x["id"] == premier]


@pytest.mark.parametrize("fichier", ["v2r__vertical.jsonl", "v2r__lot_v2.jsonl"])
def test_lanceur_conversation_reelle_complete_puis_abimee(fichier):
    conv = _conv_lanceur(fichier)
    assert conv and af.manques_lanceur(conv) == []
    for abime, attendu in ((lambda t: t.update(answer=""), "answer vide"),
                           (lambda t: t.update(trace={}), "trace vide"),
                           (lambda t: t["trace"].pop("outils"), "trace.outils absent"),
                           (lambda t: t.pop("cout_facture_usd"), "cout_facture_usd absent")):
        c = copy.deepcopy(conv)
        abime(c[0])
        assert any(attendu in m for m in af.manques_lanceur(c)), attendu


def test_la_ligne_de_commande_active_le_controle():
    """Tout banc réel passe par `python -m src.eval.multiversion run` : le contrôle y est forcé, pas laissé au défaut."""
    texte = (RACINE / "src/eval/multiversion/__main__.py").read_text(encoding="utf-8")
    assert texte.count("controle_artefacts=True") == 1


def test_une_echeance_sans_appel_abouti_n_est_pas_un_artefact_manquant():
    """Rejeu D8 du 29/10, passe 1 : V-INF-04.1 (v2s) arrivé à l'échéance sans appel abouti a arrêté le banc à tort. Le
    même tour sans sa marque d'échéance reste signalé : l'exemption ne vaut que pour une échéance."""
    f = RACINE / "results/multiversion/2026-10-29_rejeu_v2s_d8_p1/v2s__vertical.jsonl"
    conv = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    conv = [x for x in conv if x["id"] == "V-INF-04"]
    t1 = next(x for x in conv if x["turn"] == 1)
    assert t1["trace"].get("echeance") and not t1["trace"].get("appels_modele")
    assert af.manques_lanceur(conv) == []
    sans = copy.deepcopy(conv)
    next(x for x in sans if x["turn"] == 1)["trace"].pop("echeance")
    assert any("appels_modele vide" in m for m in af.manques_lanceur(sans))


def test_version_sans_cerveau_v2_controlee_sans_les_champs_de_trace_v2():
    """16/11 : la 1re conversation de `chatgpt` a été arrêtée à tort (champs de trace du cerveau v2 absents). Pour une
    version sans ce cerveau, la réponse, l'usage et le coût facturé restent exigés ; les champs v2, non."""
    tour = {"id": "Q01", "turn": 0, "error": None, "answer": "réponse", "trace": {"modele_rendu": "gpt-5.5"},
            "usage": {"gpt-5.5": {"entree": 10, "sortie": 20}}, "cout_facture_usd": 0.04}
    assert af.manques_lanceur([tour], trace_v2=False) == []
    assert af.manques_lanceur([tour], trace_v2=True) != []          # la v2 garde toutes ses exigences
    assert af.manques_lanceur([{**tour, "answer": ""}], trace_v2=False) == ["Q01.0 : answer vide"]
