"""Trace des appels d'outils d'un tour (B844, ordre 2026-12-03-0949, `src/api/trace_outils.py`).

Garanties, chacune avec son levier (règle 9) et un test qui rougit quand on le pose :
- T1 : chaque appel d'outil du tour a son entrée, dans l'ordre, avec les identifiants que l'outil a rendus
  (`ORIENTIA_SABOTAGE_PROD` = `trace_outils_absente`, `trace_outils_id_faux`) ;
- T2 : rien de ce que l'élève a écrit n'entre dans la trace : texte libre en empreinte, lieux comptés, profil réduit aux
  noms de champs, messages d'erreur réduits à un booléen ; un champ du catalogue non classé fait rougir T2a ;
- T3 : ce que l'élève reçoit ne dépend pas de la trace : même flux, octet pour octet, trace écrite ou non.
Aucun appel d'API, aucune base : les sorties d'outils sont des doublures.
"""
from __future__ import annotations

import json
import logging
import re
import time
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from src.api import server, trace_outils as to
from src.api import v2 as sv2
from src.v2.outils import catalogue
from tests.api.test_v2_route import poster, service

CID = "0b6f4c1e-5d2a-4e7b-9f3c-2a1d8e6b7c90"
QUESTION_ELEVE = "je suis à Roubaix et je veux faire de l'info près de chez ma tante"


@pytest.fixture(autouse=True)
def propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)


def outil(nom, arguments, ids=(), texte="résultat de l'outil", erreur=None, **kw):
    return {"nom": nom, "arguments": arguments, "execute": True, "ids_rendus": list(ids), "valeurs": [], "meta": {},
            "texte": texte, "erreur": erreur, "secondes": 0.05, **kw}


TRACE = {"outils": [
    outil("mettre_a_jour_profil", {"commune": "Roubaix", "moyenne": 13.5, "projet": "devenir développeur", "voeux": []},
          texte="profil mis à jour"),
    outil("chercher_formations", {"types": ["but"], "filieres": ["informatique"],
                                  "pres_de": {"commune": "Roubaix", "rayon_km": 30}, "communes": ["Lille", "Roubaix"],
                                  "tri": {"champ": "taux_acces", "sens": "desc"}, "limite": 20},
          ids=["psup:5001", "psup:5002", "psup:5003"], texte="3 BUT trouvés"),
    outil("trouver_formation", {"texte": QUESTION_ELEVE, "commune": "Roubaix"}, ids=["psup:5002"]),
    outil("lire_fiche", {"ids": ["psup:5002", "psup:5003"], "detail": True}, ids=["psup:5002", "psup:5003"],
          texte="fiche longue"),
    outil("chercher_connaissance", {"question": QUESTION_ELEVE}, texte="sections"),
    outil("suites", {"id": "Licence d'info de ma cousine"}, erreur="Identifiant inconnu : Licence d'info de ma cousine"),
    {"nom": "chercher_formations", "arguments": '{"types": ["bts"]', "execute": False, "erreur": "plafond"},
    outil("lire_fiche", {"ids": ["psup:5001"], "detail": True}, ids=["psup:5001"], par_le_code=True),
]}


def lignes(caplog) -> list[dict]:
    return [json.loads(r.getMessage()) for r in caplog.records if r.getMessage().startswith("{")]


def journaliser(caplog, r, **kw) -> tuple[dict, dict | None]:
    """(ligne du tour, ligne de la trace ou None)."""
    caplog.clear()
    with caplog.at_level(logging.INFO, logger="orientia.api.v2"):
        sv2._journal("rid", CID, time.perf_counter(), r=r, **kw)
    ls = lignes(caplog)
    tour = [l for l in ls if l.get("route") == "/v2/answer/stream"]
    trace = [l for l in ls if l.get("trace") == "outils"]
    assert len(tour) == 1 and len(trace) <= 1
    return tour[0], (trace[0] if trace else None)


def ecarts(ligne_trace: dict | None, trace: dict) -> list[str]:
    """Ce que la ligne de trace dit, contre ce que le pipeline a fait (`trace["outils"]`)."""
    if ligne_trace is None or ligne_trace.get("outils_detail") is None:
        return ["trace absente"]
    d = ligne_trace["outils_detail"]
    if len(d) != len(trace["outils"]):
        return [f"{len(d)} entrées pour {len(trace['outils'])} appels"]
    e = []
    for i, (a, o) in enumerate(zip(d, trace["outils"])):
        if a["nom"] != o["nom"]:
            e.append(f"appel {i} : {a['nom']} au lieu de {o['nom']}")
        if a["ids"] != list(o.get("ids_rendus") or []) or a["n_ids"] != len(o.get("ids_rendus") or []):
            e.append(f"appel {i} : ids {a['ids']} au lieu de {o.get('ids_rendus')}")
        attendu = to.empreinte(o["texte"]) if isinstance(o.get("texte"), str) else None
        if a["sortie"] != attendu:
            e.append(f"appel {i} : empreinte de sortie fausse")
    return e


def tour_r(trace=TRACE) -> dict:
    return {"reponse": "R.", "sources": [], "trace": json.loads(json.dumps(trace))}


# ─────────────────────────── T1 : chaque appel, dans l'ordre, avec ses identifiants ───────────────────────────


def test_t1_une_entree_par_appel_dans_l_ordre(caplog):
    tour, ligne = journaliser(caplog, tour_r())
    assert ecarts(ligne, TRACE) == []
    assert [a["nom"] for a in ligne["outils_detail"]] == [o["nom"] for o in TRACE["outils"]]
    assert ligne["request_id"] == tour["request_id"] and ligne["conversation"] == tour["conversation"]
    refuse, office = ligne["outils_detail"][6], ligne["outils_detail"][7]
    assert refuse["execute"] is False and refuse["erreur"] == "plafond" and refuse["ids"] == []
    assert office["par_le_code"] is True
    # La ligne du tour garde sa forme d'avant : la trace n'y entre pas.
    assert "outils_detail" not in tour and "liste_depart" not in tour


@pytest.mark.parametrize("levier", ["trace_outils_absente", "trace_outils_id_faux"])
def test_t1_falsification(caplog, monkeypatch, levier):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", levier)
    _, ligne = journaliser(caplog, tour_r())
    assert ecarts(ligne, TRACE) != []


def test_tour_sans_trace_ni_memoire_n_ecrit_pas_de_seconde_ligne(caplog):
    tour, ligne = journaliser(caplog, None, erreur="ORIENTIA_TIMEOUT")
    assert ligne is None and tour["erreur"] == "ORIENTIA_TIMEOUT"


def test_ma_liste_au_debut_du_tour_identifiants_seuls(caplog):
    tm = SimpleNamespace(liste=["psup:5001", "mm:1801081AVB4N"], liste_ajouts=["psup:5003"])
    _, ligne = journaliser(caplog, tour_r(), tour_memoire=tm)
    assert ligne["liste_depart"] == ["psup:5001", "mm:1801081AVB4N"]
    _, ligne = journaliser(caplog, tour_r())
    assert ligne["liste_depart"] is None


def test_bornes(caplog):
    beaucoup = {"outils": [outil("chercher_formations", {"limite": 50}, ids=[f"psup:{i}" for i in range(70)])] * 35}
    d = to.appels_outils(beaucoup)
    assert len(d) == to.APPELS_MAX + 1 and d[-1] == {"tronque": 35 - to.APPELS_MAX}
    assert len(d[0]["ids"]) == to.IDS_MAX and d[0]["n_ids"] == 70


# ─────────────────────────── T2 : rien de ce que l'élève a écrit ───────────────────────────


def _champs(schema: dict) -> set[str]:
    out = set()
    for defs in (schema.get("$defs") or {}).values():
        out |= _champs(defs)
    for nom, s in (schema.get("properties") or {}).items():
        out.add(nom)
    return out


def test_t2a_tout_champ_du_catalogue_est_classe():
    """Le catalogue servi (mémoire, liste, licence pro, L4) : un champ neuf doit recevoir sa classe avant d'être servi,
    sinon sa valeur partirait en empreinte sans que personne l'ait décidé."""
    cat = catalogue(True, True, True, True, metiers_v06=True, lot_v2=True, eco=True, compact=True, l4=True,
                    memoire=True, ma_liste=True, licence_pro=True)
    hors_profil = set()
    for o in cat:
        if o["function"]["name"] not in to.PROFIL:
            hors_profil |= _champs(o["function"]["parameters"])
    assert len(cat) == 12 and hors_profil, "catalogue vide : la garde ne prouverait rien"
    assert sorted(hors_profil - set(to.CLASSES)) == []


def test_t2_ni_texte_libre_ni_lieu_ni_profil(caplog):
    _, ligne = journaliser(caplog, tour_r())
    brut = json.dumps(ligne, ensure_ascii=False)
    for interdit in ("Roubaix", "Lille", "tante", "cousine", "développeur", "13.5", "Identifiant inconnu", "résultat de l'outil",
                     "fiche longue", "3 BUT"):
        assert interdit not in brut, interdit
    d = ligne["outils_detail"]
    assert d[0]["args"] == {"champs": ["commune", "moyenne", "projet"]}
    assert d[1]["args"]["pres_de"] == {"commune": {"n": 1}, "rayon_km": 30}
    assert d[1]["args"]["communes"] == {"n": 2}
    assert d[1]["args"]["filieres"] == ["informatique"] and d[1]["args"]["tri"] == {"champ": "taux_acces", "sens": "desc"}
    assert d[2]["args"]["texte"] == {"empreinte": to.empreinte(QUESTION_ELEVE), "car": len(QUESTION_ELEVE)}
    assert d[4]["args"]["question"]["empreinte"] == to.empreinte(QUESTION_ELEVE)
    assert d[5]["args"]["id"]["car"] == len("Licence d'info de ma cousine") and d[5]["erreur"] is True
    assert set(d[6]["args"]) == {"illisible"}


def test_t2_falsification_un_lieu_garde_en_clair(monkeypatch, caplog):
    """Témoin de T2 : si un lieu passait en `garde`, la commune de l'élève entrerait dans le journal."""
    monkeypatch.setitem(to.CLASSES, "commune", "garde")
    _, ligne = journaliser(caplog, tour_r())
    assert "Roubaix" in json.dumps(ligne, ensure_ascii=False)


def test_un_terme_trop_long_passe_en_empreinte():
    long = "informatique " * 10
    assert to.arguments("chercher_formations", {"intitule_contient": long})["intitule_contient"] == \
        {"empreinte": to.empreinte(long), "car": len(long)}


# ─────────────────────────── T3 : ce que l'élève reçoit ne dépend pas de la trace ───────────────────────────


def _flux(monkeypatch, sabotage: str | None, reponse="Voici trois BUT d'informatique près de Lille.") -> tuple[str, list[dict]]:
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", sabotage)
    else:
        monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    monkeypatch.delenv("ORIENTIA_API_KEY", raising=False)
    server._rate_buckets.clear()
    s, _ = service({"reponse": reponse,
                    "trace": {"outils": json.loads(json.dumps(TRACE["outils"]))}})
    monkeypatch.setattr(server, "_v2", s)
    journal = []
    poigne = logging.getLogger("orientia.api.v2")
    h = logging.Handler()
    h.emit = lambda rec: journal.append(rec.getMessage())
    poigne.addHandler(h)
    ancien = poigne.level
    poigne.setLevel(logging.INFO)
    try:
        corps = poster(TestClient(server.app)).text
    finally:
        poigne.removeHandler(h)
        poigne.setLevel(ancien)
    # Champs propres à chaque requête (identifiants tirés au hasard, durée) : ramenés à une constante avant comparaison.
    for cle in ("request_id", "tour_id"):
        corps = re.sub(rf'"{cle}": ?"[^"]+"', f'"{cle}": "_"', corps)
    return re.sub(r'"latency_ms": ?[0-9.]+', '"latency_ms": 0', corps), \
        [json.loads(m) for m in journal if m.startswith("{")]


def test_t3_meme_flux_avec_et_sans_trace(monkeypatch):
    avec, j_avec = _flux(monkeypatch, None)
    sans, j_sans = _flux(monkeypatch, "trace_outils_absente")
    # Le levier a agi : la trace est écrite dans un cas et pas dans l'autre.
    assert [l for l in j_avec if l.get("trace") == "outils"] and not [l for l in j_sans if l.get("trace") == "outils"]
    assert '"type": "done"' in avec or '"type":"done"' in avec
    assert avec == sans


def test_t3_temoin_la_comparaison_voit_un_ecart(monkeypatch):
    """Témoin de T3 : la normalisation ne masque pas un changement de ce que l'élève reçoit."""
    avec, _ = _flux(monkeypatch, None)
    autre, _ = _flux(monkeypatch, None, reponse="Voici trois BUT d'informatique près de Lens.")
    assert avec != autre


# ─────────────────────────── lecteur hors moteur ───────────────────────────


def _lecteur():
    import importlib.util
    from pathlib import Path
    chemin = Path(__file__).resolve().parents[2] / "scripts/lire_trace_outils.py"
    spec = importlib.util.spec_from_file_location("lire_trace_outils", chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_lecteur_relit_un_tour_depuis_un_export(caplog, tmp_path):
    tm = SimpleNamespace(liste=["psup:5001"])
    tour, ligne = journaliser(caplog, tour_r(), tour_memoire=tm)
    ancien, _ = journaliser(caplog, None, erreur="ORIENTIA_TIMEOUT")
    ancien["request_id"] = "ancien"
    export = tmp_path / "journal.txt"
    export.write_text("\n".join(["2026-12-03T09:00:00Z [inf] " + json.dumps(tour, ensure_ascii=False),
                                 "ligne qui n'est pas du JSON",
                                 json.dumps({"message": json.dumps(ligne, ensure_ascii=False)}),
                                 json.dumps(ancien)]) + "\n", encoding="utf-8")
    lt = _lecteur()
    ts = lt.tours(str(export))
    assert [t["request_id"] for t in ts] == ["rid", "ancien"]
    assert ts[0]["trace"]["outils_detail"] == ligne["outils_detail"] and ts[0]["tour"]["outils"] == len(TRACE["outils"])
    texte = lt.afficher(ts[0])
    assert "Ma liste au début du tour : psup:5001" in texte
    assert "3 ids : psup:5001, psup:5002, psup:5003" in texte and "[refusé]" in texte and "[par le code]" in texte
    assert "(pas de trace des outils pour ce tour)" in lt.afficher(ts[1])
    assert lt.main([str(export), "--request-id", "absent"]) == 1
