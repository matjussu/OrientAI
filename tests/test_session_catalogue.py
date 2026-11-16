"""Lignes de session pilotées par un catalogue (src/collect/session_catalogue.py), hors ligne, sur des données fabriquées.

Chaque garantie de la conception (docs/catalogue/CONCEPTION-repetition-2026.md, section 4) a son test, et chaque test
est rejoué sous son levier ORIENTIA_SABOTAGE_CATALOGUE : il doit alors rougir (règle 9).
"""
from __future__ import annotations

import csv
from pathlib import Path

import pytest

from src.collect import session_catalogue as sc

ENTETE_PSUP = ["session", "cod_aff_form", "cod_uai", "g_ea_lib_vx", "contrat_etab", "dep", "dep_lib", "region_etab_aff",
               "acad_mies", "ville_etab", "fili", "form_lib_voe_acc", "fil_lib_voe_acc", "lib_for_voe_ins",
               "lib_comp_voe_ins", "lien_form_psup", "g_olocalisation_des_formations", "etablissement_id_paysage",
               "taux_acces_ens", "voe_tot"]
ENTETE_APP = [c for c in ENTETE_PSUP if c != "etablissement_id_paysage"] + ["acad_mies_id"]
ENTETE_CAT = ["annee", "gta", "etab_uai", "etab_nom", "tc", "tf", "nm", "fl", "app", "region", "departement", "commune",
              "fiche", "etab_gps", "etablissement_id_paysage", "code_formation"]


def _ecrire(p: Path, entete: list[str], lignes: list[dict]) -> Path:
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=entete, delimiter=";")
        w.writeheader()
        for li in lignes:
            w.writerow({k: li.get(k, "") for k in entete})
    return p


def _psup(gta, uai="0750001A", fili="BTS", form="BTS - Services", fil="Tourisme", taux="55"):
    return {"session": "2025", "cod_aff_form": gta, "cod_uai": uai, "g_ea_lib_vx": "Lycée A", "contrat_etab": "Public",
            "dep": "75", "dep_lib": "Paris", "region_etab_aff": "Île-de-France", "acad_mies": "Paris",
            "ville_etab": "Paris", "fili": fili, "form_lib_voe_acc": form, "fil_lib_voe_acc": fil,
            "lib_for_voe_ins": f"{form} - {fil}", "taux_acces_ens": taux, "voe_tot": "100"}


def _cat(gta, code, nm, uai="0750001A", app="", tf="BTS - BTSA - BTSM", tc="Publics"):
    return {"annee": "2026", "gta": gta, "etab_uai": uai, "etab_nom": "Lycée A", "tc": tc, "tf": tf, "nm": nm,
            "fl": nm, "app": app, "region": "Île-de-France", "departement": "Paris", "commune": "Paris",
            "fiche": f"https://dossierappel.parcoursup.fr/fiche?g_ta_cod={gta}", "etab_gps": "48.8, 2.3",
            "code_formation": code}


@pytest.fixture
def jeu(tmp_path):
    psup = [
        _psup("1", fili="BTS", fil="Tourisme"),                                     # gardée
        _psup("2", fili="BTS", fil="Tourisme"),                                     # sortie du catalogue
        _psup("3", fili="Licence", form="Licence - Arts", fil="Musicologie"),        # gardée, code ambigu
        _psup("4", fili="Licence_Las", form="Licence - Arts", fil="Musicologie"),    # gardée, code ambigu
        dict(_psup("5", uai="0200001C"), dep="20", dep_lib="", acad_mies="Corse"),  # code sans nom (cas réel de 2025)
    ]
    cat = [
        _cat("1", "100", "BTS - Services - Tourisme"),
        _cat("3", "200", "Licence - Musicologie", tf="Licence"),
        _cat("4", "200", "Licence - Musicologie - Accès Santé (LAS)", tf="Etudes de santé,Licence"),
        _cat("5", "100", "BTS - Services - Tourisme", uai="0200001C"),
        _cat("10", "100", "BTS - Services - Tourisme"),                              # neuve, code univoque
        _cat("11", "200", "Licence - Musicologie - Accès Santé (LAS)", tf="Etudes de santé,Licence"),  # ambigu, LAS
        _cat("12", "200", "Licence - Musicologie", tf="Licence", uai="0999999Z"),    # ambigu, non LAS, étab inconnu
        _cat("13", "999", "Licence - Professorat des écoles", tf="Licence,LPE"),      # code inconnu : dehors
        dict(_cat("14", "100", "BTS - Services - Tourisme", uai="0888888Y"), departement="Atlantis"),  # dép. inconnu
        dict(_cat("15", "100", "BTS - Services - Tourisme", uai="0777777X"), commune=""),  # sans commune : dehors
        dict(_cat("16", "100", "BTS - Services - Tourisme", uai="0666666W"), departement=""),  # sans département
        _cat("20", "100", "BTS - Services - Tourisme", app="Formations en apprentissage"),  # neuve en apprentissage
    ]
    app = [dict(_psup("30"), acad_mies_id="A01")]
    return (_ecrire(tmp_path / "cat.csv", ENTETE_CAT, cat),
            {"psup": _ecrire(tmp_path / "psup.csv", ENTETE_PSUP, psup),
             "app": _ecrire(tmp_path / "app.csv", ENTETE_APP, app)})


def _construire(jeu):
    cat, sessions = jeu
    fichiers, rapport = sc.construire("2026", cat, sessions)
    lignes = {e: {li["cod_aff_form"]: li for li in v} for e, v in fichiers["sorties"].items()}
    return lignes, rapport


def test_une_ligne_par_gta_du_catalogue_et_aucune_autre(jeu):
    lignes, rapport = _construire(jeu)
    assert set(lignes["psup"]) == {"1", "3", "4", "5", "10", "11", "12"}
    assert set(lignes["app"]) == {"20"}
    assert rapport["ids_sortis"]["psup"] == ["2"] and rapport["ids_sortis"]["app"] == ["30"]


def test_une_neuve_ne_recoit_aucun_chiffre(jeu):
    lignes, _ = _construire(jeu)
    for g in ("10", "11", "12"):
        assert lignes["psup"][g]["taux_acces_ens"] == "" and lignes["psup"][g]["voe_tot"] == ""
        assert lignes["psup"][g]["session"] == "2026"
    assert lignes["psup"]["1"]["taux_acces_ens"] == "55" and lignes["psup"]["1"]["session"] == "2025"


def test_classement_univoque_acces_sante_et_refus(jeu):
    lignes, rapport = _construire(jeu)
    assert lignes["psup"]["10"]["fili"] == "BTS" and lignes["psup"]["10"]["fil_lib_voe_acc"] == "Tourisme"
    assert lignes["psup"]["11"]["fili"] == "Licence_Las"
    assert lignes["psup"]["12"]["fili"] == "Licence"
    assert "13" not in lignes["psup"] and "14" not in lignes["psup"]
    assert rapport["ids_non_classes"] == ["13", "14", "15", "16"]


def test_heritage_de_l_etablissement_et_rien_de_devine_sinon(jeu):
    lignes, rapport = _construire(jeu)
    assert lignes["psup"]["10"]["acad_mies"] == "Paris"
    # établissement inconnu : département et académie par le nom (univoques en 2025), le reste du catalogue seul
    assert lignes["psup"]["12"]["dep"] == "75" and lignes["psup"]["12"]["acad_mies"] == "Paris"
    assert lignes["psup"]["12"]["contrat_etab"] == "Public" and lignes["psup"]["12"]["g_ea_lib_vx"] == "Lycée A"
    assert rapport["neuves_etab_inconnu"]["psup"] == 1


def test_temoin_du_classement_sur_les_formations_connues(jeu):
    _, rapport = _construire(jeu)
    t = rapport["temoin_classement_sur_2025"]
    assert t["ambigues"] == 2 and t["justes"] == 2 and t["fausses"] == 0


def test_chemin_par_defaut_inchange(monkeypatch, tmp_path):
    vrai = tmp_path / "brut.csv"
    vrai.write_text("a;b\n1;2\n3;4\n", encoding="utf-8")
    monkeypatch.delenv("ORIENTIA_CATALOGUE", raising=False)
    monkeypatch.setattr(sc, "chemin_verifie", lambda nom: vrai)
    assert sc.chemin_session("psup").read_bytes() == vrai.read_bytes()


# Falsification : sous chaque levier, la garantie correspondante doit tomber.
@pytest.mark.parametrize("levier,test", [
    ("ligne", test_une_ligne_par_gta_du_catalogue_et_aucune_autre),
    ("chiffre", test_une_neuve_ne_recoit_aucun_chiffre),
    ("classement", test_classement_univoque_acces_sante_et_refus),
])
def test_falsification(levier, test, jeu, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CATALOGUE", levier)
    with pytest.raises(AssertionError):
        test(jeu)


def test_falsification_chemin_par_defaut(monkeypatch, tmp_path):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CATALOGUE", "defaut")
    with pytest.raises(AssertionError):
        test_chemin_par_defaut_inchange(monkeypatch, tmp_path)


def test_paysage_repli_sur_2025_pour_la_meme_formation(monkeypatch, tmp_path):
    c25 = _ecrire(tmp_path / "c25.csv", ["gta", "etablissement_id_paysage"],
                  [{"gta": "1", "etablissement_id_paysage": "AAA"}, {"gta": "2", "etablissement_id_paysage": "BBB"}])
    c26 = _ecrire(tmp_path / "c26.csv", ["gta", "etablissement_id_paysage"],
                  [{"gta": "1", "etablissement_id_paysage": ""}, {"gta": "2", "etablissement_id_paysage": "CCC"},
                   {"gta": "3", "etablissement_id_paysage": "DDD"}])
    monkeypatch.setattr(sc, "chemin_verifie", lambda nom: c25 if nom.endswith("2025") else c26)
    monkeypatch.delenv("ORIENTIA_CATALOGUE", raising=False)
    assert sc.paysage_par_gta() == {"1": "AAA", "2": "BBB"}
    monkeypatch.setenv("ORIENTIA_CATALOGUE", "2026")
    # perdu en 2026 : repli sur 2025 ; changé : celui de 2026 ; neuf : celui de 2026
    assert sc.paysage_par_gta() == {"1": "AAA", "2": "CCC", "3": "DDD"}
