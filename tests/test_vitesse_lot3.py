"""Chantier vitesse, lot 3 (ordre 2026-10-30-0840) : B305, garde de temps avant la réécriture.

Garantie : s'il reste moins de `REECRITURE_MIN_S` au tour après le brouillon, la réécriture n'est pas lancée et la
réponse servie est EXACTEMENT celle que le secours d'une échéance pendant la réécriture aurait servie (même brouillon
nettoyé), seulement plus tôt. Levier de falsification : `ORIENTIA_SABOTAGE_V2=reecriture_sans_garde`.
Doublures : `tests/test_v2_lotC.py` (le lot C a posé l'échéance et le secours)."""
from __future__ import annotations

import json

import httpx
import pytest

from src.api import cerveau
from src.eval.multiversion.comptage import Releve
from src.v2.pipeline import MODELE, REECRITURE_MIN_S, EtatConversation, Pipeline
from tests.api.test_cerveau import DEMANDE, SdkFaux, client, http, reponse
from tests.test_v2_lotC import DEPASSEMENT, _msg, _pipeline

LIRE = _msg(appels=[("lire_fiche", {"id": "psup:36433"})])
BROUILLON = "Le taux d'accès est de 6 %. Il était de 12 % avant."     # 12 % : non adossé, une réécriture est due


@pytest.fixture(autouse=True)
def propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)


def _tour(avance, reponses):
    """Chaque appel au modèle fait avancer l'horloge de `avance` s ; échéance du pipeline : 120 s."""
    p, modele, _, _ = _pipeline(reponses, avance=avance)
    return p.repondre("question", EtatConversation()), modele


def test_valeur_arbitree():
    assert REECRITURE_MIN_S == 30.0          # phase0.txt §8, décision de Jarvis du 30/10


def test_garde_saute_la_reecriture_quand_il_reste_moins_de_30_s():
    r, modele = _tour(50.0, [LIRE, _msg(BROUILLON), _msg("jamais demandé")])    # 100 s écoulées, 20 s restantes
    assert len(modele.recus) == 2
    assert r["trace"]["reecriture_sautee"].startswith("échéance proche (20.0 s")
    assert r["reponse"] == "Le taux d'accès est de 6 %." and "echeance" not in r["trace"]
    assert r["trace"]["garantie_adosses"] is True


def test_meme_reponse_que_le_secours_d_une_echeance_pendant_la_reecriture():
    """Le contenu servi ne change pas : la garde rend ce que le secours rendait à 120 s."""
    garde, _ = _tour(50.0, [LIRE, _msg(BROUILLON), _msg("jamais demandé")])
    secours, modele = _tour(0.0, [LIRE, _msg(BROUILLON), DEPASSEMENT])
    assert secours["trace"]["secours"] == "brouillon" and len(modele.recus) == 3
    assert garde["reponse"] == secours["reponse"]
    assert garde["trace"]["phrases_retirees"] == secours["trace"]["phrases_retirees"] == ["Il était de 12 % avant."]


def test_temoin_avec_assez_de_temps_la_reecriture_part():
    r, modele = _tour(40.0, [LIRE, _msg(BROUILLON), _msg("Le taux d'accès est de 6 %.")])   # 40 s restantes
    assert len(modele.recus) == 3 and "reecriture_sautee" not in r["trace"]


def test_falsification_sans_garde_la_reecriture_part(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "reecriture_sans_garde")
    r, modele = _tour(50.0, [LIRE, _msg(BROUILLON), _msg("Le taux d'accès est de 6 %.")])
    assert len(modele.recus) == 3 and "reecriture_sautee" not in r["trace"]   # le 2e test rougirait


def test_sans_echeance_aucune_garde():
    p, modele, _, _ = _pipeline([LIRE, _msg(BROUILLON), _msg("Le taux d'accès est de 6 %.")], avance=50.0,
                                echeance_s=None)
    r = p.repondre("question", EtatConversation())
    assert len(modele.recus) == 3 and "reecriture_sautee" not in r["trace"]


# ─────────────────────────── L2 : réécriture des seuls chiffres sans réflexion ni outils ───────────────────────────
# docs/vitesse/lot3/CONCEPTION-L2.md ; levier `reecriture_avec_reflexion`.

def _tour_l2(reponses, classe=None, **kw):
    p, modele, _, _ = _pipeline(reponses, reecriture_chiffres_effort="none", **kw)
    if classe is not None:
        p.__class__ = classe
    return p.repondre("question", EtatConversation()), modele


REECRIT = _msg("Le taux d'accès est de 6 %.")


def test_l2_reecriture_des_seuls_chiffres_sans_reflexion_ni_outils():
    r, modele = _tour_l2([LIRE, _msg(BROUILLON), REECRIT])
    assert len(modele.recus) == 3
    assert modele.recus[2].get("reasoning_effort") == "none" and "tools" not in modele.recus[2]
    assert "reasoning_effort" not in modele.recus[0] and "tools" in modele.recus[0]       # les autres appels : rien
    assert "reasoning_effort" not in modele.recus[1]
    assert r["trace"]["reecriture_effort"] == "none" and r["trace"]["appels_modele"][2]["effort"] == "none"
    assert r["reponse"] == "Le taux d'accès est de 6 %."
    assert not r["trace"].get("fin_annoncee")        # pas de message « tes 6 recherches » pour un appel sans outils


def test_l2_falsification_reecriture_avec_reflexion(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "reecriture_avec_reflexion")
    r, modele = _tour_l2([LIRE, _msg(BROUILLON), REECRIT])
    assert "reasoning_effort" not in modele.recus[2] and "tools" in modele.recus[2]   # le test précédent rougirait
    assert "reecriture_effort" not in r["trace"]


class _AvecLectureOffice(Pipeline):
    """Une autre cause de réécriture (un message de lecture d'office) s'ajoute aux chiffres."""

    def _lecture_office(self, brouillon, etat, trace):
        return "Voici la fiche lue par le code : psup:36433."


def test_l2_causes_melees_la_reecriture_garde_sa_reflexion_et_ses_outils():
    r, modele = _tour_l2([LIRE, _msg(BROUILLON), REECRIT], classe=_AvecLectureOffice)
    assert len(modele.recus) == 3
    assert "reasoning_effort" not in modele.recus[2] and "tools" in modele.recus[2]
    assert "reecriture_effort" not in r["trace"]


def test_l2_absent_par_defaut_jusqu_a_la_v2s():
    p, modele, _, _ = _pipeline([LIRE, _msg(BROUILLON), REECRIT])
    p.repondre("question", EtatConversation())
    assert "reasoning_effort" not in modele.recus[2] and "tools" in modele.recus[2]


# ─────────────────────────── B153 : la bascule chez Mistral ne rejoue pas l'effort ───────────────────────────

@pytest.fixture
def sans_sabotage_cerveau(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_CERVEAU", raising=False)


def test_b153_bascule_chez_mistral_sans_effort(sans_sabotage_cerveau):
    scw, mis = SdkFaux(http(503)), SdkFaux(reponse(MODELE))
    client(scw, mis).chat.complete(**{**DEMANDE, "tools": None, "reasoning_effort": "none"})
    assert scw.recus[0]["reasoning_effort"] == "none"
    assert "reasoning_effort" not in mis.recus[0] and mis.recus[0]["model"] == MODELE


def test_b153_falsification_bascule_garde_effort(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "bascule_garde_effort")
    scw, mis = SdkFaux(http(503)), SdkFaux(reponse(MODELE))
    client(scw, mis).chat.complete(**{**DEMANDE, "reasoning_effort": "none"})
    assert mis.recus[0]["reasoning_effort"] == "none"          # le test précédent rougirait
    assert cerveau._sabotage() == "bascule_garde_effort"


# ─────────────────────────── B296 : ce que le SDK envoie vraiment ───────────────────────────

def _corps_envoye(effort):
    """Corps de la requête que le SDK Mistral (celui qui parle aussi à Scaleway) émet, capturé sans réseau."""
    from mistralai.client import Mistral
    vus = []

    def repondre(requete):
        vus.append(json.loads(requete.content))
        return httpx.Response(200, json={"id": "x", "object": "chat.completion", "model": "glm-5.3", "created": 0,
                                         "choices": [{"index": 0, "finish_reason": "stop",
                                                      "message": {"role": "assistant", "content": "ok"}}],
                                         "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}})
    sdk = Mistral(api_key="cle-factice", server_url=cerveau.SERVEUR_SCALEWAY,
                  client=httpx.Client(transport=httpx.MockTransport(repondre)))
    sdk.chat.complete(model="glm-5.3", messages=[{"role": "user", "content": "q"}], reasoning_effort=effort)
    return vus[0]


def test_b296_none_part_dans_le_corps_de_la_requete():
    assert _corps_envoye("none").get("reasoning_effort") == "none"


def test_b296_temoin_le_sdk_jette_low():
    """Le témoin de l'instrument : la même capture voit disparaître « low » (B296, mesuré le 29/10). S'il passait un
    jour, le SDK aurait changé, et B296 serait à relire."""
    assert "reasoning_effort" not in _corps_envoye("low")


# ─────────────────────────── Banc à échéance longue (versions/v2j.py) ───────────────────────────

def _v2u_sans_service(pipeline):
    from src.eval.multiversion.versions.v2u import V2U
    v = V2U.__new__(V2U)                      # sans `demarrer()` : ni base, ni réseau
    v.modele = MODELE
    client = SdkFaux()
    client.nouveau_releve = Releve
    v._fil = lambda: (client, pipeline)
    return v


def test_banc_echeance_longue_posee_par_la_variable(monkeypatch):
    monkeypatch.setenv("ORIENTIA_BANC_ECHEANCE_S", "600")
    p, _, _, _ = _pipeline([_msg("Bonjour.")])
    _v2u_sans_service(p).ask("question", [])
    assert p.echeance_s == 600.0


def test_banc_sans_la_variable_echeance_du_produit(monkeypatch):
    monkeypatch.delenv("ORIENTIA_BANC_ECHEANCE_S", raising=False)
    p, _, _, _ = _pipeline([_msg("Bonjour.")])
    _v2u_sans_service(p).ask("question", [])
    assert p.echeance_s == 120.0


# ─────────────────────────── M1 : règles de santé rendues d'office (CONCEPTION-L3.md, section 3) ───────────────────────────

from src.v2.connaissance import Corpus  # noqa: E402
from src.v2.outils import Resultat  # noqa: E402
from src.v2.pipeline import MESSAGE_SANTE_OFFICE, REQUETE_KINE, REQUETE_SANTE  # noqa: E402
from tests.test_v2_lotC import FiltreFaux, Horloge, ModeleFaux  # noqa: E402

class OutilsConnaissance:
    """Doublure d'outils dont `chercher_connaissance` rend une vraie section du corpus versionné (data/procedures)."""
    index: list = []
    par_id: dict = {}
    corpus = Corpus()

    def __init__(self):
        self.recus = []

    def executer(self, nom, arguments, etat=None, embed=None):
        q = json.loads(arguments)["question"]
        self.recus.append((nom, q))
        sid = "legi-arrete-admission-ifmk-2020-02" if q == REQUETE_KINE else "sp-reforme-sante-a18890-01"
        return Resultat(texte=f"[[{sid}]] règle officielle", meta={"sections": [sid]})


def _tour_m1(message, **kw):
    h = Horloge()
    modele, outils = ModeleFaux([_msg("Réponse.")], h), OutilsConnaissance()
    p = Pipeline(modele, outils=outils, classifieur=FiltreFaux(), sommeil=lambda s: None, horloge=h,
                 connaissance=True, **kw)
    etat = EtatConversation()
    r = p.repondre(message, etat)
    return r, modele, outils, etat


def test_m1_question_de_sante_les_regles_partent_avec_le_1er_appel():
    r, modele, outils, etat = _tour_m1("je veux faire médecine, PASS ou LAS ?", sante_d_office=True)
    assert outils.recus == [("chercher_connaissance", REQUETE_SANTE)]
    joint = modele.recus[0]["messages"][1]
    assert joint["role"] == "system" and joint["content"].startswith(MESSAGE_SANTE_OFFICE.split("{")[0])
    assert "[[sp-reforme-sante-a18890-01]]" in joint["content"]
    assert r["trace"]["sante_d_office"] == ["sp-reforme-sante-a18890-01"]
    assert "sp-reforme-sante-a18890-01" in etat.sections                         # citable
    assert any(o.get("par_le_code") for o in r["trace"]["outils"])


def test_m1_kine_ajoute_l_admission_en_ifmk():
    r, _, outils, _ = _tour_m1("je veux devenir kiné, je passe par STAPS ?", sante_d_office=True)
    assert [q for _, q in outils.recus] == [REQUETE_SANTE, REQUETE_KINE]
    assert r["trace"]["sante_d_office"] == ["sp-reforme-sante-a18890-01", "legi-arrete-admission-ifmk-2020-02"]


@pytest.mark.parametrize("message", ["je veux faire un BUT informatique à Lyon",
                                     "la licence de maths ou la prépa ?", "je suis passionné de cybersécurité"])
def test_m1_hors_sante_rien_n_est_joint(message):
    r, modele, outils, _ = _tour_m1(message, sante_d_office=True)
    assert outils.recus == [] and "sante_d_office" not in r["trace"]
    assert [m["role"] for m in modele.recus[0]["messages"]] == ["system", "user"]


def test_m1_falsification_sante_d_office_absente(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "sante_d_office_absente")
    r, modele, outils, _ = _tour_m1("je veux faire médecine, PASS ou LAS ?", sante_d_office=True)
    assert outils.recus == [] and "sante_d_office" not in r["trace"]   # le 1er test de M1 rougirait


def test_m1_absent_par_defaut_jusqu_a_la_v2s():
    r, _, outils, _ = _tour_m1("je veux faire médecine, PASS ou LAS ?")
    assert outils.recus == [] and "sante_d_office" not in r["trace"]


BANC_VERTICAL = __import__("pathlib").Path.home() / "projets/_orientai-ref/verticale-2026-09/battery_verticale.json"


@pytest.mark.skipif(not BANC_VERTICAL.exists(), reason="banc vertical absent (hors dépôt)")
def test_m1_temoin_vraies_questions_du_banc_vertical():
    """Mesure du 30/10 (declencheur_sante.txt) : 0 déclenchement en informatique et en maths, des tours de santé touchés."""
    from src.v2.pipeline import SANTE_D_OFFICE
    items = json.loads(BANC_VERTICAL.read_text(encoding="utf-8"))["items"]
    pris = {d: sum(bool(SANTE_D_OFFICE.search(" ".join(it["turns"]))) for it in items if it["domaine"] == d)
            for d in ("informatique", "maths", "sante")}
    assert pris["informatique"] == pris["maths"] == 0 and pris["sante"] >= 10, pris


# ─────────────────────────── M5 : ménage de la liste d'outils (v2u) ───────────────────────────

from src.v2.outils import RETIRES_V2U, catalogue  # noqa: E402

DRAPEAUX_V2T = dict(connaissance=True, conversation=True, fil=True, metiers=True, metiers_v06=True, lot_v2=True,
                    eco=True, compact=True, l4=True)


def _taille(cat):
    return len(json.dumps(cat, ensure_ascii=False))


def test_m5_outils_retires_et_types_definis_une_fois():
    avant, apres = catalogue(**DRAPEAUX_V2T), catalogue(**DRAPEAUX_V2T, vitesse3=True)
    noms = [o["function"]["name"] for o in apres]
    assert not set(RETIRES_V2U) & set(noms) and set(RETIRES_V2U) <= {o["function"]["name"] for o in avant}
    tf = next(o for o in apres if o["function"]["name"] == "trouver_formation")["function"]["parameters"]
    assert tf["properties"]["types"]["description"].startswith("mêmes valeurs et mêmes définitions")
    assert _taille(apres) <= _taille(avant) - 2500         # mesuré le 30/10 : 16 750 -> 13 989 caractères (-2 761)


def test_m5_ordre_des_outils_gardes_inchange():
    avant = [o["function"]["name"] for o in catalogue(**DRAPEAUX_V2T)]
    apres = [o["function"]["name"] for o in catalogue(**DRAPEAUX_V2T, vitesse3=True)]
    assert apres == [n for n in avant if n not in RETIRES_V2U]


def test_m5_falsification_menage_absent(monkeypatch):
    """Sous le levier, ce que M5 change revient (les autres marches de la v2u restent) : le 1er test de M5 rougirait."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "menage_absent")
    cat = catalogue(**DRAPEAUX_V2T, vitesse3=True)
    assert set(RETIRES_V2U) <= {o["function"]["name"] for o in cat}
    assert _params(cat, "trouver_formation")["properties"]["types"] == \
        _params(catalogue(**DRAPEAUX_V2T), "trouver_formation")["properties"]["types"]


def test_m5_aucun_renvoi_a_un_outil_retire():
    texte = json.dumps(catalogue(**DRAPEAUX_V2T, vitesse3=True), ensure_ascii=False)
    assert not any(n in texte for n in RETIRES_V2U)
    assert "inutile d'appeler" in json.dumps(catalogue(**DRAPEAUX_V2T), ensure_ascii=False)   # témoin : présent avant


# ─────────────────────────── M2 : thème retiré de chercher_connaissance (v2u) ───────────────────────────

def _params(cat, nom):
    return next(o for o in cat if o["function"]["name"] == nom)["function"]["parameters"]


def test_m2_theme_retire_question_gardee():
    p = _params(catalogue(**DRAPEAUX_V2T, vitesse3=True), "chercher_connaissance")
    assert list(p["properties"]) == ["question"] and "theme" in _params(catalogue(**DRAPEAUX_V2T), "chercher_connaissance")["properties"]
    desc = next(o for o in catalogue(**DRAPEAUX_V2T, vitesse3=True)
                if o["function"]["name"] == "chercher_connaissance")["function"]["description"]
    assert "Claire elle-même" in desc and "T0" not in desc


def test_m2_falsification_theme_present(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "theme_present")
    assert "theme" in _params(catalogue(**DRAPEAUX_V2T, vitesse3=True), "chercher_connaissance")["properties"]


# ─────────────────────────── M2 : noms résolus par l'outil (v2u) ───────────────────────────

from src.v2.outils import ChercherFormations, Outils, resoudre_filiere  # noqa: E402

ADMISES = ["Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux",
           "Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux",
           "D.E Ergothérapeute", "Certificat de capacité d'Orthophoniste", "Certificat de capacité d'Orthoptiste",
           "Orthoprothésiste", "Diététique et nutrition", "Génie biologique Parcours diététique et nutrition",
           "Génie biologique Parcours agronomie", "Informatique, Mathématiques", "Mathématiques", "Informatique",
           # les autres candidates réelles de « Mathématiques et informatique » dans la base v2t (rejeu_noms.txt, 30/10)
           "Classe Préparatoire Universitaire Mathématiques - Physique - Informatique",
           "Cycle universitaire préparatoire aux grandes écoles - Parcours Informatique, Mathématiques",
           "MATHEMATIQUES ET INFORMATIQUE APPLIQUEES AUX SCIENCES HUMAINES ET SOCIALES -MIASHS"]


@pytest.mark.parametrize("demande,attendu", [
    ("Cybersécurité, informatique et réseaux, électronique", ADMISES[:2]),     # options d'une même filière
    ("Cybersécurité, informatique et réseaux, ELR", ADMISES[:2]),              # par racine
    ("Ergothérapie", ["D.E Ergothérapeute"]), ("Orthophonie", ["Certificat de capacité d'Orthophoniste"]),
    ("Génie biologique", ADMISES[7:9]),
    ("Diététique", []), ("Mathématiques et informatique", []), ("Maïeutique", []),   # ambiguës ou absentes
])
def test_m2_resolution_des_filieres(demande, attendu):
    assert resoudre_filiere(demande, ADMISES) == attendu


def _outils_sans_base(vitesse3=True):
    o = Outils.__new__(Outils)
    o.filieres_admises, o.vitesse3, o.metiers_v06 = ADMISES, vitesse3, True
    return o


def test_m2_filieres_depliees_dans_la_v2u_seulement():
    fil, dep = _outils_sans_base()._filieres(["Ergothérapie", "Informatique"])
    assert fil == ["D.E Ergothérapeute", "Informatique"] and dep == {"Ergothérapie": ["D.E Ergothérapeute"]}
    assert _outils_sans_base(vitesse3=False)._filieres(["Ergothérapie"]) == (["Ergothérapie"], {})


def test_m2_voie_de_sante_en_filiere_prend_le_chemin_de_la_note():
    o = _outils_sans_base()
    p = o._voie_sante_en_filiere(ChercherFormations(filieres=["Maïeutique"]))
    assert p.filieres is None and p.intitule_contient == "Maïeutique"
    garde = o._voie_sante_en_filiere(ChercherFormations(filieres=["Maïeutique", "Informatique"]))
    assert garde.filieres == ["Maïeutique", "Informatique"]          # une filière réelle n'est jamais retirée


def test_m2_falsification_noms_non_resolus(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "noms_non_resolus")
    o = _outils_sans_base()
    assert o._filieres(["Ergothérapie"]) == (["Ergothérapie"], {})   # le test de dépliage rougirait
    assert o._voie_sante_en_filiere(ChercherFormations(filieres=["Maïeutique"])).filieres == ["Maïeutique"]


# ─────────────────────────── M2 : rayon choisi par l'outil (v2u) ───────────────────────────

from src.v2.outils import ChercherFormationsV2u, RAYONS_V2U  # noqa: E402


def test_m2_rayon_facultatif_dans_la_v2u_seulement():
    def requis(cat, nom):
        return _params(cat, nom)["$defs"]["PresDe" if "PresDe" in _params(cat, nom)["$defs"] else "PresDeV2u"].get(
            "required", [])
    assert "rayon_km" in requis(catalogue(**DRAPEAUX_V2T), "chercher_formations")
    assert "rayon_km" not in requis(catalogue(**DRAPEAUX_V2T, vitesse3=True), "chercher_formations")
    assert "rayon_km" not in requis(catalogue(**DRAPEAUX_V2T, vitesse3=True), "chercher_masters")


class _RechercheSimulee(Outils):
    """`chercher_formations` simulée : le nombre de formations dépend du rayon demandé."""

    def __init__(self, par_rayon):
        self.vitesse3, self.par_rayon, self.rayons_joues = True, par_rayon, []

    def chercher_formations(self, p, etat=None):
        elargie = self._rayon_par_l_outil("chercher_formations", p, etat)
        if elargie is not None:
            return elargie
        r = int(p.pres_de.rayon_km)
        self.rayons_joues.append(r)
        n = self.par_rayon.get(r, 0)
        return Resultat(texte=f"{n} formation(s) trouvée(s)", ids=[f"psup:{i}" for i in range(n)],
                        meta={"nb_resultats": n})


def _cherche(o, rayon=None):
    return o.chercher_formations(ChercherFormationsV2u(pres_de={"commune": "Rodez", "rayon_km": rayon}))


def test_m2_sans_rayon_l_outil_elargit_jusqu_a_5():
    o = _RechercheSimulee({50: 1, 100: 3, 200: 6, 300: 9})
    r = _cherche(o)
    assert o.rayons_joues == [50, 100, 200] and r.meta["rayon_par_l_outil"] == 200
    assert r.texte.startswith("Rayon choisi par l'outil : 200 km")


def test_m2_jamais_au_dela_de_300_et_le_dit():
    o = _RechercheSimulee({})
    r = _cherche(o)
    assert o.rayons_joues == list(RAYONS_V2U) and r.meta["rayon_par_l_outil"] == 300 and r.meta["nb_resultats"] == 0


def test_m2_rayon_donne_par_le_modele_respecte():
    o = _RechercheSimulee({80: 2})
    r = _cherche(o, rayon=80)
    assert o.rayons_joues == [80] and "rayon_par_l_outil" not in r.meta


def test_m2_falsification_rayon_impose(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "rayon_impose")
    cat = catalogue(**DRAPEAUX_V2T, vitesse3=True)
    assert "rayon_km" in _params(cat, "chercher_formations")["$defs"]["PresDe"]["required"]   # le 1er test rougirait


# ─────────────────────────── M4 : coût et salaire à la demande (v2u) ───────────────────────────

class _FormatsSimules:
    @staticmethod
    def _valeur_lisible(v):
        return f"{v['valeur']} €"

    def _renvoi(self, sources, sid):
        sources.append(sid)
        return f"S{len(sources)}"

    def _legende(self, sources):
        return "Sources : " + ", ".join(sources)


FICHES = {"psup:1": {"valeurs": {"cout.scolarite_annuel_eur@2025": {"valeur": 11780.0, "unite": "EUR", "statut":
                                                                     "disponible", "millesime": "2025",
                                                                     "source_id": "ecole"}}},
          "psup:2": {"valeurs": {"taux_acces@2025": {"valeur": 50.0, "unite": "%", "statut": "disponible"}}}}


def _m4(question, vitesse3=True):
    o = _outils_sans_base(vitesse3=vitesse3)
    o.libelles = {"cout.scolarite_annuel_eur": "Coût de scolarité annuel"}
    r = Resultat(texte="2 formation(s) trouvée(s)", ids=["psup:1", "psup:2"], meta={"nb_resultats": 2})
    etat = EtatConversation()
    etat.messages_eleve.append(question)
    return o._a_la_demande("chercher_formations", r, etat, lire=FICHES.__getitem__, f=_FormatsSimules())


def test_m4_cout_ajoute_quand_la_question_en_parle():
    r = _m4("l'ISRP c'est payant non ? combien ?")
    assert "- [psup:1] Coût de scolarité annuel : 11780.0 €" in r.texte and "psup:2]" not in r.texte.split("Coût,")[1]
    assert r.meta["a_la_demande"] == 1 and any(v["cle"].startswith("cout.") for v in r.valeurs)


@pytest.mark.parametrize("question,vitesse3", [("le BUT info de Lens c'est jouable ?", True),
                                               ("l'ISRP c'est payant ?", False)])
def test_m4_rien_sans_demande_ou_hors_v2u(question, vitesse3):
    r = _m4(question, vitesse3)
    assert "Coût," not in r.texte and "a_la_demande" not in r.meta


def test_m4_falsification_demande_ignoree(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "demande_ignoree")
    assert "Coût," not in _m4("c'est combien par an ?").texte          # le 1er test de M4 rougirait


# ─────────────────────────── M3 : le bloc de la formation identifiée (v2u) ───────────────────────────

class _FormatsBloc(_FormatsSimules):
    def _par_champ(self, valeurs):
        g = {}
        for k, v in sorted(valeurs.items()):
            g.setdefault(k.split("@")[0], []).append((k, v))
        return g

    def _ligne_champ(self, champ, entrees, sources, avec_definition):
        assert avec_definition                                  # le bloc garde les définitions « dit / ne dit pas »
        return f"- {champ} : " + " ; ".join(self._valeur_lisible(v) for _, v in entrees)


FICHE_BLOC = {"valeurs": {"taux_acces@2025": {"valeur": 34.0, "unite": "%", "statut": "disponible"},
                          "repartition_admis_bac_techno@2025": {"valeur": 12.0, "unite": "%", "statut": "disponible"},
                          "insertion.salaire_median_net_12m_eur": {"valeur": 1850.0, "unite": "EUR", "statut": "disponible"},
                          "part_femmes@2025": {"valeur": 20.0, "unite": "%", "statut": "disponible"}}}


def test_m3_bloc_garde_les_notions_du_besoin_seulement():
    o = _outils_sans_base()
    o.libelles = {}
    lignes, valeurs = o._bloc_besoin("psup:7596", lire=lambda i: FICHE_BLOC, f=_FormatsBloc())
    texte = "\n".join(lignes)
    assert "taux_acces" in texte and "repartition_admis_bac_techno" in texte and "insertion.salaire" in texte
    assert "part_femmes" not in texte                                       # hors du bloc (lire_fiche le garde)
    assert {v["cle"] for v in valeurs} == {"taux_acces@2025", "repartition_admis_bac_techno@2025",
                                           "insertion.salaire_median_net_12m_eur"}


def test_m3_fiche_sans_notion_du_bloc_rien():
    o = _outils_sans_base()
    o.libelles = {}
    assert o._bloc_besoin("x", lire=lambda i: {"valeurs": {"part_femmes@2025": FICHE_BLOC["valeurs"]["part_femmes@2025"]}},
                          f=_FormatsBloc()) == ([], [])


BASE_V2T = __import__("os").environ.get("ORIENTIA_BASE_C_PATH")


@pytest.mark.skipif(not BASE_V2T or not __import__("pathlib").Path(BASE_V2T).exists(),
                    reason="base v2t absente (tour de Jarvis)")
def test_m3_sur_la_base_identifiee_avec_bloc_ambigue_sans(monkeypatch):
    """Sur la base v2t : une formation nommée sans ambiguïté reçoit son bloc ; une demande large n'en reçoit pas ; le
    levier `bloc_absent` le retire (falsification)."""
    o = Outils(chemin_base=BASE_V2T, conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_perimetre()
    o.activer_vitesse3()
    nette = o.executer("trouver_formation", json.dumps({"texte": "BUT Informatique IUT Clermont Auvergne Aubière"}),
                       EtatConversation())
    large = o.executer("trouver_formation", json.dumps({"texte": "BTS SIO"}), EtatConversation())
    assert nette.meta.get("bloc_resolu") and "Formation identifiée sans ambiguïté" in nette.texte, nette.texte[:600]
    assert "bloc_resolu" not in large.meta
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "bloc_absent")
    assert "bloc_resolu" not in o.executer("trouver_formation", json.dumps(
        {"texte": "BUT Informatique IUT Clermont Auvergne Aubière"}), EtatConversation()).meta


# ─────────────────────────── L3b : le profil enregistré par le code (v2u) ───────────────────────────

from src.v2.profil_code import extraire  # noqa: E402


@pytest.mark.parametrize("message,attendu", [
    ("salut, je suis en terminale spé maths NSI a Clermont, j'ai 15 de moyenne",
     {"niveau_actuel": "terminale", "statut": "lyceen", "voie_bac": "generale", "moyenne": 15.0,
      "specialites": ["mathematiques", "nsi"]}),
    ("Bonjour, mon fils est en terminale a Toulouse, bon élève (16 en maths)",
     {"statut": "parent", "niveau_actuel": "terminale"}),                       # « 16 en maths » n'est pas une moyenne
    ("je suis en MPSI a Fermat et je craque, je veux aller en fac de maths en L2",
     {"niveau_actuel": "bac+1", "statut": "etudiant"}),                          # « en L2 » est une cible
    ("j'ai arrêté la spé maths en terminale (je fais maths complémentaires)",
     {"niveau_actuel": "terminale", "statut": "lyceen", "voie_bac": "generale",
      "specialites": ["maths_complementaires"]}),                                 # une spé suivie dit la voie générale
    ("je suis a Bordeaux, spé SVT physique, je pensais kiné", {"voie_bac": "generale",
                                                              "specialites": ["physique_chimie", "svt"]}),
    ("je suis en bac pro CIEL près de Strasbourg, j'ai 13 de moyenne, en alternance si possible",
     {"statut": "lyceen", "voie_bac": "professionnelle", "moyenne": 13.0, "alternance": "souhaitee"}),
])
def test_l3b_regles(message, attendu):
    assert extraire(message) == attendu


def _tour_l3b(message, profil_avant=None, **kw):
    from src.v2.profil import Profil
    h = Horloge()
    modele = ModeleFaux([_msg("Réponse.")], h)
    p = Pipeline(modele, outils=OutilsConnaissance(), classifieur=FiltreFaux(), sommeil=lambda s: None, horloge=h, **kw)
    etat = EtatConversation()
    if profil_avant:
        etat.profil = Profil(**profil_avant)
    r = p.repondre(message, etat)
    return r, etat, modele


def test_l3b_profil_rempli_avant_le_1er_appel_et_montre_au_modele():
    r, etat, modele = _tour_l3b("je suis en terminale spé maths NSI, 15 de moyenne", vitesse3=True)
    assert etat.profil.moyenne == 15.0 and etat.profil.statut == "lyceen"
    assert r["trace"]["profil_par_le_code"]["specialites"] == ["mathematiques", "nsi"]
    assert "15" in modele.recus[0]["messages"][0]["content"]       # le prompt de système porte le profil


def test_l3b_jamais_d_ecrasement():
    _, etat, _ = _tour_l3b("je suis en terminale, 15 de moyenne", profil_avant={"moyenne": 12.0}, vitesse3=True)
    assert etat.profil.moyenne == 12.0 and etat.profil.niveau_actuel == "terminale"


def test_l3b_absent_hors_v2u_et_falsification(monkeypatch):
    r, etat, _ = _tour_l3b("je suis en terminale, 15 de moyenne")
    assert etat.profil.moyenne is None and "profil_par_le_code" not in r["trace"]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "profil_par_le_modele")
    r, etat, _ = _tour_l3b("je suis en terminale, 15 de moyenne", vitesse3=True)
    assert etat.profil.moyenne is None                                         # le 1er test de L3b rougirait


# M2 : homonymes tranchés par les formations (hors ligne : communes et recherches simulées ; en vrai : test_base_m2_*)
MONTREUILS = [{"nom": "Montreuil", "code_insee": "93048", "code_departement": "93"},
              {"nom": "Montreuil", "code_insee": "62588", "code_departement": "62"},
              {"nom": "Montreuil", "code_insee": "85148", "code_departement": "85"}]


def _homonymes(monkeypatch, avec_formations, communes=("Montreuil",), vitesse3=True):
    import src.v2.outils as mod
    monkeypatch.setattr(mod.bc, "trouver_commune", lambda base, nom, *a: MONTREUILS if nom == "Montreuil" else [])
    o = _outils_sans_base(vitesse3=vitesse3)
    o._local = __import__("types").SimpleNamespace(base="base simulée")
    o.chercher_formations = lambda q, etat=None: Resultat(
        texte="", meta={"nb_resultats": 3 if q.communes[0] in avec_formations else 0})
    return o._homonymes_tranches(ChercherFormations(communes=list(communes), filieres=["Informatique"]), None)


def test_m2_homonyme_tranche_par_le_seul_qui_a_des_formations(monkeypatch):
    p, notes = _homonymes(monkeypatch, {"93048"})
    assert p.communes == ["93048"] and "compris comme Montreuil (93, 93048)" in notes[0]


def test_m2_homonymes_ambigus_ou_absents_inchanges(monkeypatch):
    for avec in ({"93048", "62588"}, set()):                        # deux ont des formations, ou aucun : on ne tranche pas
        p, notes = _homonymes(monkeypatch, avec)
        assert p.communes == ["Montreuil"] and notes == []
    p, notes = _homonymes(monkeypatch, {"93048"}, communes=("93100",))     # un code postal n'est pas un nom
    assert p.communes == ["93100"] and notes == []


def test_m2_homonymes_absent_hors_v2u_et_falsification(monkeypatch):
    p, notes = _homonymes(monkeypatch, {"93048"}, vitesse3=False)
    assert p.communes == ["Montreuil"] and notes == []
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "homonyme_non_tranche")
    p, notes = _homonymes(monkeypatch, {"93048"})
    assert p.communes == ["Montreuil"] and notes == []               # le 1er test des homonymes rougirait


# M2 : sigle de mention de licence dans `suites` (hors ligne : liens simulés ; en vrai : test_base_m2_sigle_*)
MIASHS_LONG = "Mathématiques et informatique appliquées aux sciences humaines et sociales"


def _sigle(mention, vitesse3=True):
    from src.v2.outils import Suites
    lignes = [("dn:licence:MATHEMATIQUES ET INFORMATIQUE APPLIQUEES AUX SCIENCES HUMAINES ET SOCIALES", MIASHS_LONG),
              ("dn:licence:MATHEMATIQUES", "Mathématiques")]
    o = _outils_sans_base(vitesse3=vitesse3)
    con = __import__("types").SimpleNamespace(execute=lambda *a: lignes)
    o._local = __import__("types").SimpleNamespace(base=__import__("types").SimpleNamespace(con=con))
    return o._mention_par_sigle(Suites(mention=mention))


def test_m2_sigle_de_licence_lu_dans_suites():
    p, note = _sigle("MIASHS")
    assert p.mention == MIASHS_LONG and note == f"« MIASHS » compris comme la mention de licence « {MIASHS_LONG} »."


@pytest.mark.parametrize("mention", ["SES", "TSI", "MPSI", "Mathématiques", "XYZ"])
def test_m2_sigle_sans_licence_unique_inchange(mention):
    """SES : sa lecture (sciences économiques et sociales) n'est pas une licence ; TSI, MPSI : des prépas ; une
    mention écrite en entier ou un sigle inconnu : rien à lire."""
    p, note = _sigle(mention)
    assert p.mention == mention and note is None


def test_m2_sigle_absent_hors_v2u_et_falsification(monkeypatch):
    assert _sigle("MIASHS", vitesse3=False) == (_sigle("MIASHS", vitesse3=False)[0], None)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "sigle_de_licence_ignore")
    p, note = _sigle("MIASHS")
    assert p.mention == "MIASHS" and note is None                     # le 1er test du sigle rougirait


# ─────────────────────────── Sur la base v2t (tour de Jarvis) : M2 et M4 en vrai ───────────────────────────

base_v2t = pytest.mark.skipif(not BASE_V2T or not __import__("pathlib").Path(BASE_V2T).exists(),
                              reason="base v2t absente (tour de Jarvis)")


def _outils_v2u():
    o = Outils(chemin_base=BASE_V2T, conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_perimetre()
    o.activer_vitesse3()
    return o


@base_v2t
def test_base_m2_montreuil_tranche():
    """V-INF-13.0 : « Villetaneuse ou Montreuil », BUT informatique ; seul Montreuil (93) en a un."""
    r = _outils_v2u().executer("chercher_formations", json.dumps(
        {"communes": ["Villetaneuse", "Montreuil"], "filieres": ["Informatique"], "types": ["but"]}), EtatConversation())
    assert not r.erreur and "compris comme Montreuil (93" in r.texte, r.texte[:400]


@base_v2t
def test_base_m2_sans_rayon_accepte_et_elargi():
    r = _outils_v2u().executer("chercher_formations", json.dumps(
        {"pres_de": {"commune": "Rodez"}, "filieres": ["Informatique"], "types": ["but"]}), EtatConversation())
    assert not r.erreur and r.texte.startswith("Rayon choisi par l'outil"), r.texte[:300]


@base_v2t
def test_base_m4_salaire_des_masters_quand_on_le_demande():
    etat = EtatConversation()
    etat.messages_eleve.append("c'est quoi le salaire en sortie de MIAGE en général ?")
    r = _outils_v2u().executer("chercher_masters", json.dumps({"mention_contient": "MIAGE"}), etat)
    assert r.meta.get("a_la_demande"), r.texte[-600:]


def test_m4_salaire_des_masters_lu_dans_les_lignes_d_insertion():
    """Mesure du 30/10 (base du gel v2t) : le salaire d'un master vit dans `fiche["insertion"]`, pas dans `valeurs`."""
    o = _outils_sans_base()
    o.libelles = {}
    fiche = {"valeurs": {}, "insertion": [{"salaire_median_net_12m_eur": 2100.0, "dispositif": "InserSup",
                                           "promotion": "2022", "diplome": "MIAGE", "etablissement": "Toulouse",
                                           "source_id": "insersup"}]}
    r = Resultat(texte="1 formation(s) trouvée(s)", ids=["mm:1"], meta={"nb_resultats": 1})
    etat = EtatConversation()
    etat.messages_eleve.append("c'est quoi le salaire en sortie de MIAGE ?")
    r = o._a_la_demande("chercher_masters", r, etat, lire=lambda i: fiche, f=_FormatsSimules())
    assert r.meta.get("a_la_demande") == 1 and "salaire net mensuel médian à 12 mois 2" in r.texte
    assert [v["cle"] for v in r.valeurs] == ["insertion.salaire_median_net_12m_eur"]
    vide = o._a_la_demande("chercher_masters", Resultat(texte="", ids=["mm:1"], meta={}), etat,
                           lire=lambda i: {"valeurs": {}, "insertion": []}, f=_FormatsSimules())
    assert "a_la_demande" not in vide.meta                       # témoin : sans ligne d'insertion, rien


@base_v2t
def test_base_m2_sigle_miashs_dans_suites():
    r = _outils_v2u().executer("suites", json.dumps({"mention": "MIASHS"}), EtatConversation())
    assert not r.erreur and r.texte.startswith("« MIASHS » compris comme la mention de licence"), r.texte[:300]
