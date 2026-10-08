"""Cerveau v2, lot C (docs/cerveau/lotC/CONTRAT-lotC.md, décisions de Matteo 10846) : échéance du message et réponse
de secours (C1 = c, C2 = b), ex æquo au meilleur score (C4 = a), lexique d'absence (C5 = a), trace gardée en panne.

Chaque garantie a son test de sabotage (règle 9, levier ORIENTIA_SABOTAGE_V2) : la vérification qui la protège doit
rougir quand on la casse. Aucun test ne charge le .env ni n'appelle d'API ; le temps est une horloge factice. Les tests
qui lisent la base C sont sautés quand elle n'est pas construite (CI).
"""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

from src.base_c import outils as bc
from src.eval.multiversion import lanceur
from src.eval.multiversion.versions.v2c import V2C
from src.eval.multiversion.versions.v2e4 import V2E4
from src.v2 import verificateur as vf
from src.v2.outils import GROUPE_MAX, Outils, Resultat
from src.v2.pipeline import (ECHEANCE_S, SECOURS_FIN, SECOURS_RIEN, SECOURS_TETE, TIMEOUT_MS, EtatConversation,
                             PanneModele, Pipeline, _chiffres_du_secours)

VRAIE_BASE = Path(bc.BASE_DEFAUT)
base_requise = pytest.mark.skipif(not VRAIE_BASE.exists(), reason="base de l'étape C non construite")


# ── Doublures ─────────────────────────────────────────────────────────────────────────────
def _msg(texte="", appels=()):
    calls = [SimpleNamespace(id=f"c{i}", function=SimpleNamespace(name=n, arguments=json.dumps(a)))
             for i, (n, a) in enumerate(appels)]
    return SimpleNamespace(model="zai-glm-5-3", choices=[SimpleNamespace(
        message=SimpleNamespace(content=texte, tool_calls=calls or None), finish_reason="stop")])


DEPASSEMENT = httpx.ReadTimeout("The read operation timed out")


class Horloge:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class ModeleFaux:
    """Rend les réponses dans l'ordre ; une exception dans la liste est levée à son tour. `avance` fait passer le temps
    de l'horloge à chaque appel (secondes)."""

    def __init__(self, reponses, horloge=None, avance=0.0):
        self.reponses, self.recus, self.horloge, self.avance = list(reponses), [], horloge, avance
        self.chat = self

    def complete(self, **kw):
        self.recus.append(json.loads(json.dumps(kw, default=str)))
        if self.horloge:
            self.horloge.t += self.avance
        r = self.reponses.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


VALEURS = [
    {"valeur": 6.0, "unite": "pct", "id": "psup:36433", "cle": "taux_acces@2025", "source_id": "s",
     "portee": "formation", "libelle": "Taux d'accès"},
    {"valeur": 9.0, "unite": "pct", "id": "psup:36433", "cle": "taux_acces@2024", "source_id": "s",
     "portee": "formation", "libelle": "Taux d'accès"},
    {"valeur": 47.5, "unite": "pct", "id": "psup:36433", "cle": "passage_mmopk_1_ou_2_ans_national", "source_id": "s",
     "portee": "nationale", "libelle": "Passage en MMOPK en 1 ou 2 ans"},
    {"valeur": 60.0, "unite": "places", "id": "psup:36433", "cle": "places@2025", "source_id": "s",
     "portee": "formation", "libelle": "Places"},
]


class OutilsFaux:
    index: list = []
    par_id = {"psup:36433": {"intitule": "PASS option sciences infirmières", "etablissement": "Université de Lille",
                             "commune": "Lille"}}

    def __init__(self):
        self.executes = []

    def executer(self, nom, arguments, etat=None):
        self.executes.append(nom)
        return Resultat(texte="[psup:36433] taux d'accès 6 %", ids=["psup:36433"], valeurs=list(VALEURS))


class FiltreFaux:
    def classify(self, message, history=None):
        return SimpleNamespace(label="in_scope", via="faux", reason="test", pre_written_response=None)


def _pipeline(reponses, avance=0.0, **kw):
    h = Horloge()
    modele, outils = ModeleFaux(reponses, h, avance), OutilsFaux()
    sommeils = []

    def dormir(s):
        sommeils.append(s)
        h.t += s
    p = Pipeline(modele, outils=outils, classifieur=FiltreFaux(), sommeil=dormir, horloge=h, **kw)
    return p, modele, outils, sommeils


# ── C1 et C2 : échéance, pas de nouvel essai après un dépassement, secours ─────────────────
def _secours_apres_depassement():
    """Un appel d'outil, puis l'appel suivant dépasse le temps : une réponse de secours depuis la fiche lue, sans
    nouvel essai. Rend (pipeline, modèle, résultat)."""
    p, modele, _, _ = _pipeline([_msg(appels=[("lire_fiche", {"id": "psup:36433"})]), DEPASSEMENT])
    return p, modele, p.repondre("Le PASS de Lille ?", EtatConversation())


def test_depassement_donne_un_secours_adosse_sans_nouvel_essai():
    _, modele, r = _secours_apres_depassement()
    assert len(modele.recus) == 2                                  # pas de 3e ni de 4e appel
    t = r["trace"]
    assert t["secours"] == "fiches" and t["echeance"]["motif"].startswith("ReadTimeout")
    assert r["reponse"].startswith(SECOURS_TETE) and r["reponse"].endswith(SECOURS_FIN)
    assert "Université de Lille" in r["reponse"]
    assert "Taux d'accès (2025) : 6 %" in r["reponse"] and "9 %" not in r["reponse"]   # la plus récente seulement
    assert "Passage en MMOPK en 1 ou 2 ans (national) : 47,5 %" in r["reponse"]
    assert t["garantie_adosses"] is True and not t["verification_finale"]["non_adosses"]
    assert not t["verification_finale"]["mal_nommes"]


def test_sabotage_secours_absent_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "secours_absent")
    with pytest.raises(PanneModele):
        _secours_apres_depassement()


def test_echeance_pendant_la_reecriture_rend_le_brouillon_nettoye():
    p, modele, _, _ = _pipeline([
        _msg(appels=[("lire_fiche", {"id": "psup:36433"})]),
        _msg("Le taux d'accès est de 6 %. Il était de 12 % avant."),   # 12 % : non adossé, réécriture demandée
        DEPASSEMENT,
    ])
    r = p.repondre("question", EtatConversation())
    assert r["trace"]["secours"] == "brouillon" and len(modele.recus) == 3
    assert r["reponse"] == "Le taux d'accès est de 6 %." and r["trace"]["phrases_retirees"] == ["Il était de 12 % avant."]
    assert r["trace"]["garantie_adosses"] is True


def test_echeance_sans_rien_lu_dit_seulement_qu_il_faut_reposer():
    p, modele, _, _ = _pipeline([DEPASSEMENT])
    r = p.repondre("question", EtatConversation())
    assert r["reponse"] == f"{SECOURS_RIEN} {SECOURS_FIN}" and r["trace"]["secours"] == "vide"


def test_echeance_atteinte_avant_un_appel_ne_l_envoie_pas():
    """Chaque appel « prend » 70 s d'horloge : le 3e partirait après 140 s, il n'est pas envoyé."""
    lire = _msg(appels=[("lire_fiche", {"id": "psup:36433"})])
    p, modele, _, _ = _pipeline([lire, lire, _msg("jamais rendu")], avance=70.0)
    r = p.repondre("question", EtatConversation())
    assert len(modele.recus) == 2 and r["trace"]["secours"] == "fiches"
    assert r["trace"]["echeance"]["motif"] == "échéance atteinte avant l'appel"


def test_timeout_de_chaque_appel_egal_au_temps_restant():
    lire = _msg(appels=[("lire_fiche", {"id": "psup:36433"})])
    p, modele, _, _ = _pipeline([lire, _msg("Le taux d'accès est de 6 %.")], avance=50.0)
    p.repondre("question", EtatConversation())
    assert [m["timeout_ms"] for m in modele.recus] == [int(min(ECHEANCE_S, TIMEOUT_MS / 1000) * 1000), 70_000]


def test_attente_apres_erreur_qui_depasserait_l_echeance_donne_le_secours():
    """Une erreur 5xx se retente (5 puis 10 s), sauf si l'attente dépasse l'échéance."""
    erreur = RuntimeError("503 Service Unavailable")
    p, modele, _, sommeils = _pipeline([_msg(appels=[("lire_fiche", {"id": "psup:36433"})]), erreur, erreur],
                                       avance=50.0)
    r = p.repondre("question", EtatConversation())
    assert sommeils == [5] and len(modele.recus) == 3 and r["trace"]["secours"] == "fiches"


def test_sans_echeance_le_comportement_de_l_etape_4_est_garde():
    """v2e4 reste rejouable : sans échéance, un dépassement se retente (3 essais), puis la panne remonte, avec sa
    trace cette fois (lot C, section 1.1)."""
    p, modele, _, sommeils = _pipeline([_msg(appels=[("lire_fiche", {"id": "psup:36433"})]),
                                        DEPASSEMENT, DEPASSEMENT, DEPASSEMENT], echeance_s=None)
    with pytest.raises(PanneModele) as e:
        p.repondre("question", EtatConversation())
    assert len(modele.recus) == 4 and sommeils == [5, 10] and "timeout_ms" not in modele.recus[0]
    assert [o["nom"] for o in e.value.trace["outils"]] == ["lire_fiche"]


def test_chiffres_du_secours_nomment_portee_et_annee():
    lignes = _chiffres_du_secours(VALEURS)
    assert lignes == ["Taux d'accès (2025) : 6 %", "Passage en MMOPK en 1 ou 2 ans (national) : 47,5 %",
                      "Places (2025) : 60 places"]


# ── Lanceur et versions ───────────────────────────────────────────────────────────────────
def test_lanceur_garde_trace_et_releve_d_un_tour_en_panne():
    class VersionEnPanne:
        nom = "v2c"

        def ask(self, question, history):
            e = PanneModele("ReadTimeout")
            e.usage = {"zai-glm-5-3": {"appels": 1, "entree": 10, "sortie": 5, "non_mesures": 0}}
            e.trace, e.appels = {"outils": [{"nom": "lire_fiche"}]}, [{"modele": "zai-glm-5-3", "sortie": 5}]
            raise e

    t = lanceur._jouer_conversation(VersionEnPanne(), {"id": "X", "persona": "p", "turns": ["q"]}, "vertical")[0]
    assert t["error"] and t["trace"]["outils"][0]["nom"] == "lire_fiche" and t["appels"][0]["sortie"] == 5


def test_v2c_a_l_echeance_et_v2e4_ne_l_a_pas():
    assert V2C.ECHEANCE == ECHEANCE_S == 120.0 and V2E4.ECHEANCE is None
    assert V2C.PROMPT == V2E4.PROMPT == "v1" and V2C.RAISONNEMENT is None


# ── C4 : ex æquo au meilleur score ────────────────────────────────────────────────────────
@pytest.fixture(scope="module")
def outils():
    if not VRAIE_BASE.exists():
        pytest.skip("base de l'étape C non construite")
    return Outils()


def _lille_en_entier(outils) -> bool:
    """V-SAN-02 et F-HSAN-02 (étape 4) : 13 PASS de Lille au score 1,0, dont psup:36433 (6 %), coupé à l'étape 4."""
    r = outils.executer("trouver_formation", {"texte": "PASS", "commune": "Lille", "types": ["pass"]})
    return (len(r.ids) == 13 and "psup:36433" in r.ids and not r.meta["tronque"]
            and r.meta["montres"] == r.meta["groupe_meilleur_score"] == 13 and "ex_aequo_caches" not in r.meta)


@base_requise
def test_groupe_au_meilleur_score_montre_en_entier(outils):
    assert _lille_en_entier(outils)


@base_requise
def test_sabotage_ex_aequo_coupes_fait_rougir(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "ex_aequo_coupes")
    assert not _lille_en_entier(outils)


@base_requise
def test_groupe_trop_grand_garde_10_et_le_signal(outils):
    r = outils.executer("trouver_formation", {"texte": "licence informatique", "types": ["licence"]})
    assert r.meta["groupe_meilleur_score"] > GROUPE_MAX and len(r.ids) == 10 and r.meta["tronque"]
    assert r.meta["ex_aequo_caches"] == r.meta["groupe_meilleur_score"] - 10 and "non montrés" in r.texte
    # B23, correctif 1 (go 11860) : la raison dit les montrés et qu'il en existe d'autres, plus le nombre de candidats.
    assert vf.motif_incomplet([{"nom": "trouver_formation", "execute": True, "meta": r.meta}]) == (
        "trouver_formation a montré 10 candidats, d'autres ne sont pas montrés")


# ── C5 : lexique d'absence ────────────────────────────────────────────────────────────────
TEMOINS = [  # RAPPORT de l'étape 4, section 3 : les deux absences du PASS de Lille que le lexique ratait
    "Rassure-toi : dans les données officielles Parcoursup (session 2025), aucun PASS de Lille n'affiche 6 %.",
    "Aucune de ces 10 options n'est à 6 % en 2025.",
]
NEGATIFS = [  # voulus par le prompt, ou absence niée (lot 0, L07)
    "Le taux d'accès de cette formation n'est pas publié.",
    "Aucun chiffre d'insertion n'est disponible pour ce BTS.",
    "Aucune donnée publiée sur la réussite en licence pour ce lycée.",
    "Le coût n'est pas disponible pour cette école.",
    "Ça ne veut pas dire qu'il n'y a pas de BTS en électricité autour de Lille.",
]


def _lexique_tient() -> bool:
    return all(vf.absences(t) == [t] for t in TEMOINS) and not any(vf.absences(t) for t in NEGATIFS)


def test_lexique_prend_les_temoins_et_laisse_les_negatifs():
    assert _lexique_tient()


def test_sabotage_absence_laisse_passer_fait_rougir_le_lexique(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "absence_laisse_passer")
    assert not _lexique_tient()


# ── Libellés : chaque valeur rendue par lire_fiche porte un nom lisible (palier 0 du lot C) ────────────────
def _valeurs_sans_libelle(outils) -> int:
    """Toutes les fiches de la base, en détail. Au palier 0 du lot C, la réponse de secours affichait
    « insertion.taux_emploi_salarie_fr_6m » : 886 valeurs d'insertion et 503 places en apprentissage sans libellé."""
    n, total = 0, 0
    for f in outils.index:
        for v in outils.executer("lire_fiche", {"id": f["id"], "detail": True}).valeurs:
            total += 1
            n += not v.get("libelle")
    assert total > 100_000     # une preuve sur zéro valeur ne prouve rien (règle 9)
    return n


@base_requise
def test_toute_valeur_de_lire_fiche_a_un_libelle(outils):
    assert _valeurs_sans_libelle(outils) == 0


@base_requise
def test_sabotage_libelles_absents_fait_rougir(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "libelles_absents")
    assert _valeurs_sans_libelle(outils) > 0


# ── Amendement v1.2 : l'appel coupé est inscrit, sans rien changer au reste ────────────────────────────────
def _appel_coupe_inscrit() -> bool:
    _, modele, r = _secours_apres_depassement()
    coupes = r["trace"].get("appels_coupes") or []
    return (len(coupes) == 1 and coupes[0]["motif"].startswith("ReadTimeout") and coupes[0]["essais"] == 1
            and len(r["trace"]["appels_modele"]) == 1 and len(modele.recus) == 2)


def test_appel_coupe_inscrit_a_part_des_appels_aboutis():
    assert _appel_coupe_inscrit()


def test_sabotage_appel_coupe_non_trace_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "appel_coupe_non_trace")
    assert not _appel_coupe_inscrit()


def test_appel_coupe_ne_change_ni_la_reponse_ni_les_appels(monkeypatch):
    """Même scénario, avec et sans l'inscription (sabotage) : réponse, appels envoyés et appels aboutis identiques."""
    _, m1, r1 = _secours_apres_depassement()
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "appel_coupe_non_trace")
    _, m2, r2 = _secours_apres_depassement()
    assert r1["reponse"] == r2["reponse"] and m1.recus == m2.recus
    assert r1["trace"]["appels_modele"] == r2["trace"]["appels_modele"] and "appels_coupes" not in r2["trace"]


def test_essais_echoues_d_une_panne_sont_inscrits():
    p, _, _, _ = _pipeline([_msg(appels=[("lire_fiche", {"id": "psup:36433"})]),
                            DEPASSEMENT, DEPASSEMENT, DEPASSEMENT], echeance_s=None)
    with pytest.raises(PanneModele) as e:
        p.repondre("question", EtatConversation())
    assert [c["essais"] for c in e.value.trace["appels_coupes"]] == [1, 2, 3]
