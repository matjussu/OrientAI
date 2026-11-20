"""Lot ménage des outils, T1 et T2 (ordre 2026-10-09-0820, go de Matteo 11950), critères
`docs/couverture/menage/CRITERE-menage.md`.

T1 (B24) : le pré-filtre de la recherche par intitulé n'a plus de plafond. T2 (B29) : les types admis suivent la base,
l'ouverture refuse un type ni filtrable ni exclu nommément, ou filtrable sans libellé ; `lister_valeurs(type)` ne rend
que des valeurs admises. Chaque garantie a son levier (ORIENTIA_SABOTAGE_V2) et le test qui doit rougir sous lui.

Comptes relevés sur la base 943d7a1d9d2d (`docs/couverture/menage/mesures/effet_b24_1de4.json`, colonne « sans
plafond ») : CIEL en bts 458, « Services numériques aux organisations » 39, « licence professionnelle » 4, MPSI en cpge
124.
"""
from __future__ import annotations

import os
import re
import shutil
import sqlite3
from pathlib import Path
from typing import get_args

import pytest

from src.base_c import outils as bc
from src.v2 import outils as o
from src.v2.outils import termes

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
# C6 : fiches reliées à un diplôme de métier_lu qu'aucun type filtrable n'atteint, relevées le 09/10 sur 943d7a1d9d2d.
# Défaut de la donnée (type « autre » pour un BTS en apprentissage), rapporté à Jarvis, en attente de Matteo. La liste ne
# peut que se vider : une exception redevenue atteignable rougit aussi.
# B31 corrigé dans la base du lot PASS/LAS (10/10) : les 2 BTS en apprentissage typés « autre » sont typés bts, ils
# sont atteignables ; l'exception nommée devient vide, et le test rougirait si l'un redevenait inatteignable.
EXCEPTIONS_TYPE_RELIE: set[str] = set()


def _base_cs() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM noeud WHERE noeud_id = 'dn:cs:CYBERSECURITE'").fetchone() is not None


pytestmark = pytest.mark.skipif(not _base_cs(), reason="base B16 (noeuds dn:cs:) absente (METIERS_BASE)")


@pytest.fixture(scope="module")
def v2i():
    x = o.Outils(chemin_base=BASE, conversation=True, fil=True)
    x.activer_metiers(v06=True)
    return x


@pytest.fixture(scope="module")
def v2h():
    x = o.Outils(chemin_base=BASE, conversation=True, fil=True)
    x.activer_metiers(v06=False)
    return x


@pytest.fixture(scope="module")
def base_type_neuf(tmp_path_factory):
    """Copie jetable de la base où une fiche passe à un type que le code ne connaît pas."""
    copie = tmp_path_factory.mktemp("menage") / "base.sqlite"
    shutil.copyfile(BASE, copie)
    with sqlite3.connect(copie) as con:
        con.execute("UPDATE formation SET type = 'bachelor' WHERE id = 'psup:10118'")
    return copie


@pytest.fixture
def levier(monkeypatch):
    return lambda nom: monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", nom)


def _compte(texte: str) -> int:
    return int(re.search(r"(\d+) formation\(s\) trouvée\(s\)", texte).group(1))


def chercher(x, **a):
    return x.executer("chercher_formations", a).texte


# ── C1 (T1, B24) : pré-filtre sans plafond ────────────────────────────────────────────────
# Train 1 (catalogue 2026, base ed20697b9429, mesuré le 17/11 contre la base v2t, écart nommé par session_catalogue_2026.ids.json) : CIEL 459 -> 467 (47 fiches sorties, 55 neuves) ; SNO 39 -> 37 (7 sorties, 5 neuves).
TEMOINS_T1 = [({"intitule_contient": "CIEL", "types": ["bts"]}, 467),   # 458 + psup_app:45918 (B31, lot PASS/LAS), puis train 1
              ({"intitule_contient": "Services numériques aux organisations", "limite": 50}, 37),
              # Base L3 (train P1, mesuré le 27/10) : 6, dont 2 licences de Strasbourg dont un parcours dit « Écritures
              # professionnelles » (psup:43129, psup:43168 ; règle de la recherche : chaque mot commence un mot de
              # l'intitulé) ; 4 intitulés portent l'expression entière (compté en SQL), comme sur la v2p.
              ({"intitule_contient": "licence professionnelle"}, 6),
              ({"intitule_contient": "MPSI", "types": ["cpge"], "limite": 5}, 124)]


@pytest.mark.parametrize("args,attendu", TEMOINS_T1)
def test_c1_comptes_justes(v2i, args, attendu):
    assert _compte(chercher(v2i, **args)) == attendu


@pytest.mark.parametrize("args,_", TEMOINS_T1)
def test_c1_compte_independant(v2i, args, _):
    """Toutes les fiches qui passent le filtre de types et la garde de T1, comptées sans le pré-filtre."""
    types = set(bc._deplier_types(v2i.base, args["types"])) if args.get("types") else None
    ts = termes(args["intitule_contient"])
    n = sum(1 for f in v2i.index if f["espace"] in ("psup", "psup_app") and (types is None or f["type"] in types)
            and v2i._garde_intitule(f["id"], ts))
    assert _compte(chercher(v2i, **args)) == n


def test_c1_plus_de_contradiction_zero_tronque(v2i):
    t = chercher(v2i, intitule_contient="sage-femme", limite=50)
    assert _compte(t) == 0 and "tronquée" not in t


def test_c1_la_liste_rendue_reste_limitee(v2i):
    r = v2i.executer("chercher_formations", {"intitule_contient": "CIEL", "types": ["bts"], "limite": 5})
    assert len(r.ids) == 5 and r.meta["tronque"] and r.meta["nb_resultats"] == 467   # B31 : + psup_app:45918 ; train 1 : 467 (TEMOINS_T1)


def test_c1_levier_prefiltre_plafonne(v2i, levier):
    levier("prefiltre_plafonne")
    assert _compte(chercher(v2i, intitule_contient="CIEL", types=["bts"])) == 50
    assert _compte(chercher(v2i, intitule_contient="Services numériques aux organisations", limite=50)) == 0


# ── C2 (T1) : plus de compte minimal ──────────────────────────────────────────────────────
def test_c2_plus_de_compte_minimal(v2i):
    r = v2i.executer("chercher_formations", {"intitule_contient": "informatique", "domaines": ["info"]})
    assert "(au moins)" not in r.texte and "compte_minimal" not in r.meta
    assert sum(r.meta["par_type"].values()) == r.meta["nb_resultats"]


# ── C3 (T2) : types de la couche base lus dans la base ────────────────────────────────────
def test_c3_types_lus_dans_la_base(base_type_neuf):
    b = bc.Base.ouvrir(base_type_neuf)
    try:
        assert bc.chercher_formations(b, types=["bachelor"])["nb_resultats"] == 1
    finally:
        b.fermer()
    b = bc.Base.ouvrir(BASE)
    try:
        with pytest.raises(bc.FiltreInvalide, match="bachelor"):
            bc.chercher_formations(b, types=["bachelor"])
        # dcg : type calculé du lot 1 éco-gestion ; Base P2 (7bcdbbe0b031, 29/10, B246) : + les 10 types du lot L4 (B221), lus dans TYPES_L4.
        from src.collect.base_etape_c import TYPES_L4
        assert set(bc.types_admis(b)) == {"pass", "las", "licence", "but", "bts", "cpge", "cupge", "ifsi",
                                          "diplome_sante", "ecole_ingenieur", "titre_pro", "master", "autre", "cs",
                                          "dcg", "licence_pro"} | set(TYPES_L4)   # licence_pro : train 1 (Matteo 15610)
    finally:
        b.fermer()


# ── C4 (T2) : ouverture refusée ───────────────────────────────────────────────────────────
def test_c4_type_neuf_refuse_a_l_ouverture(base_type_neuf):
    with pytest.raises(ValueError, match="bachelor"):
        o.Outils(chemin_base=base_type_neuf, conversation=True, fil=True)


def test_c4_type_filtrable_sans_libelle_refuse(monkeypatch):
    monkeypatch.setattr(o, "TYPES_PHRASE", {k: v for k, v in o.TYPES_PHRASE.items() if k != "bts"})
    with pytest.raises(ValueError, match="bts"):
        o.Outils(chemin_base=BASE, conversation=True, fil=True)


def test_c4_base_de_prod_ouvre():
    o.Outils(chemin_base=BASE, conversation=True, fil=True)


def test_c4_chaque_type_filtrable_a_son_libelle():
    assert set(get_args(o.TypeFormationCs)) <= set(o.TYPES_PHRASE)


def test_c4_levier_types_figes(base_type_neuf, monkeypatch, levier):
    levier("types_figes")
    o.Outils(chemin_base=base_type_neuf, conversation=True, fil=True)
    monkeypatch.setattr(o, "TYPES_PHRASE", {k: v for k, v in o.TYPES_PHRASE.items() if k != "bts"})
    o.Outils(chemin_base=BASE, conversation=True, fil=True)


def test_c4_catalogue_inchange():
    """L'énumération reste déclarée : le catalogue du modèle ne bouge pas (le diff à l'octet est dans mesures/)."""
    for c in (o.catalogue(fil=True, metiers=True, metiers_v06=True), o.catalogue(fil=True, metiers=True)):
        types = next(x for x in c if x["function"]["name"] == "chercher_formations")["function"]["parameters"]
        enum = types["properties"]["types"]["anyOf"][0]["items"]["enum"]
        assert "autre" not in enum and "master" not in enum


# ── C5 (T2) : lister_valeurs(type) ne rend que des valeurs admises ────────────────────────
def _valeurs_type(x) -> dict[str, int]:
    t = x.executer("lister_valeurs", {"champ": "type"}).texte
    return {m.group(1): int(m.group(2)) for m in re.finditer(r"(\w+) \((\d+)\)", t)}


def test_c5_lister_valeurs_type_v2i(v2i):
    v = _valeurs_type(v2i)
    assert set(v) == set(get_args(o.TypeFormationCs)) and v["cs"] == 1061     # M6c (Matteo 15720, 18/11, mesuré sur 0cf2d76283bc) : 619 -> 1 061, les CS entrent aussi par leur intitulé Parcoursup. Base P2 (7bcdbbe0b031, 29/10, B246) : CS du lot L4 en plus ; Train 1 (catalogue 2026, base ed20697b9429, mesuré le 17/11 contre la base v2t, écart nommé par session_catalogue_2026.ids.json) : 568 -> 619 (54 sorties, 105 neuves)


def test_c5_lister_valeurs_type_v2h(v2h):
    assert set(_valeurs_type(v2h)) == set(get_args(o.TypeFormation))


def test_c5_levier_types_figes(v2i, levier):
    levier("types_figes")
    v = _valeurs_type(v2i)
    # B31 (lot PASS/LAS) : 140 - 11 fiches retypées ; lot 1 éco-gestion (base 83e045a43393) : + 470 « autre » (écoles
    # 259, DCG 200, prépas éco 6, Dauphine 5) et + 1 236 masters comptés (1 237 en base : lister_valeurs joint `lieu`, et
    # mm:1502754D1GNV, double diplôme avec Roma III, n'a aucun lieu lisible, compte `masters_sans_lieu` = 1).
    # Base L3 (train P1, mesuré le 27/10) : 8 154 masters comptés, autant que les masters qui ont un lieu (SQL, sur 8 167).
    # Base P2 (7bcdbbe0b031, 29/10, B246) : 1 527 « autre » (types du lot L4 rendus à part sous le levier), autant qu'en SQL les « autre » qui ont un
    # lieu ; 8 154 masters, inchangés.
    # Base v2t du lot Dauphine (4be6b21b9e9d, 30/10, mesuré) : + 99 « autre » et + 31 « master » nés du site de Dauphine
    # (grade d'établissement, et masters nationaux du site), tous avec un lieu (Paris ou Tunis) ; lister_valeurs les
    # compte comme les autres fiches.
    # Train 1 (catalogue 2026, base ed20697b9429, mesuré le 17/11 contre la base v2t) : « autre » 1 626 -> 2 779 = - 275
    # fiches sorties du catalogue 2026 + 340 neuves + 1 088 licences professionnelles nées de SISE (espace univ, type
    # stocké « autre », rendues sous le type calculé licence_pro hors levier) ; masters 8 185 -> 8 366 = + 181 M2 nés de
    # SISE (espace univ, inscrits_m2, DERIVE-reference-2026-11-17.md), aucun master perdu.
    # Train V3b (base finale 6c6761484548, 19/11) : « autre » 2 779 -> 2 933 = + 154 fiches neuves d'école (univ:e…, type
    # stocké « autre ») ; masters inchangés.
    assert v["autre"] == 2933 and v["master"] == 8366


# ── C6 (T2) : chaque fiche d'un diplôme relié est atteignable par un type filtrable ───────
def _hors_filtre(calcules: dict[str, str]) -> set[str]:
    # La version recettée, v2s (types du lot L4) ; v2n jusqu'à P1. Base P2 (7bcdbbe0b031, 29/10, B246) : avec les types de la v2n, 940 fiches reliées
    # du lot L4 (EFTS 450, DN MADE 330, DEUST 100, DNA 57, DEJEPS 3) seraient hors d'atteinte ; avec ceux de la v2s, 0.
    filtrables = set(get_args(o.TypeFormationLP))     # v2w (17/11) : avec le type calculé licence_pro
    stockes = {x for t in filtrables if t not in calcules for x in bc.DEPLIAGE_TYPES.get(t, (t,))}
    conds = [f"f.type IN ({','.join('?' * len(stockes))})", "f.espace = 'mm'"] + \
        [c for t, c in calcules.items() if t in filtrables]
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return {r[0] for r in con.execute(
            "SELECT DISTINCT f.id FROM lien_lu l JOIN noeud n ON n.noeud_id = l.vers JOIN formation f ON f.id = l.de "
            "WHERE l.nature = 'releve_de' AND n.type_formation IN (SELECT DISTINCT n2.type_formation FROM metier_lu m "
            f"JOIN noeud n2 ON n2.noeud_id = m.de) AND NOT ({' OR '.join(conds)})", sorted(stockes))}


def test_c6_fiches_reliees_atteignables():
    assert _hors_filtre(bc.TYPES_CALCULES) == EXCEPTIONS_TYPE_RELIE


def test_c6_temoin_sans_type_calcule():
    # M6c (Matteo 15720, base de contrôle du 18/11) : 1 088 licences pro + 791 CS reliés (619 + 172 de M6c) + 195 DCG = 2 074.
    # Base du train 1 (17/11, feat/train-1, base refusée par le seul T-DERIVE) : 1 088 licences pro + 619 CS + 195 DCG.
    # Avant : 768 sur la base P2 (7bcdbbe0b031, 29/10, B246) : 568 CS + 200 DCG (282 sur L3 : 82 + 200).
    assert len(_hors_filtre({}) - EXCEPTIONS_TYPE_RELIE) == 2074


# ── C9 (T3) : refus générique de metiers avec les diplômes proches ────────────────────────
def _refus(x, mention: str) -> str:
    return x.executer("metiers", {"mention": mention}).texte


def _proches(t: str) -> list[str]:
    m = re.search(r"diplômes proches dans ma base : \[(.*)\]", t)
    return re.findall(r"'([^']*)'|\"([^\"]*)\"", m.group(1)) and [a or b for a, b in re.findall(
        r"'([^']*)'|\"([^\"]*)\"", m.group(1))] if m else []


def test_c9_bts_dietetique(v2i):
    assert _proches(_refus(v2i, "BTS Diététique")) == ["BTS diététique et nutrition"]


def test_c9_bts_cybersecurite(v2i):
    p = _proches(_refus(v2i, "BTS cybersécurité"))
    assert p[0].startswith("BTS cybersécurité, informatique et réseaux, électronique option A")
    # Lot prépas (B36) : le CS proposé comme proche dit ce qu'il est et son niveau de sortie.
    cs = [x for x in p if x.startswith("CS cybersécurité")]
    assert len(cs) == 1 and "années d'études après le bac : 1 an" in cs[0], p
    assert len(p) <= 5


def test_c9_bts_sno(v2i):
    premier = _proches(_refus(v2i, "BTS services numériques aux organisations"))[0]
    assert premier.startswith("CS services numériques aux organisations (certificat de spécialisation") and \
        "années d'études après le bac : 1 an" in premier, premier


def test_c9_niveau_toujours_dit(v2i):
    p = _proches(_refus(v2i, "doctorat Mathématiques"))
    assert p and all(re.match(r"(licence|master|doctorat|BTS|BUT|CS|diplôme|certificat|DTS) ", x, re.I) for x in p), p


def test_c9_rien_de_proche_dit_ce_qui_est_relie(v2i):
    # « MPSI » servait d'exemple jusqu'au lot prépas ; c'est maintenant une prépa (sa chaîne, test_prepas.py).
    # « Sociologie » a des diplômes proches depuis le lot 1 éco-gestion (doubles licences) ; mesure du 22/10.
    # Base L3 (train P1, mesuré le 27/10) : « Psychologie » a des diplômes proches (masters de psychologie du lot L2) ;
    # sans proche parmi 11 mentions essayées : Théologie, Astrophysique, Criminologie, Zoologie...
    # Train P2 (B225, texte validé en 13739) : plus de liste de ce qui est relié, le texte interne sans « relié ».
    from src.v2 import metiers as mt
    t = _refus(v2i, "Astrophysique")
    assert "diplômes proches" not in t and mt.PAS_DE_METIERS_SOURCE in t


def test_c9_levier_refus_generique(v2i, levier):
    levier("refus_generique")
    assert "diplômes proches" not in _refus(v2i, "BTS Diététique")
    assert "sont reliés" not in _refus(v2i, "Sociologie")


# ── C10 (B34) : compte « plus de / au moins / près de N » absent des sorties ──────────────
from src.v2 import verificateur as vf  # noqa: E402

PLUS_DE_50 = "Ce CS est proposé dans un grand nombre de lycées en France (j'en vois plus de 50 dans ma base)."
# Pipeline (base réelle) : la base du train porte exactement 50 CS en cybersécurité (43 sur la v2t, 2 sorties du
# catalogue 2026, 9 neuves ; mesuré le 17/11), « 50 » y est donc adossé par la sortie d'outil ; le tour du pipeline prend
# un nombre qu'aucune sortie ne porte.
PLUS_DE_70 = "Ce CS est proposé dans un grand nombre de lycées en France (j'en vois plus de 70 dans ma base)."


def test_c10_releve_le_plus_de_50():
    r = vf.comptes_non_adosses(PLUS_DE_50, ["43 formation(s) trouvée(s)"])
    assert [c["valeur"] for c in r] == [50] and r[0]["phrase"] == PLUS_DE_50


def test_c10_present_dans_une_sortie_non_releve():
    assert not vf.comptes_non_adosses(PLUS_DE_50, ["les 50 premières"])


@pytest.mark.parametrize("texte", ["Il faut avoir au moins 17 ans au 31 décembre.",
                                   "Ce master est la formation minimale pour 14 métiers.",
                                   "J'en compte 39 formations dans ma base.",
                                   "Il y a plus de 3 % d'admis."])
def test_c10_hors_regle_non_releve(texte):
    assert not vf.comptes_non_adosses(texte, [""])


def test_c10_levier(levier):
    levier("comptes_non_controles")
    assert not vf.comptes_non_adosses(PLUS_DE_50, [""])


def test_c10_temoin_d_archives():
    """Sur les réponses archivées (mesure B34), la règle relève le seul faux connu, rien d'autre."""
    import json as _json
    v = _json.loads((RACINE / "docs/couverture/menage/mesures/b34_regle_archives.json").read_text(encoding="utf-8"))
    assert [x["nombre"] for x in v["releves"]] == ["plus de 50"] and v["reponses_lues"] >= 372


# ── C11 (M3) : la ligne CS avant la consigne d'élargir, avec l'appel ─────────────────────
SNO = "Services numériques aux organisations"


def test_c11_vide_la_ligne_cs_avant_la_consigne(v2i):
    t = chercher(v2i, types=["bts"], filieres=[SNO])
    i, j = t.index("Certificats de spécialisation :"), t.index(o.PERIMETRE_VIDE)
    assert i < j and 'types: ["cs"]' in t[i:j]


def test_c11_trouver_vide(v2i):
    """0 candidat en ifsi (relevé le 09/10), et la filière SNO nommée par le texte : la ligne vient avant la consigne."""
    t = v2i.executer("trouver_formation", {"texte": "services numériques aux organisations", "types": ["ifsi"]}).texte
    assert t.startswith("aucune formation ne correspond")
    assert t.index("Certificats de spécialisation :") < t.index(o.PERIMETRE_VIDE)


def test_c11_non_vide_la_ligne_reste_en_fin(v2i):
    t = chercher(v2i, intitule_contient="cybersécurité", types=["titre_pro"], limite=50)
    assert t.rstrip().splitlines()[-1].startswith("Certificats de spécialisation :") and 'types: ["cs"]' in t


def test_c11_levier_cs_voisin_apres(v2i, levier):
    levier("cs_voisin_apres")
    t = chercher(v2i, types=["bts"], filieres=[SNO])
    assert t.index("Certificats de spécialisation :") > t.index(o.PERIMETRE_VIDE) and 'types: ["cs"]' not in t


# ── C10 dans le pipeline v2i : réécriture demandée, puis phrase retirée ──────────────────
def _msg(texte="", appels=()):
    import json as _json
    from types import SimpleNamespace
    calls = [SimpleNamespace(id=f"c{i}", function=SimpleNamespace(name=n, arguments=_json.dumps(a)))
             for i, (n, a) in enumerate(appels)]
    return SimpleNamespace(model="zai-glm-5-3", choices=[SimpleNamespace(
        message=SimpleNamespace(content=texte, tool_calls=calls or None), finish_reason="stop")])


class _Modele:
    def __init__(self, reponses):
        self.reponses, self.recus = list(reponses), []
        self.chat = self

    def complete(self, **kw):
        self.recus.append(kw)
        return self.reponses.pop(0)


class _Filtre:
    def classify(self, message, history=None):
        from types import SimpleNamespace
        return SimpleNamespace(label="in_scope", via="faux", reason="test", pre_written_response=None)


def _tour_plus_de_50(v2i):
    from src.v2.pipeline import EtatConversation, Pipeline
    texte = "Le CS cybersécurité dure un an. " + PLUS_DE_70
    modele = _Modele([_msg(appels=[("chercher_formations", {"intitule_contient": "cybersécurité", "types": ["cs"]})]),
                      _msg(texte), _msg(texte)])
    p = Pipeline(modele, outils=v2i, classifieur=_Filtre(), connaissance=True, conversation=True, fil=True,
                 metiers=True, sources_par_lien=True, echeance_s=None, prompt="v6")
    return p.repondre("Le CS cybersécurité ?", EtatConversation()), modele


def test_c10_pipeline_reecrit_puis_retire(v2i):
    r, modele = _tour_plus_de_50(v2i)
    assert "« plus de 70 dans ma base »" in modele.recus[2]["messages"][-1]["content"]
    assert "plus de 70" not in r["reponse"] and "dure un an" in r["reponse"]


def test_c10_pipeline_levier(v2i, levier):
    levier("comptes_non_controles")
    r, modele = _tour_plus_de_50(v2i)
    assert len(modele.recus) == 2 and "plus de 70" in r["reponse"]
