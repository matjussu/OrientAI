"""Test à sec de jouer.py : aucun réseau, aucune clé. `/health` est servi par un `httpx.MockTransport`, le flux par une
fonction qui rejoue des événements. Sortie 1 si un scénario rougit.

    python tester_a_sec.py                                              # tout vert
    ORIENTIA_SABOTAGE_TEMOINS=garde_inerte python tester_a_sec.py       # doit rougir : garde
    ORIENTIA_SABOTAGE_TEMOINS=health_ignoree python tester_a_sec.py     # doit rougir : ecart-health
    ORIENTIA_SABOTAGE_TEMOINS=absence_ignoree python tester_a_sec.py    # doit rougir : absence
    ORIENTIA_SABOTAGE_TEMOINS=attendus_ignores python tester_a_sec.py   # doit rougir : nominal, faux-voisin
"""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
from pathlib import Path

import httpx

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("jouer", ICI / "jouer.py")
jouer = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(jouer)
A = jouer.ATTENDUS
BONS = {0: A["orthophonie_montpellier"][:1], 1: A["ergotherapie_lyon"][:1], 2: A["soins_infirmiers_lille"][:1], 3: []}


def _client(v2):
    return httpx.Client(transport=httpx.MockTransport(lambda req: httpx.Response(200, json={"v2": v2})))


def _flux(couts, ids=None, textes=None):
    appels = []

    def flux(client, url, cle, question, cid, history):
        i = len(appels)
        appels.append((question, cid))
        ev = [{"type": "formations", "blocs": [{"formations": [{"id": x} for x in (ids or BONS).get(i, [])]}]},
              {"type": "token", "content": (textes or {}).get(i, "Voici les formations.\n\nSources :\n- Parcoursup")}]
        if couts[i] is not None:
            ev.append({"type": "done", "cout_usd": couts[i]})
        return {"statut": 200, "evenements": ev, "latence_s": 0.01}
    flux.appels = appels
    return flux


def _jouer(v2, flux):
    with tempfile.TemporaryDirectory() as d:
        chemin = Path(d) / "r.json"
        code = jouer.main(client=_client(v2), flux=flux, cle="factice", sortie_chemin=chemin)
        return code, json.loads(chemin.read_text(encoding="utf-8"))


def scenarios():
    bon, out = dict(jouer.ATTENDU), {}
    code, r = _jouer(bon, _flux([0.04] * 4))
    out["nominal"] = (code == 0 and [t["verdict"] for t in r["tours"]] == ["VERT"] * 4, "4 tours VERT")
    code, r = _jouer(bon, _flux([0.08, 0.08, 0.08, 0.08]))
    out["garde"] = (len(r["tours"]) == 2 and "garde" in r.get("arret", ""), "0,16 + 0,146 > 0,30 : arrêt avant le 3e")
    code, r = _jouer({**bon, "src_v2_sha": "3a3fc50237e5"}, _flux([0.04] * 4))
    out["ecart-health"] = (code == 1 and not r["tours"], "ancienne empreinte : aucun tour")
    nie = "Je n'ai pas trouvé d'école d'orthophonie dans ma base à moins de 150 km de Montpellier."
    code, r = _jouer(bon, _flux([0.04] * 4, ids={0: []}, textes={0: nie}))
    out["absence"] = (code == 1 and r["tours"][0]["verdict"] == "ROUGE", "la forme de V-SAN-06.0 rougit")
    code, r = _jouer(bon, _flux([0.04] * 4, ids={**BONS, 3: A["faux_voisins_prevention"][:1]}))
    out["faux-voisin"] = (code == 1 and r["tours"][3]["verdict"] == "ROUGE", "un CCO désigné sous « prévention » rougit")
    code, r = _jouer(bon, _flux([0.04] * 4, ids={**BONS, 1: []}))
    out["non-concluant"] = (code == 0 and r["tours"][1]["verdict"] == "NON CONCLUANT", "rien d'attendu, rien de nié")
    code, r = _jouer(bon, _flux([None, 0.04, 0.04, 0.04]))
    out["sans-done"] = (r["tours"][0]["verdict"] == "ROUGE" and r["cout_total_usd"] >= jouer.MARGE_USD,
                        "un tour sans done compte la marge et rougit")
    return out


if __name__ == "__main__":
    res = scenarios()
    for k, (ok, quoi) in res.items():
        print(("VERT  " if ok else "ROUGE ") + f"{k} : {quoi}")
    sys.exit(0 if all(ok for ok, _ in res.values()) else 1)
