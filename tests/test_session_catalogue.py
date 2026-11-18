"""Lignes de session pilotées par un catalogue (src/collect/session_catalogue.py), hors ligne, sur des données fabriquées.

Chaque garantie de la conception (docs/catalogue/CONCEPTION-repetition-2026.md, section 4) a son test, et chaque test
est rejoué sous son levier ORIENTIA_SABOTAGE_CATALOGUE : il doit alors rougir (règle 9).
"""
from __future__ import annotations

import csv
from pathlib import Path

import json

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


# ── B445 : classement des neuves non classées (docs/catalogue/b445/LECTURE-B445.md) ────────────────────────────────
ENTETE_TABLE = ["id", "critere", "valeur", "espace", "fili", "form_lib_voe_acc", "fil_lib_voe_acc", "statut", "relu_par",
                "relu_le", "preuve", "note"]


def _ligne_table(id_, critere, valeur, groupe, espace="psup", statut="valide"):
    return {"id": id_, "critere": critere, "valeur": valeur, "espace": espace, "fili": groupe[0],
            "form_lib_voe_acc": groupe[1], "fil_lib_voe_acc": groupe[2], "statut": statut,
            "relu_par": "test" if statut == "valide" else "", "relu_le": "2026-11-17" if statut == "valide" else ""}


@pytest.fixture
def jeu_b445(tmp_path):
    psup = [
        _psup("1", fili="Licence", form="Licence - Sciences humaines et sociales", fil="Histoire"),
        _psup("2", fili="Licence", form="Licence - Sciences humaines et sociales", fil="Histoire"),
        _psup("3", fili="Licence", form="Licence - Arts-lettres-langues", fil="Histoire"),
        _psup("4", fili="Licence", form="Licence - Arts", fil="Musicologie"),           # même code, mention différente
        _psup("5", fili="Licence", form="Licence - Arts", fil="Cinéma"),
        _psup("6", fili="Autre formation", form="DSP", fil="DSP - Ancien"),             # sortie en 2026 : code 700 appris
    ]
    cat = [
        _cat("1", "300", "Licence - Histoire", tf="Licence"),
        _cat("2", "300", "Licence - Histoire", tf="Licence"),
        _cat("3", "300", "Licence - Histoire", tf="Licence"),
        _cat("4", "400", "Licence - Musicologie", tf="Licence"),
        _cat("5", "400", "Licence - Cinéma", tf="Licence"),
        _cat("40", "300", "Licence - Histoire - Parcours Monde", tf="Licence"),      # mention commune : groupe fréquent
        _cat("41", "400", "Licence - Arts du spectacle", tf="Licence"),              # mentions différentes : dehors
        _cat("42", "700", "DSP - Neuf", tf="Diplômes d'université"),                  # code connu par les sorties 2025
        _cat("43", "800", "Formation professionnelle - Gestionnaire paie (Bac +3)", tf="Formations professionnelles"),
        _cat("44", "801", "CUPGE - Informatique", tf="Licence sélective"),             # ligne par gta
        _cat("45", "802", "Formation non relue - X", tf="Licence"),                   # ligne de table non relue
        _cat("46", "300", "Licence - Histoire", tf="Licence"),                        # déjà au catalogue 2025, sans chiffres
    ]
    precedent = [{"gta": g, "code_formation": c} for g, c in
                 (("1", "300"), ("2", "300"), ("3", "300"), ("4", "400"), ("5", "400"), ("6", "700"), ("46", "300"))]
    table = [
        _ligne_table("P", "prefixe_nom", "Formation professionnelle - ", ("Autre formation", "Formation professionnelle",
                                                                          "{reste}")),
        _ligne_table("G", "gta", "44", ("Autre formation", "CUPGE - Sciences, technologie, santé", "Informatique")),
        _ligne_table("N", "prefixe_nom", "Formation non relue - ", ("Licence", "Licence", "{reste}"), statut="a_relire"),
    ]
    return (_ecrire(tmp_path / "cat.csv", ENTETE_CAT, cat),
            {"psup": _ecrire(tmp_path / "psup.csv", ENTETE_PSUP, psup),
             "app": _ecrire(tmp_path / "app.csv", ENTETE_APP, [])},
            _ecrire(tmp_path / "c25.csv", ["gta", "code_formation"], precedent),
            _ecrire(tmp_path / "table.csv", ENTETE_TABLE, table))


def _construire_b445(jeu_b445):
    cat, sessions, precedent, table = jeu_b445
    fichiers, rapport = sc.construire("2026", cat, sessions, precedent, sc.charger_table(table))
    return {li["cod_aff_form"]: li for li in fichiers["sorties"]["psup"]}, rapport


def test_b445_mention_commune_garde_filiere_et_mention(jeu_b445):
    lignes, rapport = _construire_b445(jeu_b445)
    assert (lignes["40"]["fili"], lignes["40"]["form_lib_voe_acc"], lignes["40"]["fil_lib_voe_acc"]) == \
        ("Licence", "Licence - Sciences humaines et sociales", "Histoire")      # 2 contre 1
    assert "41" not in lignes and "41" in rapport["ids_non_classes"]           # Musicologie ou Cinéma : rien de deviné


def test_b445_code_appris_sur_les_sorties_de_2025(jeu_b445):
    lignes, _ = _construire_b445(jeu_b445)
    assert lignes["42"]["fil_lib_voe_acc"] == "DSP - Ancien"


def test_b445_table_par_prefixe_et_par_gta_relues_seulement(jeu_b445):
    lignes, rapport = _construire_b445(jeu_b445)
    assert lignes["43"]["fil_lib_voe_acc"] == "Gestionnaire paie (Bac +3)"
    assert lignes["43"]["form_lib_voe_acc"] == "Formation professionnelle"
    assert lignes["44"]["form_lib_voe_acc"] == "CUPGE - Sciences, technologie, santé"
    assert "45" not in lignes and "45" in rapport["ids_non_classes"]           # ligne non relue : sans effet


def test_b445_neuve_deja_au_catalogue_precedent(jeu_b445):
    _, rapport = _construire_b445(jeu_b445)
    assert rapport["ids_sans_chiffres_publies"]["psup"] == ["46"]
    assert "40" in rapport["ids_neuves"]["psup"] and "40" not in rapport["ids_sans_chiffres_publies"]["psup"]


def test_b445_ligne_de_table_validee_sans_relecteur_refusee(tmp_path):
    t = _ecrire(tmp_path / "t.csv", ENTETE_TABLE, [dict(_ligne_table("X", "gta", "1", ("a", "b", "c")), relu_par="")])
    with pytest.raises(ValueError, match="sans relecteur"):
        sc.charger_table(t)


@pytest.mark.parametrize("levier,test", [
    ("mention_commune", test_b445_mention_commune_garde_filiere_et_mention),
    ("table", test_b445_table_par_prefixe_et_par_gta_relues_seulement),
    ("raison", test_b445_neuve_deja_au_catalogue_precedent),
])
def test_falsification_b445(levier, test, jeu_b445, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CATALOGUE", levier)
    with pytest.raises(AssertionError):
        test(jeu_b445)


# T-CATALOGUE-RAISON : contrôle de la base, relu sur le catalogue précédent brut (pas sur la liste du correctif).
PAGE_NEUVE = "formation nouvelle au catalogue 2026 : pas encore de session, donc pas de chiffres de candidats"


def _base_raisons(tmp_path, raisons: dict[str, str], pages: dict[str, str] | None = None):
    """`raisons` : raison du jeu Parcoursup par fiche ; `pages` : raison d'un chiffre de page publique de session 2025
    (par défaut, la bonne raison pour chaque vraie nouvelle de `raisons`, c'est-à-dire hors du catalogue 2025)."""
    import sqlite3
    con = sqlite3.connect(tmp_path / "b.sqlite")
    con.execute("CREATE TABLE valeur (id TEXT, session TEXT, statut TEXT, raison TEXT, source_id TEXT)")
    con.executemany("INSERT INTO valeur VALUES (?, '2025', 'non_disponible', ?, 'parcoursup_2025')", raisons.items())
    if pages is None:
        pages = {i: PAGE_NEUVE for i, r in raisons.items() if "nouvelle au catalogue" in r}
    con.executemany("INSERT INTO valeur VALUES (?, '2025', 'non_disponible', ?, 'page_publique_parcoursup')",
                    pages.items())
    return con


def _catalogue_precedent(monkeypatch, tmp_path, neuves):
    c25 = _ecrire(tmp_path / "c25.csv", ["gta", "code_formation"], [{"gta": "46", "code_formation": "1"}])
    monkeypatch.setattr(sc, "chemin_verifie", lambda nom: c25)
    monkeypatch.setattr(sc, "fiches_du_catalogue", lambda *_: {"neuves": neuves, "sorties": set(),
                                                             "sans_chiffres_publies": set()})


NOUVELLE = "formation absente des données Parcoursup 2025 : nouvelle au catalogue 2026, les chiffres de sa première session ..."
NON_PUBLIES = "formation absente des données Parcoursup 2025 : chiffres non publiés par Parcoursup pour cette formation"


def test_controle_raison_juste(monkeypatch, tmp_path):
    _catalogue_precedent(monkeypatch, tmp_path, {"psup:40", "psup:46"})
    con = _base_raisons(tmp_path, {"psup:40": NOUVELLE, "psup:46": NON_PUBLIES})
    assert sc.controler_raisons(con) == {}


def test_controle_raison_rougit_sur_une_raison_fausse(monkeypatch, tmp_path):
    _catalogue_precedent(monkeypatch, tmp_path, {"psup:40", "psup:46"})
    con = _base_raisons(tmp_path, {"psup:40": NOUVELLE, "psup:46": NOUVELLE})      # le défaut trouvé le 17/11
    assert [f[0] for f in sc.controler_raisons(con)["T-CATALOGUE-RAISON"]] == ["psup:46"]


def test_controle_raison_de_page_rougit_sur_page_non_relevee(monkeypatch, tmp_path):
    """Revue des 20 fiches du 17/11 : une vraie nouvelle dite « page publique non relevée » sur sa session 2025."""
    _catalogue_precedent(monkeypatch, tmp_path, {"psup:40", "psup:46"})
    con = _base_raisons(tmp_path, {"psup:40": NOUVELLE, "psup:46": NON_PUBLIES}, {"psup:40": "page publique non relevée"})
    assert [f[0] for f in sc.controler_raisons(con)["T-CATALOGUE-RAISON"]] == ["psup:40"]


def test_controle_raison_de_page_garde_celle_d_une_non_publiee(monkeypatch, tmp_path):
    """psup:46 existait en 2025 : « page publique non relevée » reste juste pour elle."""
    _catalogue_precedent(monkeypatch, tmp_path, {"psup:40", "psup:46"})
    con = _base_raisons(tmp_path, {"psup:40": NOUVELLE, "psup:46": NON_PUBLIES},
                        {"psup:40": PAGE_NEUVE, "psup:46": "page publique non relevée"})
    assert sc.controler_raisons(con) == {}


def test_controle_raison_de_page_rougit_sans_chiffre_de_page(monkeypatch, tmp_path):
    _catalogue_precedent(monkeypatch, tmp_path, {"psup:40"})
    con = _base_raisons(tmp_path, {"psup:40": NOUVELLE}, {})
    assert "T-CATALOGUE-RAISON" in sc.controler_raisons(con)


def test_controle_raison_rougit_sur_zero_fiche(monkeypatch, tmp_path):
    _catalogue_precedent(monkeypatch, tmp_path, {"psup:40"})
    con = _base_raisons(tmp_path, {})
    assert "T-CATALOGUE-RAISON" in sc.controler_raisons(con)


def test_contrat_lu_dans_le_catalogue():
    assert sc.contrat_du_catalogue("Publics") == "Public"
    assert sc.contrat_du_catalogue("Privés") == "Privé"
    assert sc.contrat_du_catalogue("Privés en contrat avec l’Etat / EESC") == "Privé"
    assert sc.contrat_du_catalogue("") == ""


# Le catalogue d'une base se lit dans la base (17/11 : même base, deux verdicts selon ORIENTIA_CATALOGUE du relecteur).
def _base_avec_catalogue(tmp_path, cat: dict | None):
    import sqlite3
    con = sqlite3.connect(tmp_path / "m.sqlite")
    con.execute("CREATE TABLE meta (cle TEXT, valeur TEXT)")
    con.execute("INSERT INTO meta VALUES ('entrees', ?)", (json.dumps({"catalogue": cat} if cat else {}),))
    return con


def _dossier_catalogue(tmp_path):
    d = tmp_path / "cat"
    d.mkdir()
    (d / "session_catalogue_2026.manifest.json").write_text("{}", encoding="utf-8")
    (d / "session_catalogue_2026.ids.json").write_text(json.dumps(
        {"ids_sortis": {"psup": ["1"]}, "ids_neuves": {"app": ["2"]}, "ids_sans_chiffres_publies": {}}), encoding="utf-8")
    return d


def test_catalogue_lu_dans_la_base_pas_dans_l_environnement(monkeypatch, tmp_path):
    d = _dossier_catalogue(tmp_path)
    monkeypatch.setenv("ORIENTIA_CATALOGUE_DIR", str(d))
    monkeypatch.delenv("ORIENTIA_CATALOGUE", raising=False)
    con = _base_avec_catalogue(tmp_path, {"annee": "2026", "manifeste_sha256": sc.sha256(d / "session_catalogue_2026.manifest.json")})
    fc = sc.fiches_du_catalogue(con)
    assert fc["sorties"] == {"psup:1"} and fc["neuves"] == {"psup_app:2"}
    monkeypatch.setenv("ORIENTIA_CATALOGUE", "2026")          # une base sans catalogue reste sans catalogue
    autre = tmp_path / "autre"
    autre.mkdir()
    assert sc.fiches_du_catalogue(_base_avec_catalogue(autre, None)) is None


def test_catalogue_de_la_base_introuvable_echoue(monkeypatch, tmp_path):
    d = _dossier_catalogue(tmp_path)
    monkeypatch.setenv("ORIENTIA_CATALOGUE_DIR", str(d))
    con = _base_avec_catalogue(tmp_path, {"annee": "2026", "manifeste_sha256": "0" * 64})   # autre manifeste
    with pytest.raises(ValueError, match="introuvable ou différent"):
        sc.fiches_du_catalogue(con)
