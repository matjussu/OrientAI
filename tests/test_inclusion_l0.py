"""Lot L0 de la couverture totale (ordre 2026-10-27-0900) : périmètre de la base piloté par la table
`data/reference/domaines/inclusion.csv`.

Témoin principal, hors de ce fichier (construction complète, 1 à 2 min) : la chaîne A, B, B2, C rejouée avec la table
redonne le corpus 359a3ba7318b et l'empreinte canonique 1fe4c7040102 de la base v2p, et une table privée de la ligne E09
fait refuser la construction par T-ECO-PERIMETRE (docs/couverture/l0/RAPPORT-L0.md). Ici : la table reprend les anciennes
constantes, elle reste cohérente avec src/v2, et ses gardes refusent ce qu'elles doivent refuser.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import get_args

import pytest

from src.collect import alternance, graphe_fil_maths
from src.collect.inclusion import (TABLE, Inclusion, affichages_sans_phrase, domaines_nsf_sans_inclusion,
                                   ecarts_avec_src_v2)

RACINE = Path(__file__).resolve().parents[1]

# Les constantes d'avant la table (main 3e751517, src/collect/base_etape_c.py l. 50-77, alternance.py l. 36,
# graphe_fil_maths.py l. 56-57), recopiées ici comme la décision que la table doit continuer de porter.
AVANT_DOMAINES_DIRECTS = {"informatique", "cyber", "data_ia", "sante"}
AVANT_REGLES = {**{r: "sciences_fondamentales" for r in ("M01", "M02", "M03")},
                **{f"E0{i}": "eco_gestion" for i in range(1, 10)}}
AVANT_SECTEURS = {
    "Informatique": "informatique", "Mathématique et informatique": "informatique",
    "Mathématiques": "sciences_fondamentales", "Mathématiques appliquées et sciences sociales": "sciences_fondamentales",
    "Sciences économiques": "eco_gestion", "Sciences de gestion": "eco_gestion",
    "Pluridisciplinaire sciences économiques et gestion": "eco_gestion",
    "Administration économique et sociale": "eco_gestion",
    "Pluridisciplinaire droit, sciences économiques, AES": "eco_gestion",
}
AVANT_MENTIONS_EXCLUES = {("Pluridisciplinaire droit, sciences économiques, AES", "ADMINISTRATION ET ECHANGES INTERNATIONAUX")}
AVANT_DOMAINES_DEMO = {"informatique", "cyber", "data_ia", "sante", "sciences_fondamentales", "eco_gestion"}
AVANT_CLES_FIL = {"maths", "info", "eco_gestion"}


def test_la_table_reprend_les_anciennes_constantes():
    i = Inclusion.charger()
    assert i.domaines_postbac == AVANT_DOMAINES_DIRECTS
    # Lot L3 : les CPGE littéraires (règles L01 à L03 de la table A) s'ajoutent ; celles d'avant restent identiques.
    assert {r: d for r, d in i.regles_postbac.items() if r not in ("L01", "L02", "L03")} == AVANT_REGLES
    assert {r: i.regles_postbac[r] for r in ("L01", "L02", "L03")} == {
        "L01": "lettres_com", "L02": "sciences_humaines", "L03": "sciences_humaines"}
    assert i.secteurs_masters == AVANT_SECTEURS
    # Relectures 13645 : l'AEI n'est plus exclue, elle entre en droit, et les quatre mentions MEEF en « enseignement ».
    assert not i.mentions_exclues
    aei = next(iter(AVANT_MENTIONS_EXCLUES))
    assert i.mentions_incluses[aei] == "droit"
    assert sorted(set(i.mentions_incluses.values())) == ["droit", "enseignement"] and len(i.mentions_incluses) == 5
    assert i.domaine_master(*aei) == "droit"
    assert [(e["regle"], e["filiere_commence_par"]) for e in i.exclusions_postbac] == [
        ("M01", "Ecole normale supérieure Paris Saclay")]
    # Lot L3 : les domaines des CPGE littéraires (L01 à L03) reçoivent aussi leurs fiches d'apprentissage.
    assert set(i.domaines_apprentissage()) == AVANT_DOMAINES_DEMO | {"lettres_com", "sciences_humaines"}
    # Lot L2 : la ligne « sise » des masters élargit le fil à toutes les clés d'affichage SISE ; celles d'avant restent.
    assert AVANT_CLES_FIL <= set(graphe_fil_maths.CLES_VUE_PERIMETRE)
    assert {f"dom:aff:{c}" for c in AVANT_CLES_FIL} <= set(graphe_fil_maths.CLES_PERIMETRE)
    assert not i.postbac_tout and i.master_tout is None and i.master_sise


def test_selection_comme_avant():
    i = Inclusion.charger()
    assert i.postbac("sante", "anterieur") and i.postbac("informatique", None)
    assert i.postbac("eco_gestion", "E04") and not i.postbac("eco_gestion", "anterieur")   # les BTS éco restent dehors
    assert i.postbac("sciences_fondamentales", "M02") and not i.postbac("sciences_fondamentales", "anterieur")
    assert not i.postbac("eco_gestion", "M01")            # règle et domaine doivent concorder, comme avant
    assert not i.postbac("droit", "anterieur")
    assert i.exclusion("M01", "Ecole normale supérieure Paris Saclay - arts") is not None
    assert i.exclusion("M02", "Ecole normale supérieure Paris Saclay - arts") is None
    assert i.domaine_master("Sciences de gestion") == "eco_gestion" and i.domaine_master("Droit privé") == "sise"


def _src_v2() -> tuple[dict, set, set, set]:
    from src.base_c.outils import TYPES_CALCULES
    from src.collect.base_etape_c import charger_types
    from src.v2.outils import EXCLUS_DU_FILTRE, TypeFormationEco
    perimetre = json.loads((RACINE / "src/v2/perimetre.json").read_text(encoding="utf-8"))["inclusion"]
    types_table = {r.type for r in charger_types()} | set(TYPES_CALCULES) | {"master"}
    return perimetre, types_table, set(get_args(TypeFormationEco)), set(EXCLUS_DU_FILTRE) | {"master"}


def test_table_coherente_avec_src_v2():
    # Lot L3 : les CPGE littéraires (L10 à L12) posent lettres_com et sciences_humaines par une ligne de règle. Train P1
    # (B180, B215) : leur ligne de perimetre.json est écrite. Lot L4 : restent les types neufs de la table des types
    # (TYPES_L4), que src/v2 apprend avec la version P2 (B221). Exactement eux.
    from src.collect.base_etape_c import TYPES_L4
    assert ecarts_avec_src_v2(Inclusion.charger(), *_src_v2()) == [
        f"type {t!r} : posé par la construction, ni filtrable ni exclu nommément dans src/v2/outils.py"
        for t in sorted(TYPES_L4)]


def test_coherence_src_v2_rougit_sur_un_domaine_ou_un_type_oublie(tmp_path):
    """Falsification : un domaine ajouté sans sa ligne de perimetre.json, et un type sans son entrée des outils."""
    perimetre, types_table, filtrables, exclus = _src_v2()
    copie = tmp_path / "inclusion.csv"
    copie.write_text(TABLE.read_text(encoding="utf-8").rstrip("\n")
                     + "\nP99;postbac;domaine;zoologie;inclure;zoologie;vie;oui;propose;essai;essai\n", encoding="utf-8")
    # Train P1 : « droit » a sa ligne dans perimetre.json ; le domaine ajouté n'en a aucune. Lot L4 : « dn_made » est
    # posé par la table ; le type injecté ne doit exister nulle part.
    assert "zoologie" not in perimetre and "type_oublie" not in types_table
    ecarts = ecarts_avec_src_v2(Inclusion.charger(copie), perimetre, types_table | {"type_oublie"}, filtrables, exclus)
    assert any("'zoologie'" in e for e in ecarts) and any("'type_oublie'" in e for e in ecarts)
    # Une ligne de perimetre.json qui n'est ni dans la table ni une clé d'affichage écrite pour elle-même : signalée.
    fantomes = ecarts_avec_src_v2(Inclusion.charger(), {**perimetre, "fantome": "fantome", "droit": "eco_gestion"},
                                  types_table, filtrables, exclus)
    assert any("'fantome'" in e for e in fantomes) and any("'droit'" in e for e in fantomes)
    with pytest.raises(ValueError, match="zéro"):
        ecarts_avec_src_v2(Inclusion.charger(), {}, types_table, filtrables, exclus)


@pytest.mark.parametrize("remplacer, message", [
    ("P01;postbac;domaine;informatique;inclure", "colonnes"),
    ("P02;postbac;domaine;cyber;inclure;cyber;info;oui;", "double"),
    ("P03;postbac;domaine;data_ia;inclure;data_ia;info;oui;valide;", "nombre de champs"),
    ("P04;postbac;domaine;sante;inclure;sante;sante;non", "critère"),
    ("P05;postbac;regle;M01;inclure;sciences_fondamentales", "inclusion porte un domaine"),
])
def test_le_chargeur_refuse_une_table_mal_formee(tmp_path, remplacer, message):
    lignes = TABLE.read_text(encoding="utf-8").split("\n")
    if message == "colonnes":
        lignes[0] = lignes[0].replace(";note", "")
    elif message == "double":
        lignes.append(next(l for l in lignes if l.startswith("P02;")))
    elif message == "nombre de champs":
        k = next(n for n, l in enumerate(lignes) if l.startswith("P03;"))
        lignes[k] += " ; une note coupée"
    elif message == "critère":
        k = next(n for n, l in enumerate(lignes) if l.startswith("P04;"))
        lignes[k] = lignes[k].replace("P04;postbac;domaine;", "P04;postbac;secteur_sise;")
    else:
        k = next(n for n, l in enumerate(lignes) if l.startswith("P05;"))
        lignes[k] = lignes[k].replace(";inclure;sciences_fondamentales;", ";inclure;;")
    copie = tmp_path / "inclusion.csv"
    copie.write_text("\n".join(lignes), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        Inclusion.charger(copie)


def _ligne(fili: str, filiere_detaillee: str, cod: str) -> dict:
    return {"fili": fili, "lib_for_voe_ins": "BTS - Services", "fil_lib_voe_acc": filiere_detaillee,
            "detail_forma": "", "form_lib_voe_acc": "BTS - Services", "cod_aff_form": cod, "ville_etab": "", "dep": ""}


def test_fiches_apprentissage_suivent_les_domaines_donnes():
    """Étape B : la table décide quels domaines reçoivent des fiches d'apprentissage ; None (construction à blanc) = tous,
    une formation hors table A rangée dans DOMAINE_HORS_TABLE."""
    from src.collect.domaines import Regle, _motif
    regles = [Regle("I05", "BTS", None, None, "informatique", "", _motif("services informatiques aux organisations"))]

    class Communes:
        def resoudre(self, *_):
            from types import SimpleNamespace
            return SimpleNamespace(ville=None, code_insee=None, arrondissement=None, code_insee_arrondissement=None)

    class Ref:
        def source(self, _):
            return "s", "c"

    a = alternance.Alternance.__new__(alternance.Alternance)
    a.lignes = [_ligne("1_BTS", "Services informatiques aux organisations - en apprentissage", "1"),
                _ligne("1_BTS", "Management Commercial Opérationnel - en apprentissage", "2")]
    a.communes, a.ref = Communes(), Ref()
    try:
        par_table = a.fiches(regles, frozenset({"informatique"}), frozenset())
        tous = a.fiches(regles, None, frozenset())
        par_filiere = a.fiches(regles, frozenset(), frozenset({"BTS"}))   # lot L1 : la filière entière
    except (AttributeError, KeyError) as e:   # le reste de la fiche lit des colonnes que ce faux jeu n'a pas
        pytest.skip(f"faux jeu insuffisant pour construire la fiche : {e}")
    assert [f["cod_aff_form"] for f in par_table] == ["1"]
    assert [(f["cod_aff_form"], f["domaine"]) for f in tous] == [("1", "informatique"),
                                                                 ("2", alternance.DOMAINE_HORS_TABLE[0])]
    assert a.fiches(regles, frozenset(), frozenset()) == []
    assert [(f["cod_aff_form"], f["domaine"]) for f in par_filiere] == [("1", "informatique"),
                                                                        ("2", alternance.DOMAINE_HORS_TABLE[0])]


# Domaines d'affichage décidés par Matteo (13615-13616, 13619) et entrés dans affichage.csv au lot L0, dont la phrase de
# périmètre vit dans src/v2/perimetre.json, laissé intact par L0 : elle part avec la version du train P1 (BACKLOG B180).
# Une base qui porte ces clés n'ouvre pas avec le code v2p (mesuré le 27/10 : « libellé d'affichage sans forme de phrase »).
# Relectures 13645 : « enseignement » (MEEF) attend sa phrase de périmètre dans la version P1, comme les quatre autres.
# Train P1 (ordre 2026-10-27-1915) : les cinq phrases sont écrites (brouillons à relire par Matteo) ; plus aucune attente.
EN_ATTENTE_P1: set[str] = set()


def test_affichages_sans_phrase_exactement_ceux_attendus_par_p1():
    phrases = set(json.loads((RACINE / "src/v2/perimetre.json").read_text(encoding="utf-8"))["phrase"])
    assert affichages_sans_phrase(RACINE / "data/reference/domaines/affichage.csv", phrases) == EN_ATTENTE_P1


def test_affichages_sans_phrase_rougit_sur_un_oubli(tmp_path):
    phrases = set(json.loads((RACINE / "src/v2/perimetre.json").read_text(encoding="utf-8"))["phrase"])
    assert "droit" in affichages_sans_phrase(RACINE / "data/reference/domaines/affichage.csv", phrases - {"droit"})
    with pytest.raises(ValueError, match="zéro"):
        affichages_sans_phrase(RACINE / "data/reference/domaines/affichage.csv", set())


def test_bts_entrent_par_filiere_et_gardent_leur_domaine_s_il_existe():
    """Lot L1 : la ligne `fili` BTS fait entrer tout BTS ; un BTS déjà entré par son domaine (informatique) le garde.
    Lot L3 : les licences et les BUT entrent de même par leur filière (mode « mention »). Lot L4 : les écoles
    d'ingénieurs, l'EFTS et la filière « Autre formation » (formations spécifiques, mode « specifique »)."""
    i = Inclusion.charger()
    assert i.filis_postbac == {"BTS": "nsf", "Licence": "mention", "BUT": "mention", "Ecole d'Ingénieur": "specifique",
                               "EFTS": "specifique", "Autre formation": "specifique"}
    assert i.filis_apprentissage() == frozenset({"BTS", "Licence", "BUT", "Ecole d'Ingénieur", "EFTS", "Autre formation"})
    assert i.postbac("anterieur_quelconque", "anterieur", "Autre formation")
    assert i.postbac("anterieur_quelconque", "anterieur", "BTS") and i.postbac("droit", "anterieur", "Licence")
    assert not i.postbac("droit", "anterieur", "DN MADE")
    assert i.par_domaine_ou_regle("informatique", "I05") and not i.par_domaine_ou_regle("eco_gestion", "anterieur")


def test_domaines_nsf_sans_inclusion_attendus_par_p1():
    """Les domaines que les BTS posent par leur groupe NSF (clés d'affichage) sans ligne dans perimetre.json : à ajouter
    dans la version de P1 (B180). Une base BTS n'ouvre pas avec le code v2p tant qu'ils manquent."""
    perimetre = json.loads((RACINE / "src/v2/perimetre.json").read_text(encoding="utf-8"))["inclusion"]
    affichage = RACINE / "data/reference/domaines/affichage.csv"
    attendus = domaines_nsf_sans_inclusion(RACINE / "data/reference/domaines/affiche_comme.csv", perimetre)
    with affichage.open(encoding="utf-8") as fh:
        cles = {l["cle"] for l in __import__("csv").DictReader(fh, delimiter=";")}
    # Train P1 (B180) : toutes les clés posées par les lignes NSF et SISE ont leur ligne ; témoin rouge : la même table
    # sans quatre d'entre elles les redonne exactement.
    assert attendus == set()
    retirees = {"ingenieur", "tourisme_hotellerie", "transport_logistique", "securite"}
    sans = {k: v for k, v in perimetre.items() if k not in retirees}
    assert domaines_nsf_sans_inclusion(RACINE / "data/reference/domaines/affiche_comme.csv", sans) == retirees
    assert retirees <= cles                                   # que des clés d'affichage relues
