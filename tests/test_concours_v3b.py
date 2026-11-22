"""V3b : fiches des concours communs (décision 14 de Matteo, option B ; `src/collect/concours_v3b.py`). Règle de
rattachement écrite, contrôle T-V3B-CONCOURS et son levier `concours_compte_large`, rendu de la fiche."""
from __future__ import annotations

import json
import sqlite3

from src.collect import concours_v3b as K
from src.collect import controles_v3b as C
from src.v2 import rendu_v3b as R

T = C.tables()


def base(fiches) -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE noeud (noeud_id TEXT, type_noeud TEXT, libelle TEXT, type_formation TEXT, formation_id TEXT, "
                "cree_par_regle TEXT, attributs_json TEXT)")
    con.execute("CREATE TABLE valeur (id TEXT, champ TEXT, session TEXT, valeur_num NUMERIC, valeur_texte TEXT, statut TEXT)")
    noeuds, _ = K.lignes_sqlite(fiches)
    con.executemany("INSERT INTO noeud VALUES (?, ?, ?, ?, ?, ?, ?)", [tuple(n.values()) for n in noeuds])
    return con


def test_huit_banques_et_la_regle(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_C", raising=False)
    f = {x["cle"]: x for x in K.construire()}
    assert len(f) == 8                                   # annexe 1 : Ecricome y a trois entrées
    assert any(n["libelle"] == "Passerelle Bachelor" for n in f["passerelle"]["non_comptees"])
    n_bachelor = next(n["n"] for n in f["passerelle"]["non_comptees"] if n["libelle"] == "Passerelle Bachelor")
    assert n_bachelor not in {e["n"] for e in f["passerelle"]["ecoles"]}
    assert any("total écrit" in n["raison"] for n in f["sesame"]["non_comptees"])     # le 1 072 d'emlyon
    assert f["sesame"]["places"] == sum(e["places"] for e in f["sesame"]["ecoles"])


def test_controle_vert_puis_levier_rouge(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_C", raising=False)
    assert C.t_concours(base(K.construire()), T, {}) == []
    monkeypatch.setenv("ORIENTIA_SABOTAGE_C", "concours_compte_large")
    assert C.t_concours(base(K.construire()), T, {})
    monkeypatch.delenv("ORIENTIA_SABOTAGE_C")


def test_absence_rougit_sur_une_vraie_construction():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE noeud (noeud_id TEXT, type_noeud TEXT, attributs_json TEXT)")
    assert len(C.t_concours(con, T, {}, None)) == 8


def test_rendu_de_la_fiche(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    f = {x["cle"]: x for x in K.construire()}
    t = R.fiche_concours(f["passerelle"])
    assert "concours commun à plusieurs écoles" in t and K.PHRASE_ANNEXE1 in t and R.EPREUVES in t
    assert "« Passerelle Bachelor » (230 places, le document ne dit pas que c'est le Concours Passerelle)" in t


def test_cas_du_test_d_acces_ecrits():
    cas = json.loads(open("docs/catalogue/v3b/acces/cas_concours.json", encoding="utf-8").read())["cas"]
    assert {c["vise"] for c in cas} == {f["id"] for f in K.construire()}
    assert len(cas) == 16


def test_un_nom_de_banque_qui_est_un_mot_courant_n_est_alias_qu_avec_concours(monkeypatch):
    """« ACCÈS » nu rendait `concours:acces` à « licence accès santé droit » (mesure du 19/11, test_a5 de test_pass_las
    rouge sur 459f982c). Témoin rouge : MOTS_COURANTS vidé, l'alias nu revient."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_C", raising=False)
    f = {x["cle"]: x for x in K.construire()}
    assert K.alias(f["acces"]) == ["concours ACCÈS"]
    assert all(" acces " not in f" {K.plat(a)} " or K.plat(a).startswith("concours") for x in f.values() for a in K.alias(x))
    monkeypatch.setattr(K, "MOTS_COURANTS", set())
    assert "ACCÈS" in K.alias(f["acces"])


def test_phrase_du_total_partiel_garde_sa_ponctuation(monkeypatch):
    """Contre-relecture du 19/11 (S-06, F-16, F-17) : les virgules de la phrase disparaissaient avec les séparateurs de
    milliers. Témoin rouge : levier virgules_mangees."""
    p = {"annee_tarif": 2026, "total": 17800}
    monkeypatch.delenv("ORIENTIA_SABOTAGE_C", raising=False)
    assert C.phrase_couverture(p, 3, 2, 8900) == ("8 900 euros par an (selon l'Onisep, tarif 2026) ; le total publié, "
                                                   "17 800 euros, ne couvre que 2 années sur les 3 du cursus")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_C", "virgules_mangees")
    assert "(selon l'Onisep, tarif" not in C.phrase_couverture(p, 3, 2, 8900)


def test_raison_d_insertion_vraie_de_la_formation():
    from src.collect import jargon
    from src.collect.insertion import RAISON_SANS_STATISTIQUE
    assert "cette formation" in RAISON_SANS_STATISTIQUE and "type" not in RAISON_SANS_STATISTIQUE
    assert jargon.causes(RAISON_SANS_STATISTIQUE) == [] and jargon.mots_internes(RAISON_SANS_STATISTIQUE) == []


def test_t_prix_un_an_sans_moyenne():
    """A4 (19/11) : sur un cursus d'un an, le prix publié tel quel. Témoin rouge : la forme d'avant (13 000 pour 12 500)."""
    t = {"actions": {"k": {"prix": {"statut": "total", "total": 12500, "duree": 1, "annee_tarif": 2026}, "duree_ans": 1}}}
    juste = {"ecole_cle": (None, "k"), "ecole_prix": (12500, "12 500 euros pour 1 an (selon l'Onisep, tarif 2026)")}
    avant = {"ecole_cle": (None, "k"), "ecole_prix_total": (12500, None),
             "ecole_prix": (13000, "12 500 euros pour les 1 an (selon l'Onisep, tarif 2026), soit environ 13 000 euros "
                                   "par an en moyenne (le total divisé par 1)")}
    assert C.t_prix(None, t, {"univ:e1": juste}) == []
    assert C.t_prix(None, t, {"univ:e1": avant})
