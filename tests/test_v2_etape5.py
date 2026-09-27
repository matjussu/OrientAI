"""Étape 5, la conversation (docs/cerveau/etape5/CONTRAT-etape5.md) : profil de l'étape 5, mise à jour partielle, zone
visée, mémoire de conversation, prompt v3, gate G5 et son instrument.

Chaque garantie a son test de sabotage (règle 9, levier ORIENTIA_SABOTAGE_V2, section 7 du contrat) : la vérification
qui la protège doit rougir quand on casse la propriété.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from src.base_c import outils as bc
from src.v2 import prompt as prompts
from src.v2.conversations import Memoire
from src.v2.outils import Outils, catalogue
from src.v2.pipeline import EtatConversation, Pipeline
from src.v2.profil import MettreAJourProfil, MettreAJourProfilE5, Profil
from tests.test_v2 import FiltreFaux, ModeleFaux, _msg

VRAIE_BASE = Path(bc.BASE_DEFAUT)
base_requise = pytest.mark.skipif(not VRAIE_BASE.exists(), reason="base de l'étape C non construite")
RACINE = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def outils_e5():
    if not VRAIE_BASE.exists():
        pytest.skip("base de l'étape C non construite")
    return Outils(conversation=True)


def _sha_catalogue(**kw) -> str:
    return hashlib.sha256(json.dumps(catalogue(**kw), ensure_ascii=False, sort_keys=True).encode()).hexdigest()


# ── Les versions antérieures ne bougent pas (CONTRAT-etape5, 13.5) ──────────────────────────
def test_catalogue_des_versions_anterieures_identique_a_main():
    # Relevé sur main (ebdbcb4) le 27/09 avant tout code de l'étape 5.
    assert _sha_catalogue(connaissance=False) == "b7e027a3906959ff5b261cb1a0d948c1cd11e916ce12a76c86c517c185aa5776"
    assert _sha_catalogue(connaissance=True) == "53a764bb976d69ce19f5c7024ad733bd6a0cc4c7337e3ec4da8d616a8c6deee6"


def test_catalogue_de_l_etape_5_remplace_le_seul_schema_du_profil():
    avant = {f["function"]["name"]: f for f in catalogue(connaissance=True)}
    apres = {f["function"]["name"]: f for f in catalogue(connaissance=True, conversation=True)}
    assert list(avant) == list(apres)
    assert [n for n in avant if avant[n] != apres[n]] == ["mettre_a_jour_profil"]
    props = apres["mettre_a_jour_profil"]["function"]["parameters"]["properties"]
    assert "zone_visee" in props and "seconde" in json.dumps(props["niveau_actuel"])
    assert "étudie aujourd'hui" in props["commune"]["anyOf"][0].get("description", "") + props["commune"].get("description", "")
    assert "pas loin" in props["pret_a_partir"].get("description", "")
    assert "jamais un nom de personne" in props["interets"].get("description", "")


def test_prompt_v3_charge_et_differe_du_v2_d_une_ligne():
    assert prompts.SHAS_FICHIER["v3"] == "b891c4ecff1bb243c9386481572ddaa0d16d420d03853df331ac4d71a5d5f2ce"
    assert prompts.SHAS_FICHIER["v2"].startswith("7df9873cc206")
    v2, v3 = prompts.TEXTES["v2"].splitlines(), prompts.TEXTES["v3"].splitlines()
    diff = [(a, b) for a, b in zip(v2, v3) if a != b]
    assert len(v2) == len(v3) and len(diff) == 1
    assert "la zone ou le domaine" in diff[0][1] and "toute la France" in diff[0][1]


def test_pipeline_conversation_demande_des_outils_de_l_etape_5():
    with pytest.raises(ValueError):
        Pipeline(ModeleFaux([]), outils=type("O", (), {"index": []})(), classifieur=FiltreFaux(), conversation=True)


# ── Profil de l'étape 5 ──────────────────────────────────────────────────────────────────────
def test_seconde_admise_a_l_etape_5_seulement():
    assert MettreAJourProfilE5(niveau_actuel="seconde").niveau_actuel == "seconde"
    with pytest.raises(ValueError):
        MettreAJourProfil(niveau_actuel="seconde")


def test_nom_jamais_dans_le_profil_garantie_structurelle():
    # extra="forbid" : garantie structurelle (section 7), non sabotable sans réécrire le schéma.
    with pytest.raises(ValueError):
        MettreAJourProfilE5(nom="Léa")
    assert "nom" not in Profil.model_fields and "prenom" not in Profil.model_fields


def _maj(outils, etat, **args):
    return outils.executer("mettre_a_jour_profil", json.dumps(args), etat)


@base_requise
def test_commune_homonyme_garde_le_reste(outils_e5):
    etat = EtatConversation()
    r = _maj(outils_e5, etat, commune="Clermont", interets=["sage-femme"], specialites=["svt", "physique_chimie"])
    assert etat.profil.interets == ["sage-femme"] and etat.profil.specialites == ["svt", "physique_chimie"]
    assert etat.profil.commune is None and "homonyme" in r.texte and "Non enregistré" in r.texte
    assert r.erreur is None and r.meta["refus"]


@base_requise
def test_sabotage_appel_entier_refuse_fait_rougir(outils_e5, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "appel_entier_refuse")
    etat = EtatConversation()
    _maj(outils_e5, etat, commune="Clermont", interets=["sage-femme"])
    assert etat.profil.interets is None          # la garantie « le reste est gardé » ne tient plus


@base_requise
def test_valeur_hors_liste_refusee_seule(outils_e5):
    etat = EtatConversation()
    r = _maj(outils_e5, etat, voie_bac="scientifique", moyenne=14, nom="Léa")
    assert etat.profil.moyenne == 14 and etat.profil.voie_bac is None
    assert "voie_bac" in r.texte and "nom" in r.texte and "Léa" not in json.dumps(etat.profil.pour_le_modele())


@base_requise
def test_zone_visee_resolue(outils_e5):
    etat = EtatConversation()
    r = _maj(outils_e5, etat, zone_visee=["Bretagne", "23", "Toulouse", "Atlantide"])
    assert etat.profil.zone_visee == [{"region": "Bretagne"}, {"departement": "23"},
                                      {"commune": "Toulouse", "code_insee": "31555"}]
    assert "Atlantide" in r.texte
    _maj(outils_e5, etat, zone_visee=["Occitanie"])      # la liste envoyée remplace la précédente
    assert etat.profil.zone_visee == [{"region": "Occitanie"}]


@base_requise
def test_sabotage_zone_ignoree_fait_rougir(outils_e5, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "zone_ignoree")
    etat = EtatConversation()
    _maj(outils_e5, etat, zone_visee=["Bretagne"])
    assert not etat.profil.zone_visee


@base_requise
def test_outils_anterieurs_refusent_tout_l_appel_comme_avant():
    etat = EtatConversation()
    Outils().executer("mettre_a_jour_profil", json.dumps({"commune": "Clermont", "interets": ["x"]}), etat)
    assert etat.profil.interets is None


# ── Mémoire de conversation (K4) ─────────────────────────────────────────────────────────────
class Horloge:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def _memoire_garde_le_profil() -> bool:
    m = Memoire(ttl_s=100)
    m.etat("c1").profil = Profil(commune="Nantes")
    return m.etat("c1").profil.commune == "Nantes"


def test_memoire_garde_l_etat_par_conversation():
    assert _memoire_garde_le_profil()
    m = Memoire(ttl_s=100)
    a, b = m.etat("a"), m.etat("b")
    assert a is not b and m.etat("a") is a


def test_sabotage_profil_perdu_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "profil_perdu")
    assert not _memoire_garde_le_profil()


def _expire() -> bool:
    h = Horloge()
    m = Memoire(ttl_s=7200, horloge=h)
    m.etat("c").profil = Profil(commune="Lille")
    h.t = 7200.5
    return m.etat("c").profil.commune is None and len(m) == 1


def test_memoire_expire_apres_inactivite():
    assert _expire()
    h = Horloge()
    m = Memoire(ttl_s=10, horloge=h)
    m.etat("c").profil = Profil(commune="Lille")
    h.t = 9
    assert m.etat("c").profil.commune == "Lille"       # lire compte comme activité
    h.t = 18
    assert m.etat("c").profil.commune == "Lille"


def test_sabotage_sans_expiration_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "sans_expiration")
    assert not _expire()


def test_memoire_bornee_et_ttl_par_variable(monkeypatch):
    m = Memoire(ttl_s=100, max_conversations=2)
    m.etat("a"), m.etat("b"), m.etat("c")
    assert len(m) == 2 and m.etat("a").profil == Profil()
    monkeypatch.setenv("ORIENTIA_V2_TTL_S", "60")
    assert Memoire().ttl_s == 60
    monkeypatch.delenv("ORIENTIA_V2_TTL_S")
    assert Memoire().ttl_s == 7200
    with pytest.raises(ValueError):
        m.etat("")


@base_requise
def test_profil_survit_d_un_message_a_l_autre_par_la_memoire(outils_e5):
    modele = ModeleFaux([_msg(appels=[("mettre_a_jour_profil", {"commune": "Nantes", "voie_bac": "generale"})]),
                         _msg("Noté : tu es à Nantes. Quel domaine t'attire le plus, pour que je cherche ?"),
                         _msg("D'accord, je cherche à Nantes.")])
    p = Pipeline(modele, outils=outils_e5, classifieur=FiltreFaux(), sommeil=lambda s: None, conversation=True)
    m = Memoire(ttl_s=100)
    p.repondre("je suis à Nantes en générale", m.etat("conv"))
    r = p.repondre("l'informatique", m.etat("conv"))
    assert r["trace"]["profil_avant"]["commune"] == "Nantes"
    assert '"commune": "Nantes"' in modele.recus[2]["messages"][0]["content"]      # réinjecté au prompt système


# ── Lanceur ──────────────────────────────────────────────────────────────────────────────────
def test_gate_g5_charge_et_gele():
    from src.eval.multiversion.lanceur import charger_banc
    items, sha = charger_banc("g5")
    assert sha.startswith("478edc71a643") and len(items) == 12 and sum(len(i["turns"]) for i in items) == 45


def test_lanceur_passe_un_identifiant_de_conversation():
    from src.eval.multiversion.lanceur import _jouer_conversation

    class Version:
        nom, PAR_CONVERSATION = "faux", True

        def __init__(self):
            self.cids = []

        def ask(self, question, history, conversation=None):
            self.cids.append(conversation)
            return {"reponse": "ok", "usage": {}, "trace": {}}

    v = Version()
    _jouer_conversation(v, {"id": "G5-01", "persona": "p", "turns": ["a", "b"]}, "g5")
    _jouer_conversation(v, {"id": "G5-01", "persona": "p", "turns": ["a"]}, "g5")
    assert v.cids[0] == v.cids[1] and v.cids[0].startswith("g5:G5-01:") and v.cids[2] != v.cids[0]


# ── Instrument du gate G5 ────────────────────────────────────────────────────────────────────
def test_compteur_corrige_exclut_les_titres():
    from src.eval.multiversion.gate_g5 import controle_a, questions_eleve
    rep = ("Réponse. " * 30 + "\n\n## Et tes chances ?\n\nSelon ta moyenne.\n\n**Est-ce accessible ?** Oui.\n\n"
           "Tu es en quelle classe ? Tu vis où ?")
    assert [q for _, q in questions_eleve(rep)] == ["Tu es en quelle classe ?", "Tu vis où ?"]
    assert controle_a(rep)["ok"] and not controle_a(rep + " Tu aimes quoi ?")["ok"]
    assert not controle_a("Tu es où ? " + "Réponse. " * 30)["ok"]


def test_compteur_corrige_reproduit_le_depart():
    """Sur les traces du lot 0 de l'étape 6 : R1 corrigé E10, E18 ; R2 corrigé E10, E18, L24 (depart_etape5.json)."""
    from src.eval.multiversion.gate_g5 import controle_a
    chemin = RACINE / "results/multiversion/2026-09-27_v2e6/v2e6__lot0.jsonl"
    if not chemin.exists():
        pytest.skip("traces de l'étape 6 absentes")
    echecs = set()
    for x in chemin.read_text(encoding="utf-8").splitlines():
        r = json.loads(x)
        if r.get("error") or (r.get("trace") or {}).get("court_circuit"):
            continue
        if not controle_a(r["answer"])["ok"]:
            echecs.add(f"{r['id']} t{r['turn']}")
    assert echecs == {"E10 t0", "E18 t0", "L24 t0"}


def _gate_mini():
    return {"conversations": [{"id": "X", "tours": [
        {"message": "vague", "liste_chiffree": "interdite", "themes_interdits": []},
        {"message": "Lille, spé maths", "profil_contient": {"specialites": ["mathematiques"]},
         "lieu_au_profil": ["59350"], "themes_interdits": ["zone"], "recherche_lieu": "59350"},
        {"message": "finalement Rennes", "lieu_au_profil": ["35238"], "themes_interdits": ["zone"],
         "recherche_lieu": "35238", "recherche_pas_lieu": "59350"},
        {"message": "partout", "recherche_nationale": "aucun", "themes_interdits": []},
    ]}]}


def _tours_mini():
    orientation = "Voici les grandes voies. " * 10
    p1 = {"specialites": ["mathematiques"], "commune": "Lille", "code_insee": "59350"}
    p2 = {**p1, "commune": "Rennes", "code_insee": "35238"}
    return [
        {"id": "X", "turn": 0, "answer": orientation + "Tu vis où ?", "trace": {"profil_avant": {}, "profil_apres": {},
                                                                              "outils": []}},
        {"id": "X", "turn": 1, "answer": orientation, "trace": {"profil_avant": {}, "profil_apres": p1, "outils": [
            {"nom": "chercher_formations", "execute": True, "arguments": {"pres_de": {"commune": "Lille", "rayon_km": 30}}}]}},
        {"id": "X", "turn": 2, "answer": orientation, "trace": {"profil_avant": p1, "profil_apres": p2, "outils": [
            {"nom": "chercher_formations", "execute": True, "arguments": {"communes": ["Rennes"]}}]}},
        {"id": "X", "turn": 3, "answer": orientation, "trace": {"profil_avant": p2, "profil_apres": p2, "outils": [
            {"nom": "chercher_formations", "execute": True, "arguments": {"types": ["but"]}}]}},
    ]


@base_requise
def test_instrument_g5_vert_sur_une_conversation_conforme_et_temoins_rouges():
    from src.eval.multiversion.gate_g5 import Lieux, criteres, mesurer_conversation, temoins
    base = bc.Base.ouvrir(bc.BASE_DEFAUT)
    try:
        lieux = Lieux(base)
        gate, tours = _gate_mini(), _tours_mini()
        lignes = mesurer_conversation(gate["conversations"][0], tours, lieux)
        c = criteres(lignes)
        assert c["P2_regle_3"]["listes"] == 0 and c["P4_profil"]["part"] == 1.0 and c["P5_usage"]["part"] == 1.0
        assert c["P6_continuite"]["tenu"] and c["P3_regle_4_candidats"]["candidats"] == 0
        t = temoins(gate, {"X": tours}, lieux)
        assert t["tous_rouges"] and set("ABCDEF") <= set(t), t
        # rupture : le profil du tour 2 ne part pas de celui du tour 1
        tours[2]["trace"]["profil_avant"] = {}
        assert not criteres(mesurer_conversation(gate["conversations"][0], tours, lieux))["P6_continuite"]["tenu"]
        # ancien lieu cherché après le changement d'avis
        tours = _tours_mini()
        tours[2]["trace"]["outils"].append({"nom": "chercher_formations", "execute": True,
                                            "arguments": {"departements": ["59"]}})
        assert "X t2 pas de recherche 59350" in criteres(mesurer_conversation(gate["conversations"][0], tours,
                                                                                lieux))["P5_usage"]["echecs"]
        # une région attendue est vue dans un filtre de départements
        assert lieux.porte(lieux.de_l_appel({"departements": ["29"]}), "region:Bretagne")
        assert lieux.au_profil({"zone_visee": [{"region": "Bretagne"}]}, "region:Bretagne")
        assert not lieux.au_profil({"code_insee": "35238"}, "region:Bretagne")
    finally:
        base.fermer()


def test_panne_echoue_a_tous_les_controles():
    from src.eval.multiversion.gate_g5 import criteres, mesurer_conversation

    class LieuxVides:
        def de_l_appel(self, a):
            return {"codes": set(), "deps": set(), "regions": set(), "geo": False}

        def porte(self, l, a):
            return False

        def au_profil(self, p, a):
            return True

    gate = _gate_mini()
    tours = _tours_mini()
    tours[1]["error"] = "RuntimeError"
    c = criteres(mesurer_conversation(gate["conversations"][0], tours, LieuxVides()))
    assert "X t1" in c["P1_regles_1_2"]["echecs"] and c["P4_profil"]["ok"] < c["P4_profil"]["sur"]
    assert "X t1" in c["P6_continuite"]["echecs"] and "X t2" not in c["P6_continuite"]["echecs"]
    tours[0]["trace"]["profil_apres"] = {"specialites": ["mathematiques"]}
    c = criteres(mesurer_conversation(gate["conversations"][0], tours, LieuxVides()))
    assert "X t2" not in c["P6_continuite"]["echecs"]  # le profil du tour 2 garde ce que savait le tour 0
    tours[2]["trace"]["profil_avant"] = {}             # après la panne, un champ du dernier profil connu manque
    c = criteres(mesurer_conversation(gate["conversations"][0], tours, LieuxVides()))
    assert "X t2" in c["P6_continuite"]["echecs"]
