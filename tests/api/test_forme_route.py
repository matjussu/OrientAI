"""Lot B « forme » côté route (CONTRAT-forme-lotB v1.0, section 3) : vecteurs V12 à V14 rejoués octet pour octet
(hors `latency_ms`), et les garanties G3 à G6 et G10 avec leurs leviers (`ORIENTIA_SABOTAGE_PROD`, règle 9).

Pipeline remplacé par une doublure, base C remplacée par une base miniature (`scenarios_forme.py`) : aucun appel au
modèle, et les tests tournent sans la vraie base (CI). Les contrôles G3 et G4 recalculent depuis la base et la trace,
sans passer par `src/api/forme.py`.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import forme, server
from src.api import v2 as sv2
from src.v2.conversations import Memoire
from tests.api.scenarios_forme import CID, SCENARIOS, OutilsMiniature, base_miniature

RACINE = Path(__file__).resolve().parents[2]
VECTEURS = {v["id"]: v for v in json.loads((RACINE / "docs/prod/vecteurs_sse_v2.json").read_text(encoding="utf-8"))["vecteurs"]}
LATENCE_FIGEE = 41250.0


class Releve:
    appels = ()        # aucun appel compté : le journal par appel lit cette liste (ordre 2026-10-26-1100)

    def par_modele(self):
        return {"zai-glm-5-3": {"appels": 1, "entree": 1000, "sortie": 200, "non_mesures": 0}}


class ClientFaux:
    def nouveau_releve(self):
        return Releve()


class PipelineScenario:
    def __init__(self, s: dict):
        self.s = s

    def repondre(self, message, etat, on_etape=None):
        for e in self.s["etapes"]:
            on_etape(e)
        etat.historique += [{"role": "user", "content": message}, {"role": "assistant", "content": self.s["reponse"]}]
        return {"reponse": self.s["reponse"], "sources": self.s["sources"],
                "trace": {"secours": None, "court_circuit": False, "garantie_adosses": True, **self.s["trace"]}}


@pytest.fixture
def con():
    return base_miniature()


def jouer(monkeypatch, con, vid: str) -> list[str]:
    """Trames brutes `data: ...` du tour du vecteur, `latency_ms` figée."""
    monkeypatch.delenv("ORIENTIA_API_KEY", raising=False)
    server._rate_buckets.clear()
    fabrique, question, k = SCENARIOS[vid]
    s = sv2.ServiceV2(outils=OutilsMiniature(con), fabriquer=lambda: (ClientFaux(), PipelineScenario(fabrique())),
                      memoire=Memoire(), empreinte={})
    monkeypatch.setattr(server, "_v2", s)
    r = TestClient(server.app).post("/v2/answer/stream", json={"question": question, "conversation_id": CID.format(k)})
    assert r.status_code == 200
    out = []
    for b in r.text.split("\n\n"):
        if not b.startswith("data: "):
            continue
        t = json.loads(b[len("data: "):])
        if t["type"] == "done":
            t["latency_ms"] = LATENCE_FIGEE
        out.append("data: " + json.dumps(t, ensure_ascii=False))
    return out


def corps(trames: list[str]) -> list[dict]:
    return [json.loads(t[len("data: "):]) for t in trames]


# ─────────────────────────── vecteurs ───────────────────────────

# Refonte Clairière (src/api/clairiere.py) : clés AJOUTÉES à `done`. Retirées, le flux redevient le vecteur d'avant à
# l'octet : c'est la preuve que rien d'existant n'a bougé (ni valeur, ni ordre des clés, ni format).
AJOUTS_DONE = ("tour_id", "crise")
AJOUTS_VERIFICATION = ("fiches_lues", "pages", "recherches_vides")
AJOUTS_AIDE = ("titre", "intro", "numeros", "autour")
# C5, Q16 (contrat C5-fiche du site, section 3) : clés AJOUTÉES à chaque formation de la trame `formations`.
AJOUTS_FORMATION = ("selectivite", "prepa_integree", "cout")


def sans_ajouts_clairiere(trames: list[str]) -> list[str]:
    out = []
    for f in trames:
        corps_, fin = f.rstrip("\n"), f[len(f.rstrip("\n")):]
        t = json.loads(corps_[len("data: "):])
        if t.get("type") == "done":
            for k in AJOUTS_DONE:
                t.pop(k, None)
            for k in AJOUTS_VERIFICATION:
                (t.get("verification") or {}).pop(k, None)
            for k in AJOUTS_AIDE:
                (t.get("aide") or {}).pop(k, None)
            f = f"data: {json.dumps(t, ensure_ascii=False)}{fin}"
        out.append(f)
    return sans_ajouts_c5(out)


def sans_ajouts_c5(trames: list[str]) -> list[str]:
    """Retire les clés de C5 des formations de la trame `formations`, et rien d'autre."""
    out = []
    for f in trames:
        corps_, fin = f.rstrip("\n"), f[len(f.rstrip("\n")):]
        t = json.loads(corps_[len("data: "):])
        if t.get("type") == "formations":
            for b in t["blocs"]:
                for fo in b["formations"]:
                    for k in AJOUTS_FORMATION:
                        fo.pop(k, None)
            f = f"data: {json.dumps(t, ensure_ascii=False)}{fin}"
        out.append(f)
    return out


@pytest.mark.parametrize("vid", ["V12", "V13", "V14"])
def test_vecteur_rejoue_octet_pour_octet(monkeypatch, con, vid):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    attendu = [f for f in VECTEURS[vid]["flux"] if f.startswith("data: ")]
    joue = jouer(monkeypatch, con, vid)
    assert sans_ajouts_clairiere(joue) == attendu
    # Et les ajouts sont bien là (sans eux, l'égalité ci-dessus ne prouverait rien de la refonte).
    done = corps(joue)[-1]
    assert done["type"] == "done" and isinstance(done.get("tour_id"), str) and done["tour_id"]
    assert all(k in done["verification"] for k in AJOUTS_VERIFICATION)
    formations = [fo for t in corps(joue) if t.get("type") == "formations" for b in t["blocs"] for fo in b["formations"]]
    assert all(fo.get("selectivite") == "selective" for fo in formations)
    assert formations or vid != "V12"             # V12 a une trame `formations` : les ajouts de C5 y sont vus


def test_panne_de_l_ajout_clairiere_rend_le_flux_d_avant(monkeypatch, con):
    """Injection d'une panne dans clairiere.champs : le tour va au bout, sans ajout, et le flux est le vecteur d'avant
    à l'octet (sans retrait d'aucune clé). Témoin de l'inverse : sans panne, les ajouts sont présents (test précédent)."""
    from src.api import clairiere

    def panne(*a, **k):
        raise RuntimeError("panne injectée")

    monkeypatch.setattr(clairiere, "champs", panne)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    attendu = [f for f in VECTEURS["V12"]["flux"] if f.startswith("data: ")]
    assert sans_ajouts_c5(jouer(monkeypatch, con, "V12")) == attendu         # C5 n'est pas en panne : ses clés partent


def test_panne_des_ajouts_c5_rend_la_trame_d_avant(monkeypatch, con):
    """Panne injectée dans les ajouts de C5 de la trame : le tour va au bout, la trame `formations` est celle d'avant C5
    à l'octet (sans retrait des clés de C5) ; seuls les ajouts Clairière de `done` restent à retirer. Témoin de l'inverse :
    sans panne, les clés de C5 sont présentes (test_vecteur_rejoue_octet_pour_octet)."""
    def panne(*a, **k):
        raise RuntimeError("panne injectée")

    monkeypatch.setattr(forme, "_ajouts_c5", panne)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    attendu = [f for f in VECTEURS["V12"]["flux"] if f.startswith("data: ")]
    joue = jouer(monkeypatch, con, "V12")
    trame = [f for f in joue if '"type": "formations"' in f]
    assert trame and trame == [f for f in attendu if '"type": "formations"' in f]
    assert sans_ajouts_clairiere(joue) == attendu


def test_temoin_un_ajout_qui_modifie_l_existant_rougit(monkeypatch, con):
    """Contrôle positif de sans_ajouts_clairiere : un ajout qui touche aussi une valeur existante (le compte de
    fiches) n'est pas masqué par le retrait des clés ajoutées."""
    from src.api import clairiere
    vrai = clairiere.champs

    def fautif(*a, **k):
        out = vrai(*a, **k)
        out["verification"] = {**out["verification"], "fiches": out["verification"]["fiches"] + 1}
        return out

    monkeypatch.setattr(clairiere, "champs", fautif)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    attendu = [f for f in VECTEURS["V12"]["flux"] if f.startswith("data: ")]
    assert sans_ajouts_clairiere(jouer(monkeypatch, con, "V12")) != attendu


def test_v15_meme_flux_que_v12():
    assert VECTEURS["V15"]["flux"] == VECTEURS["V12"]["flux"]


def test_v17_trame_v13_rejouee_avec_rangements(monkeypatch, con):
    # Marche M2 des domaines (contrat du panneau, section 17) : le scénario de V12 (= V16) sur une base dont psup:101 et
    # psup:102 ont un rangement relu, psup_app:103 aucun ; le flux est V17 octet pour octet.
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    con.executemany("INSERT INTO rangement_lu VALUES (?,?,?,?,?,?)",
                    [("psup:101", "principal", 1, "info", "Informatique", 1),
                     ("psup:102", "principal", 1, "info", "Informatique", 1),
                     ("psup:102", "secondaire", 1, "maths", "Maths", 2)])
    attendu = [f for f in VECTEURS["V17"]["flux"] if f.startswith("data: ")]
    assert sans_ajouts_clairiere(jouer(monkeypatch, con, "V12")) == attendu
    # Témoin : sans rangement, le même scénario redonne V16, sans bloc.
    con.execute("DELETE FROM rangement_lu")
    assert sans_ajouts_clairiere(jouer(monkeypatch, con, "V12")) == [f for f in VECTEURS["V16"]["flux"] if f.startswith("data: ")]


# ─────────────────────────── G5 : ordre ───────────────────────────

def _ordre_v11(types: list[str]) -> bool:
    """etape|etape_fin* -> sources -> formations? -> token -> done (contrat 3.1)."""
    i = 0
    while i < len(types) and types[i] in ("etape", "etape_fin"):
        i += 1
    reste = types[i:]
    return reste in (["sources", "token", "done"], ["sources", "formations", "token", "done"])


@pytest.mark.parametrize("vid", ["V12", "V13", "V14"])
def test_g5_ordre(monkeypatch, con, vid):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    assert _ordre_v11([t["type"] for t in corps(jouer(monkeypatch, con, vid))])


def test_g5_sabotage_formations_apres_token_fait_rougir(monkeypatch, con):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "formations_apres_token")
    assert not _ordre_v11([t["type"] for t in corps(jouer(monkeypatch, con, "V12"))])


# ─────────────────────────── G3 et G4 : chiffres et liens contre la base ───────────────────────────

def controle_blocs(bloc: dict, trace: dict, con) -> list[str]:
    """Contrôle indépendant de `forme.py` : chaque chiffre est une valeur rendue pour CET identifiant (même notion, même
    session), chaque lien vient de la base. Rend les écarts ; un bloc sans chiffre contrôlé est un écart (forme
    dégénérée interdite, règle 9)."""
    ecarts, controles = [], 0
    for b in bloc["blocs"]:
        for f in b["formations"]:
            ligne = con.execute("SELECT espace, uai, identifiant_source, lien_officiel FROM formation WHERE id = ?",
                                (f["id"],)).fetchone()
            espace, uai, ifc, lien = ligne
            attendu = f"https://monmaster.gouv.fr/formation/{uai}/{ifc}/detail" if espace == "mm" else lien
            if f["lien"] != attendu:
                ecarts.append(f"lien {f['id']} : {f['lien']} au lieu de {attendu}")
            for c in f["chiffres"]:
                controles += 1
                cle = c["champ"] + (f"@{c['session']}" if c["session"] else "")
                if not any(v["id"] == f["id"] and v["cle"] == cle and abs(v["valeur"] - c["valeur"]) < 1e-9
                           for v in trace["valeurs_designees"]):
                    ecarts.append(f"chiffre {f['id']} {cle} = {c['valeur']} absent des valeurs rendues")
    if controles == 0:
        ecarts.append("aucun chiffre contrôlé")
    return ecarts


@pytest.mark.parametrize("vid", ["V12", "V13"])
def test_g3_g4_blocs_contre_la_base(monkeypatch, con, vid):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    bloc = next(t for t in corps(jouer(monkeypatch, con, vid)) if t["type"] == "formations")
    assert controle_blocs(bloc, SCENARIOS[vid][0]()["trace"], con) == []


@pytest.mark.parametrize("levier, motif", [("chiffre_bloc_invente", "chiffre"), ("lien_invente", "lien")])
def test_g3_g4_sabotage_fait_rougir(monkeypatch, con, levier, motif):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", levier)
    bloc = next(t for t in corps(jouer(monkeypatch, con, "V13")) if t["type"] == "formations")
    ecarts = controle_blocs(bloc, SCENARIOS["V13"][0]()["trace"], con)
    assert ecarts and all(e.startswith(motif) for e in ecarts)


def test_g3_bloc_sans_chiffre_rougit(con):
    assert controle_blocs({"blocs": []}, {"valeurs_designees": []}, con) == ["aucun chiffre contrôlé"]


# ─────────────────────────── G6 : sources ───────────────────────────

def _sources_propres(sources: list[dict]) -> bool:
    ids = [s["id"] for s in sources]
    return len(ids) == len(set(ids)) and all(s.get("nom") for s in sources)


def test_g6_sources_dedoublonnees_et_nommees(monkeypatch, con):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    s = next(t for t in corps(jouer(monkeypatch, con, "V12")) if t["type"] == "sources")["sources"]
    assert _sources_propres(s)
    assert next(x for x in s if x["id"] == "psup:101")["sources_ids"] == ["parcoursup_2025", "page_publique_parcoursup"]


def test_g6_sabotage_sources_brutes_fait_rougir(monkeypatch, con):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "sources_brutes")
    s = next(t for t in corps(jouer(monkeypatch, con, "V12")) if t["type"] == "sources")["sources"]
    assert not _sources_propres(s)


def test_g6_procedure_nommee_et_section_jamais_brute(con):
    r = {"sources": [{"id": "esr-lp-but-01", "source_id": "esr-lp-but-86602"}],
         "trace": {"sources_procedures": [{"source_id": "psup-calendrier", "url": "https://www.parcoursup.gouv.fr/x"}]}}
    corpus = {"esr-lp-but-86602": {"organisme": "Ministere de l'Enseignement superieur", "titre_page": "Le BUT",
                                   "url": "https://www.enseignementsup-recherche.gouv.fr/but"},
              "psup-calendrier": {"organisme": "Parcoursup", "titre_page": "Calendrier", "url": "https://www.parcoursup.gouv.fr/x"}}
    s = forme.sources(r, con, corpus)
    assert [x["nom"] for x in s] == ["Ministere de l'Enseignement superieur", "Parcoursup"]
    assert all(x["source"] == "procedure" for x in s) and "esr-lp-but-01" not in json.dumps(s)


# ─────────────────────────── G10 : règle de rendu ───────────────────────────

def _bloc(con, ids, **trace):
    return forme.formations({"designees": ids, "valeurs_designees": [], **trace}, con)


CAS = [  # (identifiants, attendu : [(plateforme, forme, groupé)] ou None)
    ([], None),
    (["psup:101"], [("parcoursup", "fiche", False)]),
    (["mm:0900828A12M7"], [("monmaster", "fiche", False)]),
    (["psup:101", "psup:102", "psup_app:103"], [("parcoursup", "liste", False)]),
    ([f"psup:2{i:02d}" for i in range(1, 8)], [("parcoursup", "tableau", False)]),
    (["psup:101", "mm:0900828A12M7"], [("parcoursup", "liste", False), ("monmaster", "liste", False)]),
    ([f"psup:2{i:02d}" for i in range(1, 8)] + ["mm:0900828A12M7", "mm:0900830CUA2R"],
     [("parcoursup", "tableau", False), ("monmaster", "liste", False)]),
]


def _formes(b):
    return None if b is None else [(x["plateforme"], x["forme"], x["groupe_par_etablissement"]) for x in b["blocs"]]


@pytest.mark.parametrize("ids, attendu", CAS)
def test_g10_regle_de_rendu(monkeypatch, con, ids, attendu):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    assert _formes(_bloc(con, ids)) == attendu


def test_g10_r0_court_circuit_et_secours_vide(con):
    assert _bloc(con, ["psup:101"], court_circuit=True) is None
    assert _bloc(con, ["psup:101"], secours="vide") is None
    assert _bloc(con, ["psup:999"]) is None             # identifiant absent de la base : rien d'affiché


def test_g10_r4_groupement_a_20(monkeypatch, con):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    for i in range(20):
        con.execute("INSERT INTO formation (id, espace, identifiant_source, intitule, specialite, etablissement, uai, "
                    "apprentissage, lien_officiel, type, type_libelle, domaine) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (f"psup:9{i:02d}", "psup", str(i), "BTS SIO", None, f"Lycee {i % 4}", None, 0, None,
                     "bts", "BTS (brevet de technicien superieur)", "informatique"))
    ids = [f"psup:9{i:02d}" for i in range(20)]
    assert _formes(_bloc(con, ids)) == [("parcoursup", "tableau", True)]
    assert _formes(_bloc(con, ids[:19])) == [("parcoursup", "tableau", False)]


def test_g10_sabotage_forme_ignoree_fait_rougir(monkeypatch, con):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "forme_ignoree")
    assert sum(_formes(_bloc(con, ids)) != attendu for ids, attendu in CAS) >= 3


# ─────────────────────────── chiffres d'un bloc (contrat 2.4) ───────────────────────────

def test_chiffres_session_recente_portee_nationale_exclue_liste_a_3(monkeypatch, con):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    from tests.api.scenarios_forme import v
    vals = [v("psup:101", "taux_acces@2024", 40, "pct", "parcoursup_2025", "Taux d'acces"),
            v("psup:101", "taux_acces@2025", 49, "pct", "parcoursup_2025", "Taux d'acces"),
            v("psup:101", "places@2025", 52, "places", "parcoursup_2025", "Places"),
            v("psup:101", "places@2025", 53, "places", "page_publique_parcoursup", "Places"),
            v("psup:101", "candidats_ont_postule@2025", 976, "effectif", "page_publique_parcoursup", "Candidats"),
            v("psup:101", "repartition_admis_bac_general@2025", 40, "pct", "page_publique_parcoursup", "Bac general"),
            {**v("psup:101", "passage_pass_las_ensemble_national", 30, "pct", "sies", "Passage"), "portee": "nationale"},
            v("psup:101", "part_femmes@2025", 20, "pct", "parcoursup_2025", "Part de filles")]
    liste = forme.formations({"designees": ["psup:101", "psup:102"], "valeurs_designees": vals}, con)
    c = liste["blocs"][0]["formations"][0]["chiffres"]
    assert [(x["champ"], x["valeur"]) for x in c] == [("taux_acces", 49), ("places", 53), ("candidats_ont_postule", 976)]
    fiche = forme.formations({"designees": ["psup:101"], "valeurs_designees": vals}, con)
    champs = [x["champ"] for x in fiche["blocs"][0]["formations"][0]["chiffres"]]
    assert "part_femmes" in champs and "passage_pass_las_ensemble_national" not in champs
    assert fiche["blocs"][0]["formations"][0]["chiffres"][1]["source"]["url"].endswith("g_ta_cod=101")
