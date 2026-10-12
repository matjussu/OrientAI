"""Test à sec de jouer.py : aucun réseau, aucune clé. `/health` est servi par un `httpx.MockTransport`, le flux par une
fonction qui rejoue des événements. Sortie 1 si un scénario rougit.

    python tester_a_sec.py                                          # tout vert
    ORIENTIA_SABOTAGE_TEMOINS=garde_inerte python tester_a_sec.py   # doit rougir : garde
    ORIENTIA_SABOTAGE_TEMOINS=health_ignoree python tester_a_sec.py # doit rougir : ecart-health
    ORIENTIA_SABOTAGE_TEMOINS=defaut_ignore python tester_a_sec.py  # doit rougir : trou, sources-doublees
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
PROPRE = "Le BTS CIEL mène à l'emploi.\n\nSources :\n- InserJeunes"


def _client(v2):
    return httpx.Client(transport=httpx.MockTransport(lambda req: httpx.Response(200, json={"v2": v2})))


def _flux(couts, textes=None):
    appels = []

    def flux(client, url, cle, question, cid, history):
        i = len(appels)
        appels.append((question, cid, len(history)))
        ev = [{"type": "token", "content": (textes or {}).get(i, PROPRE)}]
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
    f = _flux([0.05, 0.06, 0.04])
    code, r = _jouer(bon, f)
    out["nominal"] = (code == 0 and len(r["tours"]) == 3 and f.appels[0][1] == f.appels[1][1]
                      and f.appels[1][2] == 2 and f.appels[2][1] != f.appels[0][1], "3 tours, M3 en une conversation")
    code, r = _jouer(bon, _flux([0.10, 0.10, 0.10]))
    out["garde"] = (len(r["tours"]) == 2 and "garde" in r.get("arret", ""), "0,20 + 0,099 > 0,25 : arrêt avant R1")
    code, r = _jouer({**bon, "src_v2_sha": "395490e8e6d1"}, _flux([0.05] * 3))
    out["ecart-health"] = (code == 1 and not r["tours"], "ancienne empreinte : aucun tour")
    code, r = _jouer(bon, _flux([0.05] * 3, {2: "La MPSI du lycée du Parc, c'est. Une prépa."}))
    out["trou"] = (code == 1 and r["tours"][2]["verdict"] == "ROUGE", "« c'est. » rougit")
    code, r = _jouer(bon, _flux([0.05] * 3, {1: PROPRE + "\n\nSources :\n- Onisep"}))
    out["sources-doublees"] = (code == 1 and r["tours"][1]["verdict"] == "ROUGE", "deux blocs Sources rougissent")
    code, r = _jouer(bon, _flux([None, 0.05, 0.05]))
    out["sans-done"] = (r["tours"][0]["verdict"] == "ROUGE" and r["cout_total_usd"] >= jouer.MARGE_USD,
                        "un tour sans done compte la marge et rougit")
    return out


if __name__ == "__main__":
    res = scenarios()
    for k, (ok, quoi) in res.items():
        print(("VERT  " if ok else "ROUGE ") + f"{k} : {quoi}")
    sys.exit(0 if all(ok for ok, _ in res.values()) else 1)
