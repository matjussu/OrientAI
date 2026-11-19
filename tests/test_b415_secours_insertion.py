"""B415 (15/11) : le secours « fiches » (réponse sans modèle à l'échéance, `Pipeline._secours`) citait le taux d'emploi
sans sa population, puis les sortants et les poursuivants sur deux lignes à part : la juxtaposition que la ligne de
l'outil évite depuis le libellé accepté par Matteo (11372, `outils._chiffres_insertion`). Mesure à blanc du 15/11 sur les
bancs v2 : 39 phrases distinctes de ce secours sur 55 relevés vrais (`docs/memoire/mesures/MESURE-B415.md` de la branche
feat/memoire-eleve). Le secours reprend désormais la phrase à paire par la même fonction, jamais par un texte retapé.

Exemple réel : la fiche psup:44399 (EPITA) d'un tour servi par ce secours au banc v2c du 26/09, lue dans sa trace."""
from __future__ import annotations

import json
from pathlib import Path

from src.v2.outils import _chiffres_insertion, valeurs_parts_insersup
from src.v2.pipeline import _chiffres_du_secours

RACINE = Path(__file__).resolve().parents[1]
TRACE = RACINE / "results/multiversion/2026-09-26_v2c/v2c__vertical.jsonl"


def _valeurs_reelles(fid: str = "psup:44399") -> list[dict]:
    for ligne in TRACE.read_text(encoding="utf-8").splitlines():
        r = json.loads(ligne)
        if r["id"] == "V-INF-05" and r["turn"] == 1 and (r.get("trace") or {}).get("secours") == "fiches":
            return [v for o in r["trace"]["outils"] if o["nom"] in ("lire_fiche", "comparer")
                    for v in (o.get("valeurs") or []) if v["id"] == fid]
    raise AssertionError("tour de secours du banc v2c introuvable")


def test_le_secours_dit_la_population_du_taux_par_la_phrase_validee():
    valeurs = _valeurs_reelles()
    ins = {v["cle"].split(".", 1)[1]: v["valeur"] for v in valeurs if v["cle"].startswith("insertion.")}
    assert {"effectif_sortants", "effectif_poursuivants"} <= set(ins)         # une ligne à paire
    attendue = ("Insertion (InserSup, promotion 2024, INGENIEUR DIPLOME DE L'ECOLE POUR L'INFORMATIQUE ET LES TECHNIQUES "
                "AVANCEES) : " + " ; ".join(_chiffres_insertion(ins)))
    lignes = _chiffres_du_secours(valeurs)
    assert attendue in lignes
    # Relecture d'affichage V3b, option A de Matteo (15782, 18/11) : la ligne commence par les trois parts des diplômés
    # suivis (la phrase de 11372, « sur lesquels porte le taux d'emploi », est remplacée), par la même fonction.
    assert attendue.split(" : ", 1)[1].startswith("Que deviennent les 533 diplômés suivis, 12 mois après : ")
    assert not [x for x in lignes if x.startswith("Insertion, ")]           # plus de taux ni d'effectif isolés
    assert sum("Insertion" in x for x in lignes) == 1


def test_les_autres_chiffres_du_secours_ne_changent_pas():
    valeurs = _valeurs_reelles()
    autres = [v for v in valeurs if not v["cle"].startswith("insertion.")]
    assert [x for x in _chiffres_du_secours(valeurs) if not x.startswith("Insertion")] == _chiffres_du_secours(autres)


def test_sans_paire_le_secours_d_avant():
    """Une ligne sans les deux effectifs garde ses lignes d'avant : la phrase à paire n'a rien à dire."""
    valeurs = [v for v in _valeurs_reelles() if v["cle"] != "insertion.effectif_poursuivants"]
    lignes = _chiffres_du_secours(valeurs)
    assert any(x.startswith("Insertion, taux d'emploi salarié en France à 12 mois") for x in lignes)
    assert not any("sur lesquels porte" in x for x in lignes)


def test_levier_etablissement_taux_seul_rougit_le_secours(monkeypatch):
    """Levier du point 2 (`ORIENTIA_SABOTAGE_V2=etablissement_taux_seul`) : les trois parts disparaissent aussi du secours,
    puisqu'il passe par la même fonction ; il retombe sur la phrase à paire d'avant. (Avant le point 2, ce test posait le
    levier `effectifs_juxtaposes` sur la phrase à paire, qui n'est plus écrite quand les parts le sont : il serait resté
    vert sans rien vérifier.)"""
    assert any("Que deviennent les" in x for x in _chiffres_du_secours(_valeurs_reelles()))
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "etablissement_taux_seul")
    lignes = _chiffres_du_secours(_valeurs_reelles())
    assert not any("Que deviennent les" in x for x in lignes)
    assert any("sur lesquels porte le taux d'emploi" in x for x in lignes)


def test_les_chiffres_de_la_ligne_restent_adosses_et_bien_nommes(monkeypatch):
    """Le secours se recompte (`Pipeline._fin`) : aucun chiffre de la nouvelle ligne n'est non adossé ni mal nommé, et
    elle adosse au moins ce que les lignes d'avant adossaient (mesuré le 15/11 sur cette fiche : avant, les trois taux ;
    après, les trois taux et les 508 sortants ; les 25 poursuivants ne sont lus comme un effectif ni avant ni après)."""
    from src.v2 import pipeline as pl
    from src.v2 import verificateur as vf
    # Point 2 (option A) : lire_fiche déclare désormais les trois parts et l'effectif suivi (valeurs_parts_insersup) ; la
    # trace de septembre ne les a pas, on les ajoute comme lire_fiche les produit aujourd'hui.
    brutes = _valeurs_reelles()
    ins = {v["cle"].split(".", 1)[1]: v["valeur"] for v in brutes if v["cle"].startswith("insertion.")}
    valeurs = brutes + valeurs_parts_insersup(ins, "psup:44399")
    (ligne,) = [x for x in _chiffres_du_secours(valeurs) if x.startswith("Insertion")]
    v = pl.verifier(ligne, valeurs)
    assert v["non_adosses"] == [] and vf.mal_nommes(ligne, v["adosses"], valeurs) == []
    monkeypatch.setattr(pl, "_insertion_a_paire", lambda par_notion: None)            # le secours d'avant
    avant = "\n".join(x for x in _chiffres_du_secours(valeurs) if x.startswith("Insertion"))
    cles = lambda r: {(a["valeur"], a["unite"]) for a in r["adosses"]}                  # noqa: E731
    # Le taux à 12 mois n'est plus écrit (décision 15782 : jamais un taux seul en tête) ; tout le reste de ce qu'adossait
    # la ligne d'avant l'est encore, et les trois parts et l'effectif suivi le sont en plus.
    t12 = {(float(ins["taux_emploi_salarie_fr_12m"]), "pct")}
    parts = {(x["valeur"], x["unite"]) for x in valeurs_parts_insersup(ins, "psup:44399")}
    assert cles(pl.verifier(avant, valeurs)) - t12 <= cles(v) and (508.0, "effectif") in cles(v) and parts <= cles(v)
