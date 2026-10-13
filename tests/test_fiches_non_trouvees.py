"""Ordre 2026-10-13-1117, étape 2 : correctifs v1 des fiches non trouvées (docs/couverture/fiches_non_trouvees/).

M1 (B74) : le plafond de 6 ne compte que les recherches exécutées sans erreur ; `mettre_a_jour_profil` et les appels en
erreur sont gratuits, au plus GRATUITS_MAX par message (au-delà ils recomptent, comme avant). Chaque garantie a son
levier de falsification (règle 9). Le modèle et le filtre sont des doublures ; aucun appel d'API.
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from src.v2.outils import Resultat
from src.v2.pipeline import GRATUITS_MAX, MESSAGE_PLAFOND, PLAFOND_OUTILS, EtatConversation, Pipeline

VALEURS = [{"id": "psup:7596", "cle": "taux_acces@2025", "valeur": 34, "unite": "%", "libelle": "taux d'accès",
            "session": "2025", "source_id": "parcoursup_2025"}]


def _msg(texte="", appels=()):
    calls = [SimpleNamespace(id=f"c{i}", function=SimpleNamespace(name=n, arguments=json.dumps(a)))
             for i, (n, a) in enumerate(appels)]
    return SimpleNamespace(model="zai-glm-5-3", choices=[SimpleNamespace(
        message=SimpleNamespace(content=texte, tool_calls=calls or None), finish_reason="stop")])


class ModeleFaux:
    def __init__(self, reponses):
        self.reponses, self.recus = list(reponses), []
        self.chat = self

    def complete(self, **kw):
        self.recus.append(kw)
        return self.reponses.pop(0)


class OutilsFaux:
    """`chercher_formations` rend une erreur de filtre ; le reste rend une fiche."""
    index: list = []

    def __init__(self):
        self.executes = []

    def executer(self, nom, arguments, etat=None):
        self.executes.append(nom)
        if nom == "chercher_formations":
            return Resultat(texte="erreur : filiere 'Ergothérapie' inconnu", erreur="filtre_invalide")
        if nom == "mettre_a_jour_profil":
            return Resultat(texte="profil mis à jour")
        return Resultat(texte="[psup:7596] taux d'accès 34 %", ids=["psup:7596"], valeurs=list(VALEURS))


class FiltreFaux:
    def classify(self, message, history=None):
        return SimpleNamespace(label="in_scope", via="faux", reason="test", pre_written_response=None)


def _jouer(appels):
    # réponses finales en réserve : une erreur d'outil peut déclencher la réécriture du vérificateur (un appel de plus)
    modele, outils = ModeleFaux([_msg(appels=appels)] + [_msg("Le taux d'accès est de 34 %.")] * 3), OutilsFaux()
    p = Pipeline(modele, outils=outils, classifieur=FiltreFaux(), sommeil=lambda s: None)
    r = p.repondre("question", EtatConversation())
    refus = [m for m in modele.recus[1]["messages"] if m["role"] == "tool" and m["content"] == MESSAGE_PLAFOND]
    return outils.executes, len(refus), r


PROFIL = ("mettre_a_jour_profil", {"commune": "Lyon"})
ERREUR = ("chercher_formations", {"filieres": ["Ergothérapie"]})
LIRE = [("lire_fiche", {"id": f"psup:{i}"}) for i in range(7)]


def test_m1_profil_et_erreur_ne_comptent_pas():
    """V-INF-06.0 : un profil et une erreur avant six lectures ; la 6e lecture passe, la 7e est refusée."""
    executes, refus, r = _jouer([PROFIL, ERREUR, *LIRE])
    assert executes.count("lire_fiche") == PLAFOND_OUTILS == 6
    assert executes[:2] == ["mettre_a_jour_profil", "chercher_formations"]
    assert refus == 1 and r["trace"]["plafond_atteint"]


def test_m1_garde_fou_au_dela_des_gratuits():
    """Au-delà de GRATUITS_MAX appels gratuits, un profil ou une erreur recompte : jamais plus de 6 + GRATUITS_MAX."""
    executes, refus, _ = _jouer([PROFIL] * (GRATUITS_MAX + 2) + LIRE)
    assert len(executes) == PLAFOND_OUTILS + GRATUITS_MAX
    assert executes.count("lire_fiche") == PLAFOND_OUTILS - 2
    assert refus == len(LIRE) - (PLAFOND_OUTILS - 2)


def test_m1_falsification_rend_l_ancien_compte(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "plafond_compte_tout")
    executes, refus, _ = _jouer([PROFIL, ERREUR, *LIRE])
    assert len(executes) == PLAFOND_OUTILS and executes.count("lire_fiche") == 4
    assert refus == 3


# ── M2 (B75) : sigles de diplôme tirés de la base ───────────────────────────────────────────
from pathlib import Path  # noqa: E402

from src.base_c import outils as bc  # noqa: E402

VRAIE_BASE = Path(bc.BASE_DEFAUT)
base_requise = pytest.mark.skipif(not VRAIE_BASE.exists(), reason="base de l'étape C non construite")


@pytest.fixture(scope="module")
def outils():
    if not VRAIE_BASE.exists():
        pytest.skip("base de l'étape C non construite")
    from src.v2.outils import Outils
    o = Outils(conversation=True, fil=True)
    o.activer_metiers(v06=True)
    return o


def _ids(outils, nom, args):
    r = outils.executer(nom, args)
    assert r.erreur is None, r.texte
    return set(r.ids or [])


@base_requise
def test_m2_miashs_par_sigle_dans_le_nord(outils):
    """V-MAT-03.0 : « MIASHS » en département 59 rendait 0 ; les licences de Lille l'écrivent en toutes lettres."""
    assert {"psup:7044", "psup:7089"} <= _ids(outils, "chercher_formations", {"departements": ["59"], "intitule_contient": "MIASHS"})


@base_requise
def test_m2_staps_rend_le_parcours_acces_kine_et_garde_le_sigle_ecrit(outils):
    """V-SAN-05.0 : « STAPS » près de Toulouse rendait psup:27531 seul (qui écrit « (STAPS) ») ; 48327 l'écrit en
    toutes lettres. Les deux doivent sortir : la forme longue s'ajoute, le sigle reste une lecture."""
    pres = json.dumps({"commune": "Toulouse", "rayon_km": 50})
    ids = _ids(outils, "chercher_formations", {"intitule_contient": "STAPS", "pres_de": pres, "types": ["licence"]})
    assert {"psup:48327", "psup:27531"} <= ids


@base_requise
def test_m2_chaque_lecture_tiree_rencontre_une_fiche():
    """La règle de sigles.json, pour la table tirée : chaque lecture est écrite d'un seul tenant dans l'intitulé ou la
    spécialité d'au moins une fiche (sinon elle ne servirait à rien à `chercher_formations`)."""
    import sqlite3

    from src.v2.outils import SIGLES, SIGLES_BASE, normaliser
    con = sqlite3.connect(f"file:{VRAIE_BASE}?mode=ro", uri=True)
    textes = [f" {normaliser(a)} " for i, s in con.execute("SELECT intitule, coalesce(specialite, '') FROM formation")
              for a in (i, s)]
    assert SIGLES_BASE, "table tirée vide : une preuve sur zéro élément ne prouve rien"
    for sigle, lectures in SIGLES_BASE.items():
        assert sigle not in SIGLES, sigle          # la table écrite à la main garde la main
        for lec in lectures:
            assert any(f" {lec} " in t for t in textes), (sigle, lec)


@base_requise
def test_m2_table_reproductible_depuis_la_base():
    """La table versionnée est exactement ce que la construction tire de la base : jamais une liste tapée."""
    from src.collect.sigles_base import construire
    fichier = json.loads((Path("src/v2/sigles_base.json")).read_text(encoding="utf-8"))
    assert construire(str(VRAIE_BASE))["sigles"] == fichier["sigles"]


@base_requise
def test_m2_falsification_sigles_ignores(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "sigles_base_ignores")
    assert not {"psup:7044", "psup:7089"} & _ids(outils, "chercher_formations", {"departements": ["59"], "intitule_contient": "MIASHS"})


# ── M3 (B76) : commune tolérante, qui propose et ne choisit pas en silence ──────────────────
@base_requise
def test_m3_clermont_propose_clermont_ferrand_avec_les_homonymes(outils):
    """V-SAN-12.0 : « Clermont » rendait 4 homonymes sans Clermont-Ferrand ; le modèle demandait laquelle et ne cherchait
    rien. Clermont-Ferrand est proposé à côté des homonymes (au nom composé, et qui accueille des formations)."""
    r = outils.executer("trouver_commune", {"nom": "Clermont"})
    assert "Clermont-Ferrand" in r.texte and "60157" in r.texte


@base_requise
def test_m3_clermont_en_filtre_reste_une_proposition(outils):
    """Dans un filtre, rien n'est choisi : l'erreur d'homonymie nomme aussi Clermont-Ferrand."""
    r = outils.executer("chercher_formations", {"communes": ["Clermont"], "types": ["pass"]})
    assert r.erreur == "filtre_invalide" and "Clermont-Ferrand" in r.texte


@base_requise
def test_m3_complement_de_lieu_departage_les_homonymes(outils):
    """V-MAT-10.0 : « Saint-Denis de La Réunion » était introuvable ; le complément écrit par l'élève désigne le 974."""
    ids = _ids(outils, "trouver_formation", {"commune": "Saint-Denis de La Réunion", "texte": "Leconte de Lisle",
                                             "types": ["cpge"]})
    assert "psup:11879" in ids
    ids = _ids(outils, "chercher_formations", {"communes": ["Saint-Denis de La Réunion"], "types": ["cpge"]})
    assert "psup:11879" in ids


@base_requise
def test_m3_homonyme_sans_complement_reste_une_erreur(outils):
    r = outils.executer("chercher_formations", {"communes": ["Saint-Denis"], "types": ["cpge"]})
    assert r.erreur == "filtre_invalide" and "homonyme" in r.texte


@base_requise
def test_m3_falsification_commune_stricte(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "commune_stricte")
    assert "Clermont-Ferrand" not in outils.executer("trouver_commune", {"nom": "Clermont"}).texte
    r = outils.executer("trouver_formation", {"commune": "Saint-Denis de La Réunion", "texte": "Leconte de Lisle"})
    assert r.erreur == "filtre_invalide"


# ── M4 (B77) : comparer rend le coût par défaut (décision de contenu de Matteo 12275) ─────────
@base_requise
def test_m4_comparer_rend_le_cout_par_defaut(outils):
    """V-SAN-08.0 : l'ISRP Paris porte 11 780 € par an en base, mais `comparer` ne le rendait pas."""
    r = outils.executer("comparer", {"ids": ["psup:26071", "psup:26280"]})
    assert r.erreur is None and "11780 euros" in r.texte and "35340 euros" in r.texte
    assert any(v["id"] == "psup:26071" and v["cle"].startswith("cout.scolarite_annuel_eur") for v in r.valeurs)


@base_requise
def test_m4_droits_d_un_public(outils):
    r = outils.executer("comparer", {"ids": ["psup:7596", "psup:36041"]})
    assert "178 euros" in r.texte


@base_requise
def test_m4_falsification_comparer_sans_cout(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "comparer_sans_cout")
    assert "11780" not in outils.executer("comparer", {"ids": ["psup:26071", "psup:26280"]}).texte
