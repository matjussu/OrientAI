"""Train P2, version v2s (ordre 2026-10-28-0840) : ce que la version change dans src/v2 pour servir la base L4.

Les tests de schéma et de catalogue ne lisent aucune base (joués en CI). Ceux qui lisent la base locale
(`data/processed/base_etape_c.sqlite`) sont ignorés si elle ne porte pas les types du lot L4, donc en CI comme les autres
tests de base. Hors ligne.
"""
from __future__ import annotations

import hashlib
import re
import json
import sqlite3
from pathlib import Path
from typing import get_args

import pytest

from src.collect.base_etape_c import TYPES_L4
from src.v2 import outils as o
from src.v2.pipeline import EtatConversation

RACINE = Path(__file__).resolve().parents[1]
BASE = RACINE / "data/processed/base_etape_c.sqlite"
PARAMS_V2R = dict(connaissance=True, conversation=True, fil=True, metiers=True, metiers_v06=True, lot_v2=True, eco=True,
                  compact=True)


def _sha(cat) -> str:
    return hashlib.sha256(json.dumps(cat, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def _base_l4() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT count(*) FROM formation WHERE type = 'efts'").fetchone()[0] > 0


SANS_BASE_L4 = pytest.mark.skipif(not _base_l4(), reason="base L4 (types du lot L4) absente")


# ── B221 : types du lot L4 ─────────────────────────────────────────────────────────────────────
def test_catalogue_v2r_inchange_a_l_octet():
    # Relevé le 28/10 sur `git archive` de 78426391 (fusion de main dans #297, avant tout code de P2).
    assert _sha(o.catalogue(**PARAMS_V2R)) == "e302e7365452506090ad404cf14ae7d9a26e51c6511ce98ef546f7b06d41f6c7"


def test_catalogue_v2s_change_les_outils_qui_filtrent_par_type_et_metiers():
    avant = {f["function"]["name"]: f for f in o.catalogue(**PARAMS_V2R)}
    apres = {f["function"]["name"]: f for f in o.catalogue(**PARAMS_V2R, l4=True)}
    assert list(avant) == list(apres)
    # B232 : metiers reçoit `famille` (liste complète d'une famille ROME).
    assert sorted(n for n in avant if avant[n] != apres[n]) == ["chercher_formations", "lister_valeurs", "metiers",
                                                                 "trouver_formation"]


def test_aucun_caractere_de_controle_dans_les_tables_de_reference():
    """Train P2 : le motif de T25 portait un caractère de retour arrière (« \\x08 ») au lieu de « \\b », écrit sans chaîne
    brute ; la règle n'a jamais rien typé (aucune fiche « dsp » sur la base L4, mesure du 28/10). Tout octet de contrôle
    hors tabulation et fin de ligne dans une table de data/reference est une faute."""
    import re
    tables = sorted((RACINE / "data/reference").rglob("*.csv"))
    assert len(tables) > 30                       # une preuve sur zéro table ne prouve rien
    fautes = [(p.name, i) for p in tables for i, l in enumerate(p.read_bytes().split(b"\n"), 1)
              if re.search(rb"[\x00-\x08\x0b\x0c\x0e-\x1f]", l)]
    assert fautes == []


def test_types_p2_sont_les_types_du_lot_l4():
    # « fcil » et « dsp » entrent avec P2 (retypage 13712 et motif de T25 réparé) : tous les types du lot sont filtrables.
    assert set(TYPES_L4) == set(o.TYPES_P2)
    assert set(o.TYPES_P2) <= set(get_args(o.TypeFormationL4)) and set(o.TYPES_P2) <= set(o.TYPES_PHRASE)
    assert not set(o.TYPES_P2) & set(get_args(o.TypeFormationEco))


def test_verifier_types_refuse_les_types_l4_sans_la_v2s_et_les_accepte_avec():
    base = [*get_args(o.TypeFormationCs), "master", "autre", "dcg", *o.TYPES_P2]
    with pytest.raises(ValueError, match="ni filtrables ni exclus"):
        o.verifier_types(base)
    o.verifier_types(base, l4=True)
    with pytest.raises(ValueError, match="'type_inconnu'"):
        o.verifier_types([*base, "type_inconnu"], l4=True)


def test_un_type_filtrable_sans_libelle_refuse_l_ouverture_de_la_v2s(monkeypatch):
    monkeypatch.delitem(o.TYPES_PHRASE, "efts")
    with pytest.raises(ValueError, match="sans libellé.*efts"):
        o.verifier_types(["efts"], l4=True)


def test_schema_v2s_admet_les_types_l4_et_l_ancien_les_refuse():
    o.ChercherFormationsL4.model_validate({"types": ["efts", "iep"]})
    with pytest.raises(ValueError):
        o.ChercherFormationsEco.model_validate({"types": ["efts"]})
    o.TrouverFormationL4.model_validate({"texte": "xy", "types": list(get_args(o.TypeFormationL4))})


@SANS_BASE_L4
def test_la_base_l4_ouvre_en_v2s_et_pas_sans():
    from src.eval.couverture.acces import outils_servis
    with pytest.raises(ValueError, match="ni filtrables ni exclus"):
        outils_servis(str(BASE), True, l4=False)
    outils = outils_servis(str(BASE), True)
    r = outils.executer("lister_valeurs", {"champ": "type"}, EtatConversation())
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        en_base = {x for (x,) in con.execute("SELECT DISTINCT type FROM formation")} & set(o.TYPES_P2)
    assert len(en_base) >= 8
    for t in en_base:
        assert f"{t} (" in r.texte, t


@SANS_BASE_L4
def test_filtre_par_type_l4_rend_toutes_les_fiches_du_type():
    from src.eval.couverture.acces import outils_servis
    outils = outils_servis(str(BASE), True, l4=True)
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        comptes = dict(con.execute("SELECT type, count(*) FROM formation GROUP BY type"))
    presents = sorted(set(comptes) & set(o.TYPES_P2))
    assert len(presents) >= 8          # base L4 : 8 types du lot ; base P2 : 10 (fcil et dsp, B264)
    for t in presents:
        r = outils.executer("chercher_formations", {"types": [t], "limite": 1}, EtatConversation())
        assert r.erreur is None
        assert (f"{comptes[t]} formation(s) trouvée(s)" in r.texte), (t, r.texte[:200])


# ── B260 : pas de note PASS-LAS quand le filtre de types les écarte ─────────────────────────────
@SANS_BASE_L4
@pytest.mark.parametrize("sabotage", [None, "note_sante_sur_types"])
def test_deust_pharmacie_sans_note_pass_las(monkeypatch, sabotage):
    from src.eval.couverture.acces import outils_servis
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", sabotage)
    outils = outils_servis(str(BASE), True, l4=True)
    r = outils.executer("chercher_formations", {"types": ["deust"], "intitule_contient": "pharmacie"},
                        EtatConversation())
    assert "DEUST" in r.texte
    assert ("Lu comme une demande" in r.texte) == bool(sabotage)
    # Sans filtre de types, la note reste : « pharmacie » seul oriente vers PASS et LAS.
    r = outils.executer("chercher_formations", {"intitule_contient": "pharmacie"}, EtatConversation())
    assert "Lu comme une demande" in r.texte


# ── B240 : campus à l'étranger du même établissement, hors d'une commune française ──────────────
class _Stub:
    paysage_de = {"a": "P1", "b": "P1", "c": "P2", "d": "P1", "x": "P2"}


def _f(i):
    return {"id": i}


@pytest.mark.parametrize("sabotage", [None, "ailleurs_ignore"])
def test_ailleurs_garde_le_meme_paysage_au_score_plein(monkeypatch, sabotage):
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", sabotage)
    garde = [(1.0, _f("a"), [], 0.0), (0.5, _f("c"), [], 0.0)]
    hors = [(1.0, _f("d")), (0.5, _f("b")), (1.0, _f("x"))]
    rendus = [f["id"] for f in o.Outils._ailleurs(_Stub(), garde, hors)]
    # « b » : score partiel ; « x » : son établissement (P2) n'a qu'une fiche montrée partielle.
    assert rendus == ([] if sabotage else ["d"])
    assert o.Outils._ailleurs(_Stub(), garde, []) == []          # sans commune, rien


@SANS_BASE_L4
@pytest.mark.parametrize("sabotage", [None, "ailleurs_ignore"])
def test_e12_dauphine_londres_et_madrid_rendus_avec_commune_paris(monkeypatch, sabotage):
    """Recette P1, E12 (diag_e12_hors_ligne.json) : l'appel du modèle, rejoué hors ligne."""
    from src.eval.couverture.acces import outils_servis
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", sabotage)
    outils = outils_servis(str(BASE), True)
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        # B240 ne vise que les fiches à l'étranger qui portent un établissement Paysage (Outils.etranger_paysage). Lot
        # Dauphine, v2t (30/10) : les 2 fiches de Tunis nées du site (univ:) sont à l'étranger sans Paysage, hors du
        # signal ; sans cette jointure, la requête en trouvait 4 au lieu de Madrid et Londres.
        etranger = [r[0] for r in con.execute(
            "SELECT f.id FROM formation f JOIN lieu l ON l.id = f.id AND l.rang = 1 JOIN identifiant i ON "
            "i.noeud_id = f.id AND i.systeme = 'paysage' WHERE l.code_departement = '99' "
            "AND f.etablissement LIKE '%Dauphine%' ORDER BY f.id")]
    assert len(etranger) == 2                 # Madrid et Londres, tirés de la base (règle 13 iii)
    r = outils.executer("trouver_formation", {"texte": "sciences des organisations", "commune": "Paris"},
                        EtatConversation())
    assert all((i in r.ids) != bool(sabotage) for i in etranger)
    assert ("À l'étranger, le même établissement" in r.texte) != bool(sabotage)


@SANS_BASE_L4
def test_commune_francaise_ne_signale_pas_les_autres_sites_en_france():
    """Contrôle négatif : 30 des 171 appels réels déclenchaient le signal étendu à la France (mesure du 28/10)."""
    from src.eval.couverture.acces import outils_servis
    outils = outils_servis(str(BASE), True)
    r = outils.executer("trouver_formation", {"texte": "BUT informatique", "commune": "Montreuil", "types": ["but"]},
                        EtatConversation())
    assert r.erreur is None and "ailleurs" not in r.meta and "À l'étranger" not in r.texte


# ── B241 : bornes de l'ensemble lu ───────────────────────────────────────────────────────────────
class _StubBornes:
    l4 = True

    def _marque_borne(self, fid):       # R3 (18/11) : marque LAS d'une borne, sans objet pour ces fiches fictives
        return ""


@pytest.mark.parametrize("sabotage", [None, "bornes_ignorees"])
def test_bornes_lues_sur_au_moins_deux_fiches(monkeypatch, sabotage):
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", sabotage)
    vs = [{"id": "a", "cle": "insertion.taux_emploi_12m", "valeur": 58.0, "portee": None},
          {"id": "b", "cle": "insertion.taux_emploi_12m", "valeur": 73.0, "portee": None},
          {"id": "c", "cle": "insertion.taux_emploi_12m", "valeur": 99.0, "portee": "predecesseur"},
          {"id": "a", "cle": "cout.scolarite_annuel_eur", "valeur": 175.0, "portee": None}]
    t = o.Outils._bornes_lues(_StubBornes(), vs, 3)
    if sabotage:
        assert t == ""
    else:
        # le prédécesseur n'entre pas dans les bornes ; un champ porté par une seule fiche ne fait pas de fourchette
        assert "de 58 % [a] à 73 % [b] (2 fiches)" in t and "coût" not in t and "99" not in t


@SANS_BASE_L4
@pytest.mark.parametrize("sabotage", [None, "bornes_ignorees"])
def test_v_san_20_le_cout_max_de_l_ensemble_contredit_0_a_175(monkeypatch, sabotage):
    """Recette P1, V-SAN-20.0 : l'appel du modèle, rejoué. psup:26013 (ergothérapie, publique, 1 709 € par an) est dans
    l'ensemble filtré ; le maximum rendu ne peut pas être sous lui."""
    from src.eval.couverture.acces import outils_servis
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", sabotage)
    outils = outils_servis(str(BASE), True)
    r = outils.executer("chercher_formations", {"limite": 5, "statut": "public", "types": ["diplome_sante"]},
                        EtatConversation())
    hauts = [v for v in r.valeurs if v["cle"] == "cout.scolarite_annuel_eur:max"]
    if sabotage:
        assert not hauts and "Sur les" not in r.texte
    else:
        with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
            ergo = con.execute("SELECT valeur_num FROM valeur WHERE id = 'psup:26013' "
                               "AND champ = 'cout.scolarite_annuel_eur'").fetchone()[0]
        assert ergo == 1709 and hauts and hauts[0]["valeur"] >= ergo
        assert hauts[0]["portee"].startswith(f"ensemble : sur les {r.meta['nb_resultats']} formations")


@SANS_BASE_L4
def test_bts_marseille_la_borne_haute_lue_est_le_cfa():
    """Recette P1 et témoins de prod du 28/10 : « 2 sur 3 dans le meilleur des cas » alors que le CFA est à 3 sur 4."""
    from src.eval.couverture.acces import outils_servis
    outils = outils_servis(str(BASE), True)
    ids = ["psup:2566", "psup:2608", "psup:2777", "psup:2802", "psup_app:18218"]
    r = outils.executer("lire_fiche", {"ids": ids}, EtatConversation())
    cfa = max(v["valeur"] for v in r.valeurs if v["id"] == "psup_app:18218" and v["cle"] == "insertion.taux_emploi_12m")
    assert cfa >= 70 and f"à {int(cfa)} % [psup_app:18218]" in r.texte


# ── B220 : chaînes de procédure du lot L4 ─────────────────────────────────────────────────────────
def test_chaque_regle_des_chaines_l4_est_un_enregistrement_citable():
    from src.v2 import chaines_l4 as cl
    ids = set()
    for cle, c in cl.CHAINES.items():
        texte, meta, _ = cl.chaine(cle, "x")
        assert len(meta["enregistrements"]) == len(c["regles"]) >= 3, cle
        for i, e in meta["enregistrements"].items():
            assert f"[[{i}]]" in texte and e["texte"] and e["source"]["url"].startswith("https://")
        ids |= set(meta["enregistrements"])
    assert len(ids) == sum(len(c["regles"]) for c in cl.CHAINES.values())       # aucun identifiant partagé


def test_chaines_l4_par_type_et_levier(monkeypatch):
    from src.v2 import chaines_l4 as cl
    assert cl.cle_de_fiche({"type": "efts"}) == "travail_social" and cl.cle_de_fiche({"type": "iep"}) == "iep"
    assert cl.cle_de_fiche({"type": "licence", "filiere": "Droit"}) == "droit"
    assert cl.cle_de_fiche({"type": "bts", "filiere": "Droit"}) is None
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "chaines_l4_ignorees")
    assert cl.cle_de_fiche({"type": "efts"}) is None


@SANS_BASE_L4
@pytest.mark.parametrize("sabotage", [None, "chaines_l4_ignorees"])
def test_suites_d_une_fiche_efts_et_d_une_licence_de_droit(monkeypatch, sabotage):
    from src.eval.couverture.acces import outils_servis
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", sabotage)
    outils = outils_servis(str(BASE), True)
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        efts = con.execute("SELECT min(id) FROM formation WHERE type = 'efts'").fetchone()[0]
    r = outils.executer("suites", {"id": efts}, EtatConversation())
    if sabotage:
        assert "grade de licence" not in r.texte
    else:
        assert r.meta["chaine_l4"] == "travail_social" and "grade de licence [[l-" in r.texte
    r = outils.executer("suites", {"mention": "Droit"}, EtatConversation())
    assert "mentions de master compatibles" in r.texte                       # les suites officielles restent
    assert ("CRFPA" in r.texte) != bool(sabotage)


# ── B244 : « analyste » n'est plus lu comme psychanalyste ─────────────────────────────────────────
@SANS_BASE_L4
def test_c5_ne_lit_plus_analyste_comme_psychanalyste(monkeypatch):
    from src.v2 import metiers as mt
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        assert "ANALYSTE" not in mt.lexique(con)
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "pluriels_et_formes")    # levier existant : liste d'exclusion ignorée
        assert mt.lexique(con).get("ANALYSTE", (None,))[0] == "met:MET.279"


# ── B232 : métiers des masters compatibles regroupés par famille ROME ────────────────────────────
def test_familles_rome_tirees_du_brut():
    from src.v2 import metiers as mt
    assert len(mt.FAMILLES) == 14 and mt.FAMILLES["M"] == "Support à l'entreprise"
    assert set(o.MetiersL4.model_fields["famille"].annotation.__args__[0].__args__) == {*mt.FAMILLES, "autres"}


@SANS_BASE_L4
@pytest.mark.parametrize("sabotage", [None, "metiers_non_regroupes"])
def test_licence_maths_sortie_bornee_et_famille_complete(monkeypatch, sabotage):
    from src.eval.couverture.acces import outils_servis
    from src.v2 import metiers as mt
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", sabotage)
    outils = outils_servis(str(BASE), True)
    r = outils.executer("metiers", {"mention": "licence Mathématiques"}, EtatConversation())
    if sabotage:
        assert "grands domaines du ROME" not in r.texte and "Masters compatibles avec cette licence" in r.texte
        return
    assert "grands domaines du ROME" in r.texte and "`famille`" in r.texte
    familles = [ligne for ligne in r.texte.splitlines() if ligne.startswith("- ") and ", code " in ligne]
    assert 2 <= len(familles) <= 9
    code = familles[0].split(", code ")[1].split(")")[0]
    f = outils.executer("metiers", {"mention": "licence Mathématiques", "famille": code}, EtatConversation())
    assert f.erreur is None and mt.V06_FAMILLE_TETE_M14.split("{")[0] in f.texte
    cites = {i for i in re.findall(r"\[\[(m-[0-9a-f]+)\]\]", f.texte)}
    assert cites and cites <= set(f.meta["enregistrements"])              # chaque métier rendu est citable


def test_famille_refusee_avec_un_metier():
    with pytest.raises(ValueError):
        o.MetiersL4.model_validate({"metier": "actuaire", "famille": "Z"})


# ── B261 : la fiche « Comment je fonctionne » compte les fiches servies sans domaine ──────────────────────────────
def test_compte_de_la_fiche_compte_les_fiches_sans_domaine(monkeypatch):
    """Accord de Jarvis du 28/10 : fiches rangées en principal + fiches à raison interne « non_precise » (B263). Témoin
    rouge par injection : sans elles, le compte baisse et le contrôle du démarrage rougit."""
    from types import SimpleNamespace
    from src.v2 import connaissance as cn
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE rangement_lu (id, role, cle)")
    con.execute("CREATE TABLE formation (id, domaine)")
    con.executemany("INSERT INTO rangement_lu VALUES (?, 'principal', 'info')", [("psup:1",), ("psup:2",)])
    con.executemany("INSERT INTO formation VALUES (?, ?)", [("psup:1", "info"), ("psup:2", "info"),
                                                             ("psup:3", "non_precise")])
    fiche = SimpleNamespace(par_id={cn.FICHE_COMPTE: {"texte": "Je connais 3 formations, tirées de Parcoursup"}})
    assert cn.compte_base(con) == 3 and cn.ecart_compte_fiche(fiche, con) is None
    monkeypatch.setattr(cn, "NON_PRECISE", "valeur_absente")
    assert cn.compte_base(con) == 2
    assert cn.ecart_compte_fiche(fiche, con) == "la fiche cite 3 formations, la base en range 2"


# ── B270 : la voie du CRPE (B201) relie une étape-concours, sans type de formation, au métier professeur des écoles ──
def _con_relies(lignes: list[tuple]) -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE noeud (noeud_id, type_noeud, type_formation)")
    con.executemany("INSERT INTO noeud VALUES (?, ?, ?)", lignes)
    con.execute("CREATE VIEW metier_lu AS SELECT noeud_id AS de FROM noeud")
    return con


def test_b270_une_etape_concours_reliee_n_est_pas_un_type_de_formation():
    """Suite du 29/10 sur la base P2 : `etape:crpe_externe` (nature concours, type None, lien L10 relu en 13739) faisait
    lever `phrase_relies` à l'ouverture de `metiers` (30 fichiers rouges). Le concours n'est pas un type de formation : il
    est ignoré ; une FORMATION sans type reste refusée (le garde de B.3 garde sa dent)."""
    from src.v2 import metiers as mt
    con = _con_relies([("dn:master:X", "diplome_national", "master"), ("etape:crpe_externe", "etape", None)])
    assert mt.phrase_relies(con) == "des masters"
    con = _con_relies([("dn:master:X", "diplome_national", "master"), ("dn:x:Y", "diplome_national", None)])
    with pytest.raises(ValueError, match="sans libellé"):
        mt.phrase_relies(con)


@SANS_BASE_L4
def test_b270_la_base_p2_ouvre_metiers_et_la_phrase_ne_nomme_pas_le_concours():
    from src.v2 import metiers as mt
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        assert con.execute("SELECT count(*) FROM metier_lu WHERE de = 'etape:crpe_externe'").fetchone()[0] == 1
        mt.verifier_base(con)
        assert "concours" not in mt.phrase_relies(con).lower()


# ── B276 : le libellé de la source devenirenseignant suit les pages relevées (B201 en avait ajouté 2) ──────────────
def test_b276_libelle_devenirenseignant_compte_les_pages_relevees(monkeypatch):
    """29/10 : le libellé écrit en dur disait « 3 pages, relevé du 05/10/2026 » pour 5 pages relevées jusqu'au 28/10.
    Témoin rouge par injection : une page de plus dans les relevés change le compte du libellé."""
    import json as _json
    from src.collect import graphe_metiers as gm
    releves = _json.loads((gm.PAGES / "releves.json").read_text(encoding="utf-8"))
    pages = [r for n, r in releves.items() if n != "note" and r["source_id"] == "devenirenseignant_2026"]
    lib = next(s["libelle"] for s in gm.sources_table() if s["source_id"] == "devenirenseignant_2026")
    assert len(pages) == 5 and lib.endswith("CAPES, master M2E et CRPE (5 pages, relevés du 05/10/2026 au 28/10/2026)")
    plus = dict(releves, **{"page_temoin.html": dict(pages[0], date_releve="2026-10-30")})
    vrai = gm.Path.read_text
    monkeypatch.setattr(gm.Path, "read_text", lambda self, *a, **k: _json.dumps(plus) if self.name == "releves.json"
                        else vrai(self, *a, **k))
    lib = next(s["libelle"] for s in gm.sources_table() if s["source_id"] == "devenirenseignant_2026")
    assert "(6 pages, relevés du 05/10/2026 au 30/10/2026)" in lib


# ── B278 : la chaîne d'un métier relié (table relue par Jarvis, Matteo 13784) et celle d'une fiche lue ────────────────
@pytest.fixture(scope="module")
def outils_l4():
    if not _base_l4():
        pytest.skip("base L4 absente")
    x = o.Outils(chemin_base=BASE, conversation=True, fil=True, l4=True)
    x.activer_metiers(v06=True)
    return x


def test_b278_table_reproductible_depuis_la_base():
    import importlib.util
    if not _base_l4():
        pytest.skip("base L4 absente")
    s = importlib.util.spec_from_file_location("b278", RACINE / "docs/couverture/p2/b278_metiers_chaines.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    fichier = json.loads((RACINE / "src/v2/metiers_chaines.json").read_text(encoding="utf-8"))
    cle = lambda xs: sorted((x["metier"], x["chaine"], tuple(x["departs"])) for x in xs)   # noqa: E731
    assert cle(m.construire(str(BASE))["lignes"]) == cle(fichier["lignes"]) and len(fichier["lignes"]) == 38


def test_b278_metier_relie_recoit_sa_chaine_apres_ses_formations(outils_l4, monkeypatch):
    from src.v2 import chaines_l4 as cl
    t = outils_l4.executer("metiers", {"metier": "éducateur spécialisé"}, EtatConversation()).texte
    tete = cl.TETE_METIER.format(titre=cl.TITRES["travail_social"])
    assert tete in t and t.index(tete) > t.index("Métier :") and t.count(tete) == 1
    assert cl.TETE_METIER.format(titre=cl.TITRES["ecoles_art"]) in outils_l4.executer(
        "metiers", {"metier": "designer graphique"}, EtatConversation()).texte
    assert "Une des voies" not in outils_l4.executer("metiers", {"metier": "conseiller"}, EtatConversation()).texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "chaines_l4_ignorees")
    assert tete not in outils_l4.executer("metiers", {"metier": "éducateur spécialisé"}, EtatConversation()).texte


def test_b278_lire_fiche_rend_la_chaine_une_fois_et_levier(outils_l4, monkeypatch):
    from src.v2 import chaines_l4 as cl
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        made = [r[0] for r in con.execute("SELECT id FROM formation WHERE type = 'dn_made' ORDER BY id LIMIT 2")]
        droit = con.execute("SELECT id FROM formation WHERE type = 'licence' AND filiere = 'Droit' ORDER BY id").fetchone()[0]
    t = outils_l4.executer("lire_fiche", {"ids": made}, EtatConversation()).texte
    assert t.count(cl.TITRES["ecoles_art"]) == 1
    assert cl.TITRES["droit"] not in outils_l4.executer("lire_fiche", {"id": droit}, EtatConversation()).texte
    # La v2r (l4=False) refuse d'ouvrir la base P2 (B221) : le témoin rouge est le levier.
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "chaines_l4_ignorees")
    assert cl.TITRES["ecoles_art"] not in outils_l4.executer("lire_fiche", {"ids": made}, EtatConversation()).texte
