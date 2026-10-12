"""Test à sec de jouer.py : aucun réseau, aucune clé. `/health` est servi par un `httpx.MockTransport`, le flux par une
fonction qui rejoue des événements `etape` et `done`. Chaque scénario dit ce qu'il attend ; sortie 1 si un seul rougit.

    python results/demo/2026-10-12-pass-las-prod-temoins/tester_a_sec.py
    ORIENTIA_SABOTAGE_TEMOINS=garde_inerte python .../tester_a_sec.py     # doit rougir : garde, sans-done
    ORIENTIA_SABOTAGE_TEMOINS=health_ignoree python .../tester_a_sec.py   # doit rougir : ecart-health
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


def _client(v2: dict) -> httpx.Client:
    def repondre(req: httpx.Request) -> httpx.Response:
        assert req.url.path == "/health", req.url
        return httpx.Response(200, json={"v2": v2})
    return httpx.Client(transport=httpx.MockTransport(repondre))


def _flux(couts: list, outils: dict | None = None):
    """couts[i] : coût du i-ème tour ; None = tour sans `done` (erreur)."""
    appels = []

    def flux(client, url, cle, question, cid, history):
        i = len(appels)
        appels.append(question)
        ev = [{"type": "etape", "n": 1, "outil": o, "texte": ""} for o in (outils or {}).get(i, ["metiers"])]
        if couts[i] is None:
            ev.append({"type": "error", "code": "V2_ERREUR"})
        else:
            ev += [{"type": "sources", "sources": []}, {"type": "token", "texte": "x"},
                   {"type": "done", "cout_usd": couts[i]}]
        return {"statut": 200, "evenements": ev, "latence_s": 0.01}
    flux.appels = appels
    return flux


def _jouer(v2: dict, flux) -> tuple[int, dict]:
    with tempfile.TemporaryDirectory() as d:
        chemin = Path(d) / "reponses.json"
        code = jouer.main(client=_client(v2), flux=flux, cle="factice", sortie_chemin=chemin)
        return code, json.loads(chemin.read_text(encoding="utf-8"))


def scenarios() -> dict[str, tuple[bool, str]]:
    bon = dict(jouer.ATTENDU)
    out = {}

    f = _flux([0.035, 0.05, 0.10, 0.06], {1: ["lire_fiche"]})
    code, s = _jouer(bon, f)
    out["conforme"] = (code == 0 and len(s["tours"]) == 4 and "arret" not in s
                       and f.appels == [q for _, q in jouer.TEMOINS] and abs(s["cout_total_usd"] - 0.245) < 1e-9
                       and "mesure" not in s["tours"][1], f"code {code}, {len(s['tours'])} tours, {s.get('arret')}")

    # 0,30 + 0,1706 > 0,40 : arrêt avant le 4e, après 3 tours joués (0,20 + 0,1706 = 0,3706 passe)
    f = _flux([0.10, 0.10, 0.10, 0.10])
    code, s = _jouer(bon, f)
    out["garde"] = (len(f.appels) == 3 and "places-lille" in s.get("arret", "") and s["cout_total_usd"] <= 0.40,
                    f"{len(f.appels)} tours, total {s['cout_total_usd']}, arret {s.get('arret')}")

    # tour sans done : compté 0,1706. Après 3 tours 0,1706 + 0,05 + 0,05 = 0,2706, + 0,1706 = 0,4412 > 0,40 : arrêt
    # avant le 4e. Compté 0, le total serait 0,10 et les 4 tours passeraient : l'attente distingue les deux.
    f = _flux([None, 0.05, 0.05, 0.05])
    code, s = _jouer(bon, f)
    out["sans-done"] = (len(f.appels) == 3 and s["tours"][0]["cout_usd"] is None
                        and abs(s["cout_total_usd"] - 0.2706) < 1e-9 and "places-lille" in s.get("arret", ""),
                        f"{len(f.appels)} tours, total {s['cout_total_usd']}, arret {s.get('arret')}")

    f = _flux([0.01] * 4)
    code, s = _jouer({**bon, "src_v2_sha": "edd5e5192553"}, f)
    out["ecart-health"] = (code == 1 and f.appels == [] and "src_v2_sha" in s.get("arret", ""),
                           f"code {code}, {len(f.appels)} tours, arret {s.get('arret')}")

    f = _flux([0.01] * 4, {1: ["chercher_formations"]})
    code, s = _jouer(bon, f)
    out["temoin2-non-mesure"] = (s["tours"][1].get("mesure", "").startswith("NON MESURÉ"), str(s["tours"][1].get("mesure")))

    out["attendu-non-vide"] = (len(jouer.ATTENDU) >= 9 and jouer.ATTENDU.get("base_sha_fichier") == "3b0cd297de49",
                               f"{len(jouer.ATTENDU)} clés")
    return out


if __name__ == "__main__":
    res = scenarios()
    for nom, (ok, detail) in res.items():
        print(f"{'VERT ' if ok else 'ROUGE'} {nom} : {detail}")
    sys.exit(0 if all(ok for ok, _ in res.values()) else 1)
