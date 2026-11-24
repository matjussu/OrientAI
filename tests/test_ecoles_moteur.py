"""V3b couche 1, C3 (`src/v2/ecoles.py`) : le catalogue d'outils ne change pas d'un octet (0 caractère ajouté au premier
appel, B473) ; et, sur une base de travail qui porte la couche 1 (`V3B_BASE_TRAVAIL`, chemin d'un fichier sqlite ; sauté
sans elle : aucune construction dans ces tests), les sorties d'outils passent les contrôles de `sorties_v3b.py` et
chaque levier du moteur les fait rougir."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import pytest

from src.v2.outils import catalogue

# Empreintes relevées le 18/11 AVANT C3 (tête 2e322b77), catalogue sérialisé trié : (caractères, sha256[:12]). Lot A après
# prépa (21/11) : seule la doc de `suites` et l'exemple de `concours` du schéma servi (SuitesLP) changent, mesurés sur la
# branche docs/apres-prepa-lot-a : v2w servi 18 204 -> 18 248, liste 18 793 -> 18 837 (+44 chacun) ; « base » inchangé.
AVANT_C3 = {
    "v2w_servi": ((dict(connaissance=True, conversation=True, fil=True, metiers=True, metiers_v06=True, lot_v2=True,
                        eco=True, compact=True, l4=True, memoire=True, licence_pro=True)), 18248, "9bdd97851e63"),
    "v2w_liste": ((dict(connaissance=True, conversation=True, fil=True, metiers=True, metiers_v06=True, lot_v2=True,
                        eco=True, compact=True, l4=True, memoire=True, ma_liste=True, licence_pro=True)), 18837,
                  "69befe5fb7c8"),
    "base": ({}, 14164, "b7e027a39069"),
}


@pytest.mark.parametrize("nom", sorted(AVANT_C3))
def test_catalogue_inchange_a_l_octet(nom):
    kw, n, sha = AVANT_C3[nom]
    s = json.dumps(catalogue(**kw), ensure_ascii=False, sort_keys=True)
    assert (len(s), hashlib.sha256(s.encode()).hexdigest()[:12]) == (n, sha)


BASE = os.environ.get("V3B_BASE_TRAVAIL")
avec_base = pytest.mark.skipif(not BASE or not Path(BASE).is_file(), reason="V3B_BASE_TRAVAIL absente (aucune construction)")


@pytest.fixture(scope="module")
def outils():
    from src.eval.couverture.acces import outils_servis
    return outils_servis(BASE)


def jouer(o, nom, args):
    from src.v2.pipeline import EtatConversation
    return o.executer(nom, json.dumps(args, ensure_ascii=False), EtatConversation())


@avec_base
def test_fiche_d_ecole_suit_la_fiche_type(outils, monkeypatch):
    from src.v2 import sorties_v3b as S
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = jouer(outils, "lire_fiche", {"id": "psup:26156"}).texte
    assert "On y entre après le bac, pour 4 ans" in t and "même valeur qu'une licence" in t
    assert S.mots(t) == [] and S.entree(t.replace("- ", "")) == [] and S.epreuves(t.replace("- ", "")) == []


@avec_base
def test_bloc_licence_a_part_et_liste_intacte(outils, monkeypatch):
    from src.v2 import sorties_v3b as S
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    args = {"types": ["licence"], "communes": ["Cergy"], "intitule_contient": "économie gestion"}
    apres = jouer(outils, "chercher_formations", args).texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "jointure_ecole_eteinte")
    avant = jouer(outils, "chercher_formations", args).texte
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2")
    types = {i: (v.get("ecole_rncp_type") or (None, None))[1] for i, v in outils.ecole_val.items()}
    portes = {i: x["porte"] for i, x in outils.ecoles.items()}
    assert S.bloc(avant, apres, types, portes) == []
    assert "psup:26156" in apres.split(S.TETE_BLOC_LICENCE)[1]        # le bachelor de l'ESSEC, dans le bloc (cas D4)
    # Témoin d'absence de la conception : une licence de maths à Clermont-Ferrand n'appelle aucun bloc.
    maths = jouer(outils, "chercher_formations", {"types": ["licence"], "communes": ["Clermont-Ferrand"],
                                                  "intitule_contient": "mathématiques"}).texte
    assert S.TETE_BLOC_LICENCE not in maths


@avec_base
def test_concours_trouvable(outils, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    assert "concours:sesame" in jouer(outils, "trouver_formation", {"texte": "concours Sésame"}).texte
    assert "concours:bce" in jouer(outils, "chercher_connaissance", {"question": "c'est quoi la BCE"}).texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "concours_ignores")
    assert "concours:sesame" not in jouer(outils, "trouver_formation", {"texte": "concours Sésame"}).texte


@avec_base
@pytest.mark.parametrize("levier,controle", [("mot_reconnue", "mots"), ("bloc_melange", "bloc")])
def test_leviers_du_moteur(outils, monkeypatch, levier, controle):
    from src.v2 import sorties_v3b as S
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", levier)
    if controle == "mots":
        assert S.mots(jouer(outils, "lire_fiche", {"id": "psup:26156"}).texte)
    else:
        args = {"types": ["licence"], "communes": ["Cergy"], "intitule_contient": "économie gestion"}
        apres = jouer(outils, "chercher_formations", args).texte
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "jointure_ecole_eteinte")
        avant = jouer(outils, "chercher_formations", args).texte
        types = {i: (v.get("ecole_rncp_type") or (None, None))[1] for i, v in outils.ecole_val.items()}
        assert S.bloc(avant, apres, types, {})


def _fiches_deux_prix(o) -> dict[str, tuple[str, bool]]:
    """Fiches d'école qui portent aussi un coût de la base (`cout.*`) : {id: (espace, gratuit pour l'apprenti)}."""
    r = {}
    for i, ch, v in o.base.con.execute("SELECT id, champ, valeur_num FROM valeur WHERE champ LIKE 'cout%' AND statut = "
                                       "'disponible'"):
        if i in o.ecole_val:
            esp, g = r.get(i, (i.split(":")[0], False))
            r[i] = (esp, g or (ch in ("cout.gratuit_pour_l_apprenti", "cout.gratuit_en_apprentissage") and v == 1))
    return r


@avec_base
@pytest.mark.parametrize("detail", [False, True])
def test_un_seul_prix_par_fiche_d_ecole(outils, monkeypatch, detail):
    """R1 et R2 (Jarvis, 18/11) sur toutes les fiches concernées de la base (52 le 18/11, dont 6 d'apprentissage)."""
    from src.v2 import sorties_v3b as S
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    fiches = _fiches_deux_prix(outils)
    assert len(fiches) == 52 and sum(1 for e, g in fiches.values() if e == "psup_app" and g) == 6
    fautes = {i: S.prix(jouer(outils, "lire_fiche", {"ids": [i], "detail": detail}).texte, e, g)
              for i, (e, g) in fiches.items()}
    assert {i: f for i, f in fautes.items() if f} == {}


@avec_base
def test_levier_prix_double_fait_rougir(outils, monkeypatch):
    from src.v2 import sorties_v3b as S
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "prix_double")
    fiches = _fiches_deux_prix(outils)
    # B699 (ordre 2026-11-24-0720) : un coût de base porté par une ligne Onisep partagée entre fiches indiscernables n'est
    # jamais rendu, levier ou pas ; mesure du 24/11 : 5 fiches d'école sur 52 (psup:39636, 39646, 47377 à 47379).
    partages = {i for i in fiches if i in outils._indiscernables()}
    assert len(partages) == 5
    rouges = [i for i, (e, g) in fiches.items() if i not in partages
              and S.prix(jouer(outils, "lire_fiche", {"ids": [i], "detail": True}).texte, e, g)]
    assert len(rouges) == len(fiches) - len(partages)
    assert not any(S.prix(jouer(outils, "lire_fiche", {"ids": [i], "detail": True}).texte, *fiches[i]) for i in partages)
    app = [i for i, (e, g) in fiches.items() if e == "psup_app" and g]
    assert all("gratuit pour l'apprenti" not in jouer(outils, "lire_fiche", {"ids": [i]}).texte for i in app)


@avec_base
def test_comparer_un_seul_prix(outils, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = jouer(outils, "comparer", {"ids": ["psup:23905", "psup:26156"]}).texte
    assert "8950" not in t.replace(" ", "") and "voir le prix de l'école ci-dessous" in t
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "prix_double")       # levier : le coût de la base revient
    assert "8950" in jouer(outils, "comparer", {"ids": ["psup:23905", "psup:26156"]}).texte.replace(" ", "")


@avec_base
def test_borne_de_cout_lit_le_prix_de_l_ecole(outils, monkeypatch):
    """C1 (relecture d'affichage du 18/11, E-02) : dans la borne de coût d'une recherche, une fiche d'école compte par son
    prix annuel d'école, jamais par le coût de la base ; une école sans prix annuel est dite hors du compte."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    r = outils.executer("chercher_formations", json.dumps({"communes": ["Paris"]}), __import__(
        "src.v2.pipeline", fromlist=["EtatConversation"]).EtatConversation())
    fiches_ecole = [v for v in r.valeurs if v["id"] in outils.ecole_val and v["cle"].startswith("cout.")]
    assert fiches_ecole == [] and "pour une école, son prix moyen par an" in r.texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "borne_cout_base")
    r = jouer(outils, "chercher_formations", {"communes": ["Paris"]})
    assert "pour une école, son prix moyen par an" not in r.texte


@avec_base
def test_prix_des_listes_dit_son_unite(outils, monkeypatch):
    from src.v2 import sorties_v3b as S
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = jouer(outils, "chercher_formations", {"communes": ["Lyon"]}).texte
    assert "prix par an : " in t and S.prix_unite(t) == []
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "prix_unite_apres")
    assert S.prix_unite(jouer(outils, "chercher_formations", {"communes": ["Lyon"]}).texte)


@avec_base
def test_insertion_generique_absente_a_cote_du_devenir(outils, monkeypatch):
    """S-12 : psup:47629 (EGC Guadeloupe) porte le devenir InserSup de l'école ; pas de « non disponible » à côté."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = jouer(outils, "lire_fiche", {"id": "psup:47629"}).texte
    assert "Que deviennent les " in t and "diplômés suivis (InserSup" in t and "Insertion professionnelle : non disponible" not in t
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "insertion_double")
    assert "Insertion professionnelle : non disponible" in jouer(outils, "lire_fiche", {"id": "psup:47629"}).texte


@avec_base
def test_ecoles_neuves_sous_leur_domaine(outils, monkeypatch):
    """Les 6 règles V3B-NSF validées par Matteo (15782, 18/11) : les 144 écoles neuves rangées sont dans la vue
    rangement_lu (elle ne lit que exact_code et valide), et une recherche filtrée par leur domaine les rend."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    con = outils.base.con
    rangees = dict(con.execute("SELECT id, cle FROM rangement_lu WHERE role = 'principal' AND id LIKE 'univ:e%'"))
    assert len(rangees) == 144
    fid, cle = sorted(rangees.items())[0]
    commune = con.execute("SELECT commune FROM lieu WHERE id = ? AND rang = 1", (fid,)).fetchone()[0]
    t = jouer(outils, "chercher_formations", {"domaines": [cle], "communes": [commune]}).texte
    assert fid in t, (fid, cle, commune)


@avec_base
def test_nom_complet_d_une_ecole_en_tete(outils, monkeypatch):
    """S-37 de la relecture d'affichage du 18/11 : « Institut Supérieur de Gestion » rend une fiche de l'ISG en tête
    (expression entière dans le nom de l'établissement, départage des égalités) ; levier egalite_phrase_ignoree."""
    import re as _re
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    tete = lambda: _re.search(r"^- \[([^\]]+)\]", jouer(outils, "trouver_formation",  # noqa: E731
                                                       {"texte": "Institut Supérieur de Gestion"}).texte, _re.M).group(1)
    nom = outils.base.con.execute("SELECT etablissement FROM formation WHERE id = ?", (tete(),)).fetchone()[0]
    alias = [v for (v,) in outils.base.con.execute(
        "SELECT valeur FROM identifiant WHERE noeud_id = ? AND systeme = 'alias_nom_ecole'", (tete(),))]
    assert "Institut Supérieur de Gestion" in [nom, *alias]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "egalite_phrase_ignoree")
    assert tete() not in [i for (i,) in outils.base.con.execute(
        "SELECT noeud_id FROM identifiant WHERE systeme = 'alias_nom_ecole' AND valeur = 'Institut Supérieur de Gestion'")]


@avec_base
def test_comparer_r2_gratuit_dans_le_bloc_des_ecoles(outils, monkeypatch):
    """F-13 du dossier de contre-relecture 2 (19/11) : chaque fiche R2 de la comparaison dit « gratuit pour l'apprenti »
    dans le bloc des écoles ; sous prix_double, le prix seul revient."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    ids = sorted(outils.ecole_gratuit)[:3]
    assert len(ids) == 3
    t = jouer(outils, "comparer", {"ids": ids}).texte
    bloc = t[t.index("Écoles : prix et places"):].splitlines()
    assert all(any(l.startswith(f"- [{i}] prix : gratuit pour l'apprenti") for l in bloc) for i in ids)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "prix_double")
    t = jouer(outils, "comparer", {"ids": ids}).texte
    assert not any("gratuit pour l'apprenti" in l for l in t[t.index("Écoles : prix et places"):].splitlines())


def _fiches_porte_decalee(con) -> dict:
    import json as _json
    from src.v2 import rendu_v3b as R
    pl = {i: _json.loads(t) for i, t in con.execute("SELECT id, valeur_texte FROM valeur WHERE champ = 'ecole_places_2026' "
                                                    "AND valeur_texte IS NOT NULL")}
    po = dict(con.execute("SELECT id, valeur_texte FROM valeur WHERE champ = 'ecole_porte'"))
    en = dict(con.execute("SELECT id, valeur_texte FROM valeur WHERE champ = 'ecole_entree'"))
    out = {i: R.porte_de_la_fiche(po.get(i), en.get(i)) for i in pl}
    return {i: p for i, p in out.items() if p and pl[i][0].get("debut_programme") not in (None, R.PORTE_BAC[p])}


@avec_base
def test_places_de_la_porte_sur_les_fiches_decalees(outils, monkeypatch):
    """Contre-relecture du 19/11 (N-07, N-08) : sur les fiches dont la porte n'est pas le début du programme (21 sur 346
    le 19/11), aucun niveau d'entrée affiché sous la porte ; sous places_toutes_portes, le contrôle rougit (15 sur le
    code de 7bddff24, mesuré hors arbre)."""
    from src.v2 import sorties_v3b as S
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    fiches = _fiches_porte_decalee(outils.base.con)
    assert len(fiches) >= 15
    assert not [i for i, p in fiches.items() if S.niveaux_sous_porte(jouer(outils, "lire_fiche", {"id": i}).texte, p)]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "places_toutes_portes")
    assert [i for i, p in fiches.items() if S.niveaux_sous_porte(jouer(outils, "lire_fiche", {"id": i}).texte, p)]


@avec_base
def test_comparer_ligne_cout_renvoie_au_prix_de_l_ecole(outils, monkeypatch):
    """F-13, F-14 : la ligne « - Coût » générique renvoyait au texte de la fiche, sans renvoi au prix de l'école (R1)."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    ids = sorted(outils.ecole_gratuit)[:2]
    t = jouer(outils, "comparer", {"ids": ids}).texte
    cout = [l for l in t.splitlines() if l.startswith("- Coût")]
    assert cout and all(f"[{i}] voir le prix de l'école ci-dessous" in cout[0] for i in ids)


@avec_base
def test_borne_de_cout_dit_les_privees_hors_compte(outils, monkeypatch):
    """F-25 : licences de Lyon, « de 178 € à 178 € » se lisait comme le coût de toute licence, privées comprises."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = jouer(outils, "chercher_formations", {"types": ["licence"], "communes": ["Lyon"]}).texte
    assert "privées sans coût publié, hors du compte" in t
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "borne_privees_muettes")
    assert "privées sans coût publié" not in jouer(outils, "chercher_formations", {"types": ["licence"], "communes": ["Lyon"]}).texte


@avec_base
def test_places_parcoursup_distinctes_seulement_si_chiffrees(outils, monkeypatch):
    """Point 3 du 19/11 : la phrase « Ce ne sont pas les places Parcoursup » ne sort pas quand la fiche n'a pas de
    places Parcoursup chiffrées (6 sorties sur 26)."""
    from src.v2.rendu_v3b import PAS_PARCOURSUP
    from src.v2.ecoles import PLACES_PARCOURSUP
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    con = outils.base.con
    places = {r[0] for r in con.execute("SELECT id FROM valeur WHERE champ = 'ecole_places_2026' AND id LIKE 'psup%'")}
    chiffre = {r[0] for r in con.execute(f"SELECT DISTINCT id FROM valeur WHERE statut = 'disponible' AND champ IN "
                                         f"({','.join('?' * len(PLACES_PARCOURSUP))})", PLACES_PARCOURSUP)}
    sans, avec = sorted(places - chiffre)[:3], sorted(places & chiffre)[:3]
    assert sans and avec
    assert all(PAS_PARCOURSUP not in jouer(outils, "lire_fiche", {"id": i}).texte for i in sans)
    assert all(PAS_PARCOURSUP in jouer(outils, "lire_fiche", {"id": i}).texte for i in avec)
