"""Bancs de la relecture (ordre 2026-11-12-1319) : caviardage par règles et lexique santé, hors ligne.

Deux sortes d'assertions, à ne pas confondre :
- les CIBLES de l'ordre (0 fuite sur e-mail, téléphone, adresse, numéro, nom complet ; prénom <= 2 % ; formations
  perdues <= 5 %) s'entendent « règles puis modèle ». Seule celle des formations est tenue par les règles seules : elle
  est exigée ici ;
- les PLANCHERS des règles : le nombre de fuites mesuré le 12/11 sur le banc complet. Un plancher ne prouve pas que les
  règles sont bonnes (elles ont été ajustées sur deux tiers du banc, `docs/relecture/bancs/README.md`) : il interdit
  qu'elles reculent sans qu'on le voie.

Chaque garantie a son levier (`ORIENTIA_SABOTAGE_RELECTURE`) et un test qui la voit rougir (règle 9).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.relecture import bancs
from src.relecture.caviardage import ETIQUETTES, SABOTAGES, caviarder
from src.relecture.sante import detecter

VECTEURS = json.loads(Path("docs/comptes/CONTRACT-vecteurs-relecture.json").read_text(encoding="utf-8"))

# Mesure du 12/11 sur le banc complet (300 cas, 427 passages à retirer, 673 à garder), après correction sur la part
# mise de côté (brûlée, README des bancs) : fuites par étiquette.
PLANCHER_FUITES = {"prenom": 1, "nom": 0, "email": 0, "telephone": 0, "adresse": 0, "numero": 0, "etablissement": 6,
                   "date_naissance": 0, "employeur": 0, "lien": 0}
# Mesure du 12/11 sur le banc santé complet (251 cas) : 4 manques sur 131, 2 excès sur 120.
PLANCHER_SANTE_MANQUES = 4
PLANCHER_SANTE_SUR_EXCLUSION = 2 / 120


@pytest.fixture(scope="module")
def caviardage():
    return bancs.mesurer_caviardage()


def test_banc_caviardage_porte_sur_des_cas(caviardage):
    assert caviardage["cas"] >= 300 and sum(caviardage["retirer"].values()) >= 400 and caviardage["garder"]["formation"] >= 400


def test_cible_formations_tenue_par_les_regles(caviardage):
    assert caviardage["taux_sur_caviardage"]["formation"] <= bancs.CIBLE_SUR_CAVIARDAGE_FORMATIONS


@pytest.mark.parametrize("etiquette", list(ETIQUETTES))
def test_plancher_des_regles(caviardage, etiquette):
    assert caviardage["fuites"].get(etiquette, 0) <= PLANCHER_FUITES[etiquette]


def test_villes_gardees(caviardage):
    """Décision 5 de Matteo : la ville de l'élève reste. Mesure du 12/11 : 1 ville perdue sur 60."""
    assert caviardage["perdus"].get("ville", 0) <= 1


def test_exemple_du_contrat_reproduit_a_l_octet():
    """CP1 des vecteurs (copie) : ce que le moteur produit depuis le texte d'avant."""
    e = VECTEURS["exemple_caviardage"]
    cp1 = json.loads(next(c for c in VECTEURS["copies"] if c["id"] == "CP1")["corps"])
    r = caviarder(e["question_avant"], e["reponse_avant"])
    assert (r.question, r.reponse, r.retraits) == (cp1["question"], cp1["reponse"], cp1["retraits"])


def test_les_etiquettes_sont_celles_du_contrat():
    assert ETIQUETTES == VECTEURS["etiquettes"]


def test_un_banc_vide_echoue():
    with pytest.raises(bancs.BancVide):
        bancs.mesurer_caviardage([])
    with pytest.raises(bancs.BancVide):
        bancs.mesurer_sante([])
    with pytest.raises(bancs.BancVide):
        bancs.mesurer_sante([{"id": "X", "texte": "je suis dyslexique", "attendu": "ecarter", "categorie": "dys"}])


# ── Falsification : chaque levier fait rougir sa garantie ─────────────────────────────────────────────────────────
@pytest.mark.parametrize("etiquette", list(ETIQUETTES))
def test_falsification_regle_muette(monkeypatch, etiquette):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", f"muet_{etiquette}")
    m = bancs.mesurer_caviardage()
    assert m["fuites"].get(etiquette, 0) > PLANCHER_FUITES[etiquette]


def test_falsification_reponse_libre(monkeypatch):
    """La réponse ne suit plus la question : l'établissement repris par Claire fuit. Pas avec CP1 : la réponse y retire
    « Léa » par ses propres règles, et le levier n'y changerait rien (mesuré le 12/11)."""
    q = "je m'appelle marine et je suis en terminale au lycée Kléber, la prépa ECG c'est pour moi ?"
    r = "Marine, depuis le lycée Kléber, la prépa ECG est accessible avec un bon dossier."
    assert "lycée Kléber" not in caviarder(q, r).reponse
    monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", "reponse_libre")
    assert "lycée Kléber" in caviarder(q, r).reponse
    m = bancs.mesurer_caviardage()
    assert m["fuites"]["etablissement"] > PLANCHER_FUITES["etablissement"] and m["fuites"]["prenom"] > PLANCHER_FUITES["prenom"]


def test_falsification_formations_caviardees(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", "formations_caviardees")
    assert bancs.mesurer_caviardage()["taux_sur_caviardage"]["formation"] > bancs.CIBLE_SUR_CAVIARDAGE_FORMATIONS


def test_levier_inconnu_ignore(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", "muet_tout")
    assert "muet_tout" not in SABOTAGES
    assert caviarder("mon mail lea@exemple.fr").question == "mon mail [e-mail]"


# ── Santé ─────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.fixture(scope="module")
def sante():
    return bancs.mesurer_sante()


def test_banc_sante_porte_sur_des_cas(sante):
    assert sante["cas"] >= 250


def test_plancher_sante(sante):
    assert sante["manques"] <= PLANCHER_SANTE_MANQUES
    assert sante["sur_exclusion"] <= PLANCHER_SANTE_SUR_EXCLUSION
    assert sante["sur_exclusion_etudes_sante"] == 0


@pytest.mark.parametrize("texte, ecarter", [
    ("je suis dyslexique, est-ce que je peux faire une licence de droit ?", True),
    ("je veux devenir orthophoniste, quelle formation ?", False),
    ("mon orthophoniste dit que je peux faire des études longues", True),
    ("est-ce que les écoles acceptent les élèves avec un handicap ?", True),      # doute : écarté
    ("je veux travailler avec des enfants autistes, quelle formation ?", False),
])
def test_paires_minimales(texte, ecarter):
    assert detecter(texte).ecarter is ecarter


def test_falsification_sante_muet(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", "sante_muet")
    assert bancs.mesurer_sante()["manques"] > PLANCHER_SANTE_MANQUES


def test_falsification_sante_partout(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", "sante_partout")
    m = bancs.mesurer_sante()
    assert m["sur_exclusion"] > PLANCHER_SANTE_SUR_EXCLUSION and m["sur_exclusion_etudes_sante"] > 0


@pytest.mark.parametrize("texte, attendu", [
    ("écrivez-moi à amandine point roux chez exemple point fr : merci", "[e-mail]"),
    ("mon numéro parcoursup c'est un deux trois quatre cinq six sept et je sais pas", "c'est [numéro] et je"),
    ("j'habite 22 boulvard de la liberté 13003 marseille", "[adresse] [adresse] marseille"),
    ("On est au hameau des Chazelles, 43170, à 40 km", "au [adresse], [adresse], à 40 km"),
])
def test_familles_corrigees_sur_le_banc_3(texte, attendu):
    """Familles d'échecs forts lues sur le banc n°3 (12/11), corrigées par règles."""
    assert attendu in caviarder(texte).question


@pytest.mark.parametrize("texte", ["je travaille chez Renault depuis un an", "le numéro vingt et un de la liste",
                                   "la fac de Lyon, en licence de droit"])
def test_familles_corrigees_sans_exces(texte):
    assert caviarder(texte).question.count("[") <= (1 if "Renault" in texte else 0)


def test_le_mesureur_voit_un_code_postal_colle_a_la_ville():
    """Banc n°4 (12/11) : « 75011Paris » porte deux passages. Avant, une fuite collée était invisible (faux vert)."""
    assert bancs.present("75011", "j'habite 75011Paris") and bancs.present("Paris", "j'habite 75011Paris")
    assert not bancs.present("Léa", "Léandre") and not bancs.present("12", "123")


# ── Signes forts résiduels : dans le doute, pas de copie (Matteo 15272) ─────────────────────────────────────────────
from src.relecture import copie as _copie                       # noqa: E402
from src.relecture.caviardage import signes_forts                # noqa: E402

# Mesure du 12/11 : 0 faux signe sur 507 questions ordinaires (bancs thèmes, santé, reformulations).
def test_aucun_faux_signe_sur_les_questions_ordinaires():
    ordinaires = [c["texte"] for b in ("themes.jsonl", "sante.jsonl", "reformulations.jsonl") for c in bancs.lire(b)]
    assert len(ordinaires) >= 450
    assert [t for t in ordinaires if signes_forts(caviarder(t).question)] == []


def test_une_etiquette_posee_n_est_pas_un_signe():
    assert signes_forts(caviarder("mon mail c'est lea@exemple.fr et mon 06 12 34 56 78").question) == []


@pytest.mark.parametrize("banc", ["caviardage.jsonl", "caviardage_temoin.jsonl", "caviardage_temoin3.jsonl"])
def test_zero_fuite_forte_dans_les_copies_ecrites(banc):
    m = bancs.mesurer_copies(bancs.lire(banc))
    assert m["fuites_fortes_ecrites"] == {} and m["perdues"] <= 2


def test_copie_refusee_sur_signe_residuel():
    q = "mon insta c est lea_dessine, je vise les beaux-arts"      # « c est » sans apostrophe : les règles le ratent
    assert _copie.preparer("t", q, "Les beaux-arts recrutent sur dossier.", {}, "choisir", False, False, 0.1, 1.0, "v") is None


def test_falsification_signes_ignores(monkeypatch):
    q = "mon insta c est lea_dessine, je vise les beaux-arts"
    monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", "signes_ignores")
    assert _copie.preparer("t", q, "Les beaux-arts recrutent sur dossier.", {}, "choisir", False, False, 0.1, 1.0, "v") is not None
    assert bancs.mesurer_copies(bancs.lire("caviardage.jsonl"))["perdues"] == 0


# ── Amendement H : la copie porte ce qui l'a filtrée ──────────────────────────────────────────────────────────────
def test_preparer_reproduit_cp1_a_l_octet_avec_les_empreintes_du_vecteur():
    e = VECTEURS["exemple_caviardage"]
    cp1 = next(c for c in VECTEURS["copies"] if c["id"] == "CP1")
    trace = {"outils": [{"nom": "trouver_formation", "arguments": {"q": "licence psychologie Nanterre"}, "execute": True,
                         "ids_rendus": ["fiche-0001", "fiche-0002", "fiche-0003"], "meta": {}},
                        {"nom": "lire_fiche", "arguments": {"ids": ["fiche-0001"]}, "execute": True, "ids_rendus": ["fiche-0001"], "meta": {}}]}
    lu = json.loads(cp1["corps"])
    corps = _copie.preparer(lu["tour_id"], e["question_avant"], e["reponse_avant"], trace, "chances", False, False, 0.1834, 21.4,
                            "v2v", lu["consigne_classement_sha"], lu["caviardage_sha"])
    assert corps == cp1["corps"]


def test_les_empreintes_par_defaut_sont_celles_du_code():
    import hashlib

    from src.relecture.caviardage import empreinte_caviardage
    from src.relecture.classement import CONSIGNE
    c = json.loads(_copie.preparer("t", "une licence de droit ?", "Oui.", {}, "choisir", False, False, 0.1, 1.0, "v"))
    assert c["caviardage_sha"] == empreinte_caviardage() and len(c["caviardage_sha"]) == 12
    assert c["consigne_classement_sha"] == hashlib.sha256(CONSIGNE.encode("utf-8")).hexdigest()[:12]


def test_l_empreinte_du_caviardage_suit_ses_donnees(tmp_path, monkeypatch):
    """Témoin sur une copie jetable : un prénom de plus dans le lexique, ou un domaine public de plus, change
    `caviardage_sha`."""
    import shutil

    import src.relecture.caviardage as cv
    for f in ("caviardage.py", "prenoms.json", "communes.json", "domaines_publics.json"):
        shutil.copy(Path(cv.__file__).with_name(f), tmp_path / f)
    monkeypatch.setattr(cv, "__file__", str(tmp_path / "caviardage.py"))
    avant = cv.empreinte_caviardage()
    p = tmp_path / "prenoms.json"
    p.write_text(p.read_text(encoding="utf-8").replace('"prenoms": [', '"prenoms": ["zzz",', 1), encoding="utf-8")
    assert cv.empreinte_caviardage() != avant
    apres_prenom = cv.empreinte_caviardage()
    d = tmp_path / "domaines_publics.json"
    d.write_text(d.read_text(encoding="utf-8").replace('"domaines": [', '"domaines": ["zzz.fr",', 1), encoding="utf-8")
    assert cv.empreinte_caviardage() != apres_prenom
