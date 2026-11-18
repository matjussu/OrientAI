"""V3b couche 1 : les contrôles T-V3B (`src/collect/controles_v3b.py`, `src/eval/couverture/sorties_v3b.py`), écrits
avant la construction (arbitrage de Jarvis du 18/11).

Méthode (règle 9) : une base TÉMOIN juste, bâtie sur de vraies lignes gelées (`data/reference/v3b_*`), est verte ;
chaque levier de `LEVIERS` a sa base témoin FAUTIVE, et son contrôle doit rougir. Une base sans aucune fiche de la
couche 1 rougit (preuve sur zéro élément). Sur la base servie, les contrôles de présence sont rouges tant que la donnée
n'est pas là. Quand C2 construira la base, ses leviers `ORIENTIA_SABOTAGE_C` casseront la construction elle-même ;
d'ici là, les témoins fautifs sont faits ici, à la main, et le disent.
"""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

import pytest

from src.collect import controles_v3b as C
from src.eval.couverture import sorties_v3b as S

T = C.tables()
ESSEC, EST, PGE, SMS = "AF.75626|0951266K", "AF.56649|0101117K", "AF.29836|0951266K", "AF.57525|0756500H"
KED = "AF.58311|0333326L"       # Kedge, programme grande école (ligne 21 : « Ecricome Tremplin Bac+2 » en 1re année)
CLES = {ESSEC, EST, PGE, SMS, KED}
BASE_SERVIE = Path.home() / "projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.sqlite"
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
        "décembre"]


def _long(fin: str) -> str:
    j, m, a = fin.split("/")
    return f"{int(j)} {MOIS[int(m) - 1]} {a}"


def _valeurs(fid: str, cle: str, neuve: bool = False) -> list[tuple]:
    a = T["actions"][cle]
    v = [("ecole_cle", None, cle), ("ecole_rncp", None, a["rncp"]), ("ecole_rncp_type", None, a["rncp_type"]),
         ("ecole_rncp_fin", None, a["rncp_fin"]),
         ("ecole_valeur_diplome", None, "Il est contrôlé par l'État. Mot officiel et date, " + C.MARQUE_DEMANDE
          + f" : {a['rncp_type'].lower()}, jusqu'au {_long(a['rncp_fin'])}.")]
    if neuve:
        v.append(("ecole_porte", None, a["porte"]))
    v.append(("ecole_entree", None, f"On y entre, pour {a['duree_ans']} ans ; on en sort à bac+{a['sortie_bac_plus']}."))
    p = a["prix"]
    if p["statut"] == "total":
        v += [("ecole_prix_total", p["total"], None), ("ecole_prix", p["moyen_an"], f"environ {p['moyen_an']} euros")]
    tiers = T["tiers"].get(cle)
    if tiers and tiers["verdict"] == "autre_ecole":
        v.append(("ecole_delivre_par", None, f"Le diplôme est délivré par {tiers['delivre_par']}."))
    r = T["rattachements"].get(cle)
    if r and r["insersup_uai"] and not (tiers and tiers["verdict"] == "autre_ecole"):
        e = T["insersup"][f"{r['insersup_uai']}|{r['insersup_diplome']}"]
        if e["statut"] == "publie":
            d = {k: e[k] for k in ("part_emploi_sal_fr", "part_poursuite", "part_autre", "diplomes", "promo")}
            d.update({"uai": e["uai"], "diplome": e["diplome"]})
            if e["uai"] != a["uai"]:
                d["mention"] = C.MENTION_TOUS_CAMPUS
            v.append(("ecole_devenir_12m", None, json.dumps(d, ensure_ascii=False)))
    return [(fid, c, n, t) for c, n, t in v]


def _places(n: int, rncp_attendu: str) -> list[dict]:
    from src.collect.ecoles_v3b import EcolesV3b
    lignes = T["places"][n]
    assert lignes[0]["rncp"] == rncp_attendu
    e = EcolesV3b([], [], [], T)
    debut, sortie = e.programme(n, T["places_ecoles"][n])
    toute = len(e.communes_de_ligne(n, T["places_ecoles"][n])) > 1      # comme la construction (ligne sans campus)
    return [{"n": n, "page": int(x["page"]), "colonne": x["porte_colonne"], "libelle": x["porte_libelle"],
             "nombre": int(x["nombre"]), "debut_programme": debut, "sortie_programme": sortie,
             **({"toute_ecole": True} if toute and not x.get("campus") else {}),
             **({"role": x["role"]} if x.get("role") else {})}
            for x in lignes if x["nombre"]]


def base(tmp_path: Path, nom: str = "juste", modifier=None) -> sqlite3.Connection:
    con = sqlite3.connect(tmp_path / f"{nom}.sqlite")
    con.execute("CREATE TABLE formation (id TEXT PRIMARY KEY, espace TEXT, uai TEXT)")
    con.execute("CREATE TABLE valeur (id TEXT, champ TEXT, session TEXT, valeur_num NUMERIC, valeur_texte TEXT, "
                "statut TEXT)")
    lignes = []
    lignes += _valeurs("psup:26156", ESSEC) + _valeurs("psup:26157", ESSEC) + _valeurs("psup:29429", EST)
    lignes += _valeurs("univ:ePGE000001", PGE, neuve=True) + _valeurs("univ:eSMS000001", SMS, neuve=True)
    lignes += _valeurs("univ:eKED000001", KED, neuve=True)
    lignes.append(("univ:eKED000001", "ecole_places_2026", None, json.dumps(_places(21, "RNCP36419"))))
    lignes.append(("psup:26156", "ecole_places_2026", None, json.dumps(_places(36, "RNCP40810"))))
    lignes.append(("univ:ePGE000001", "ecole_places_2026", None, json.dumps(_places(9, "RNCP41200"))))
    if modifier:
        lignes = modifier(lignes)
    con.executemany("INSERT INTO valeur VALUES (?, ?, '-', ?, ?, 'disponible')", lignes)
    con.executemany("INSERT INTO formation VALUES (?, ?, ?)",
                    [(i, i.split(":")[0], "") for i in sorted({x[0] for x in lignes})])
    # Noms de recherche (T-V3B-ALIAS) : le nom du lieu de chaque fiche, comme la construction.
    con.execute("CREATE TABLE identifiant (noeud_id TEXT, systeme TEXT, valeur TEXT, source_id TEXT)")
    con.executemany("INSERT INTO identifiant VALUES (?, 'alias_recherche_ecole', ?, 'onisep')",
                    [(i, T["actions"][t]["lieu"]) for i, c, n, t in lignes if c == "ecole_cle"
                     and not (modifier is TEMOINS_ALIAS and i == "psup:26156")])
    con.commit()
    return con


def TEMOINS_ALIAS(lignes):           # noqa: N802 - repère du témoin : base() retire le nom du lieu de psup:26156
    return lignes


def remplacer(fid: str, champ: str, num=None, texte=None):
    def f(lignes):
        return [(i, c, num, texte) if (i, c) == (fid, champ) else (i, c, n, t) for i, c, n, t in lignes]
    return f


def ajouter(*nouvelles):
    return lambda lignes: lignes + list(nouvelles)


def test_base_temoin_juste_est_verte(tmp_path):
    assert C.controler(base(tmp_path), T, cles=CLES) == {}


def test_zero_fiche_rougit(tmp_path):
    con = sqlite3.connect(tmp_path / "vide.sqlite")
    con.execute("CREATE TABLE valeur (id TEXT, champ TEXT, session TEXT, valeur_num NUMERIC, valeur_texte TEXT, "
                "statut TEXT)")
    assert "T-V3B-PRESENCE" in C.controler(con, T, cles=CLES)


def test_presence_rougit_quand_une_fiche_attendue_manque(tmp_path):
    con = base(tmp_path, modifier=lambda l: [x for x in l if x[0] != "psup:26157"])
    assert any("psup:26157" in f for f in C.controler(con, T, cles=CLES)["T-V3B-RECO"])


@pytest.mark.skipif(not BASE_SERVIE.exists(), reason="base servie du train 1 absente (hors dépôt)")
def test_base_servie_rougit_tant_que_la_donnee_manque():
    con = sqlite3.connect(f"file:{BASE_SERVIE}?immutable=1", uri=True)
    out = C.controler(con, T)
    assert "T-V3B-PRESENCE" in out
    attendu = (sum(len(r["fiches"].split()) for r in T["rattachements"].values() if r["statut"] in C.RATTACHE)
               + sum(1 for a in T["actions"].values() if a["rattachement"] in C.NEUVE_PERMISE))
    assert attendu == 225 + 154               # tables arrêtées du 18/11 : 225 fiches rattachées (7 hors lieu, R-30), 154 fiches neuves
    assert len(out["T-V3B-RECO"]) == attendu  # chacune manque, une faute chacune


# ── Un témoin fautif par levier : le contrôle nommé doit rougir ──
TEMOINS = {
    "reco_sans_rncp": ("T-V3B-RECO", remplacer("psup:26156", "ecole_rncp", texte="RNCP99999")),
    "echeance_affichee": ("T-V3B-ECHEANCE", remplacer(
        "psup:29429", "ecole_valeur_diplome",
        texte="Il est contrôlé par l'État jusqu'au 31 août 2030. Mot officiel et date, " + C.MARQUE_DEMANDE + " : ...")),
    "rattache_par_lieu": ("T-V3B-RATTACHE", ajouter(
        ("psup:32466", "ecole_cle", None, "AF.142613|0451493D"), ("psup:32466", "ecole_rncp", None, "RNCP39676"))),
    "doublon_neuve": ("T-V3B-DOUBLON", ajouter(
        ("univ:eFERRANDI01", "ecole_cle", None, "AF.44589|0753184D"))),
    "mot_reconnue": ("T-V3B-MOTS", remplacer(
        "psup:26156", "ecole_valeur_diplome",
        texte="École reconnue par l'État. Mot officiel et date, " + C.MARQUE_DEMANDE + " : 31 août 2030.")),
    "prix_incoherent_garde": ("T-V3B-PRIX", remplacer("psup:29429", "ecole_prix", num=8000,
                                                      texte="8000 euros par an")),
    "places_autre_ecole": ("T-V3B-PLACES", ajouter(
        ("univ:eSMS000001", "ecole_places_2026", None, json.dumps(_places(77, "RNCP39442"))))),
    # B528 : les places du campus de Sèvres (Strate, ligne 240) sur une fiche de Cergy.
    "places_autre_campus": ("T-V3B-CAMPUS", ajouter(
        ("psup:26156", "ecole_places_2026", None, json.dumps(
            [{"n": 240, "page": 49, "colonne": "ast_2e_annee", "libelle": "Sèvres", "nombre": 30}])))),
    # Le total « 1072, toutes voies confondues » d'emlyon (ligne 31) et ses parties, sans rôle : portes distinctes.
    "total_et_parties": ("T-V3B-TOTAL", ajouter(
        ("psup:26157", "ecole_places_2026", None, json.dumps(
            [{k: v for k, v in e.items() if k != "role"} for e in _places(31, T["places"][31][0]["rncp"])])))),
    # Témoin synthétique (aucun cas réel depuis le 18/11) : la ligne 237 marquée incohérente, ses nombres affichés.
    "incoherent_affiche": ("T-V3B-INCOHERENT", ajouter(
        ("psup:26157", "ecole_places_2026", None, json.dumps(
            [{"n": 237, "page": 48, "colonne": "principale", "libelle": "Concours propre", "nombre": 40}])))),
    # INSEEC Grande École (ligne 14, lieux à Bordeaux, Lyon et Paris) sans « pour toute l'école ».
    "places_portee_tue": ("T-V3B-PORTEE", ajouter(
        ("psup:26157", "ecole_places_2026", None, json.dumps([{k: v for k, v in x.items() if k != "toute_ecole"}
                                                             for x in _places(14, T["places"][14][0]["rncp"])])))),
    "entree_absente": ("T-V3B-ENTREE", lambda lignes: [x for x in lignes if not (x[0] == "psup:26156"
                                                                                   and x[1] == "ecole_entree")]),
    # Fiches de concours : toute porte qui nomme la banque compte (Passerelle Bachelor, le total écrit d'emlyon).
    "concours_compte_large": ("T-V3B-CONCOURS", lambda lignes: lignes),
    "tiers_par_siren": ("T-V3B-TIERS", ajouter(
        ("psup:26156", "ecole_delivre_par", None, "Le diplôme est délivré par CentraleSupélec."))),
    # Relecture d'affichage du 18/11 (E-03) : le début du programme pris à l'entrée de la fiche (Kedge, L3 : bac+2
    # pour la 1re année, juste par hasard ; la 2e année « Tremplin Bac+3 » donne alors bac+3, juste aussi) : on le
    # prend à 0, comme la plus petite entrée d'une ligne de l'annexe 2 qui a aussi une entrée après le bac (lignes 5, 20).
    "programme_debut_porte": ("T-V3B-ANNEE", lambda lignes: [
        (i, c, n, json.dumps([{**x, "debut_programme": 0} for x in json.loads(t)]) if c == "ecole_places_2026"
         and i == "univ:eKED000001" else t) for i, c, n, t in lignes]),
    "alias_sans_lieu": ("T-V3B-ALIAS", TEMOINS_ALIAS),
    "taux_brut_seul": ("T-V3B-EMPLOI", remplacer(
        "psup:26156", "ecole_devenir_12m",
        texte=json.dumps({"taux_brut_sortants": 23.36, "uai": "0951214D", "diplome": "M000231"}))),
}


@pytest.mark.parametrize("levier", sorted(TEMOINS))
def test_chaque_levier_rougit_son_controle(tmp_path, levier):
    controle, modifier = TEMOINS[levier]
    assert C.LEVIERS[controle] == levier
    from tests.test_ecoles_v3b import avec_incoherent
    t = avec_incoherent(T) if levier == "incoherent_affiche" else T
    con = base(tmp_path, levier, modifier)
    if levier == "concours_compte_large":
        from src.collect import concours_v3b as K
        table = [x for lignes in T["places"].values() for x in lignes]
        noeuds, _ = K.lignes_sqlite(K.construire(table, sabotage=levier))
        con.execute("CREATE TABLE noeud (noeud_id TEXT, type_noeud TEXT, libelle TEXT, type_formation TEXT, "
                    "formation_id TEXT, cree_par_regle TEXT, attributs_json TEXT)")
        con.executemany("INSERT INTO noeud VALUES (?, ?, ?, ?, ?, ?, ?)", [tuple(n.values()) for n in noeuds])
    out = C.controler(con, t, cles=CLES)
    assert controle in out, out


def test_emploi_sans_mention_tous_campus_rougit(tmp_path):
    """B523 (Matteo 15724, option A) : chiffres à l'UAI de l'école certificatrice, mention obligatoire."""
    def sans_mention(lignes):
        out = []
        for i, c, n, t in lignes:
            if c == "ecole_devenir_12m":
                d = json.loads(t)
                d.pop("mention", None)
                t = json.dumps(d)
            out.append((i, c, n, t))
        return out
    out = C.controler(base(tmp_path, "sans_mention", sans_mention), T, cles=CLES)
    assert any("tous campus" in f for f in out["T-V3B-EMPLOI"])


def test_emploi_d_une_autre_ecole_rougit(tmp_path):
    """D6 : le diplôme délivré par l'EDC à Sports Management School n'affiche pas l'emploi de l'EDC."""
    d = {"part_emploi_sal_fr": 50, "part_poursuite": 30, "part_autre": 20, "diplomes": 100, "promo": ["2024"],
         "uai": "0922007G", "diplome": "M000209", "mention": C.MENTION_TOUS_CAMPUS}
    out = C.controler(base(tmp_path, "d6", ajouter(("univ:eSMS000001", "ecole_devenir_12m", None, json.dumps(d)))),
                      T, cles=CLES)
    assert any("D6" in f for f in out["T-V3B-EMPLOI"])


def test_tiers_sans_phrase_rougit(tmp_path):
    out = C.controler(base(tmp_path, "sans_tiers", lambda l: [x for x in l if x[1] != "ecole_delivre_par"]),
                      T, cles=CLES)
    assert "T-V3B-TIERS" in out


# Valeurs nationales des fiches (elles existent avant comme après la couche 1 ; chiffres de la base servie).
NATIONAL = [("psup:1", "places", 30, None), ("psup:26156", "places", 290, None), ("psup:26157", "places", 180, None),
            ("psup:29429", "places", 35, None)]


def test_canonique(tmp_path):
    avant = base(tmp_path, "avant", lambda l: [x for x in l if not x[1].startswith("ecole_")] + NATIONAL)
    apres_juste = base(tmp_path, "apres", lambda l: l + NATIONAL)
    assert C.canonique(avant, apres_juste) == []
    apres_faux = base(tmp_path, "apres_faux", lambda l: l + NATIONAL[:-1] + [("psup:29429", "places", 36, None)])
    assert C.canonique(avant, apres_faux), "un chiffre national changé doit rougir"


# ── Sorties d'outils ──
FIN = "31/08/2030"
LICENCES = "Licences : 2\n- [psup:1] Licence Économie-gestion | CY Cergy\n- [psup:2] Licence Gestion | CY Cergy\n"
BLOC_JUSTE = (LICENCES + S.TETE_BLOC_LICENCE + " qui passent les mêmes filtres : 1 (ce ne sont pas des licences)\n"
              "- [psup:26156] Bachelor de l'ESSEC | Cergy | prix : environ 18 000 euros par an en moyenne\n")
TYPES = {"psup:26156": "Diplôme visé grade de licence", "psup:29429": "Diplôme visé"}


def test_sorties_justes_sont_vertes():
    assert S.mots(BLOC_JUSTE) == []
    assert S.echeance("- Ce que vaut le diplôme : même valeur qu'une licence. Mot officiel et date, "
                      + C.MARQUE_DEMANDE + " : visa jusqu'au 31 août 2030.", [FIN]) == []
    assert S.emploi("- Que deviennent les diplômés (" + C.MENTION_TOUS_CAMPUS + ") : 8 % ont un emploi salarié en "
                    "France ; 64 % continuent leurs études en France ; 28 % sont dans une autre situation.",
                    mention_attendue=True) == []
    assert S.bloc(LICENCES, BLOC_JUSTE, TYPES, {"psup:26156": "L1"}) == []


def test_sorties_fautives_rougissent():
    assert S.mots("une école reconnue par l'État")
    assert S.echeance("- Ce que vaut le diplôme : attention, visa jusqu'au 31 août 2030.", [FIN])
    assert S.emploi("- Que deviennent les diplômés : 23 % trouvent un emploi.")
    assert S.emploi("- Que deviennent les diplômés : 8 % ont un emploi salarié en France ; 64 % continuent leurs "
                    "études en France ; 28 % sont dans une autre situation.", mention_attendue=True)
    # bloc_melange : un bachelor dans la liste des licences
    melange = LICENCES + "- [psup:26156] Bachelor de l'ESSEC | Cergy\n"
    assert S.bloc(LICENCES, melange, TYPES, {})
    # bloc_sans_grade : un visé sans grade dans le bloc
    sans_grade = BLOC_JUSTE.replace("[psup:26156] Bachelor de l'ESSEC", "[psup:29429] Bachelor EST")
    assert S.bloc(LICENCES, sans_grade, TYPES, {})
    # bloc_master_porte : une porte post-bac dans le bloc master
    master = ("Masters : 0\n" + S.TETE_BLOC_MASTER + " accessibles après un bac+3 : 1\n"
              "- [univ:eX] Programme grande école | prix : à lire sur la fiche\n")
    assert S.bloc("Masters : 0\n", master, {"univ:eX": "Diplôme visé grade de master"}, {"univ:eX": "L3"},
                  niveau="master")


def test_leviers_tous_temoins():
    """Chaque contrôle nommé a son levier, et chaque levier de base a son témoin fautif ici."""
    base_ = {v for k, v in C.LEVIERS.items() if k in C.CONTROLES}
    assert base_ == set(TEMOINS), base_ ^ set(TEMOINS)
    assert len(C.LEVIERS) == 20          # 19 contrôles (dont CAMPUS, TOTAL, INCOHERENT, PORTEE, ENTREE, CONCOURS, ANNEE, ALIAS) et la licence
