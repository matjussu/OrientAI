"""Banc commun de la v2u (REGLE.md de ce dossier) : vitesse et coût durs (V1 à V4, section 3) et attribution tour par
tour des écarts aux mécanismes de la v2u (section 4). Aucun appel d'API, aucun modèle.

Entrées (dossier du banc) : `v2u__vertical.jsonl` (B), `v2t__vertical.jsonl` (A), et, s'il existe, `judge/verdicts.jsonl`
(erreurs de fait et note « références » du juge, même passe pour A et B).
- V1 : médiane du temps normalisé de B au moins 5 s sous celle de A ; V2 : p90 de B au plus celui de A ; V3 : échéances
  simulées à 120 s de B au plus celles de A (`src/eval/multiversion/temps_normalise.py`, `resume`) ; V4 : coût médian
  par tour (`cout_usd`) de B au plus A.
- Attribution, relevé qui ne change pas le verdict : mécanismes actifs de chaque tour de B (`mecanismes` de
  `../2026-10-30_eclaireur_l3/lire_eclaireur.py`) ; écarts B moins A du tour ; bruit du jour = médiane des écarts absolus
  de temps normalisé sur les tours de B sans mécanisme marqué ; par mécanisme, les tours où il est SEUL actif donnent
  l'attribution directe, les tours à plusieurs mécanismes sont publiés à part (« partagés »), jamais répartis ; un effet
  de temps n'est dit « au-delà du bruit » que si la médiane des écarts sur les tours où le mécanisme est seul dépasse le
  bruit ; chaque erreur de fait de B que A ne fait pas est listée avec ses mécanismes, pour relecture à la main.

Usage (racine du worktree) :
    .venv/bin/python -I results/multiversion/2026-10-30_banc_commun_v2u/attribuer.py [--dossier D] [--versions B A]
    .venv/bin/python -I results/multiversion/2026-10-30_banc_commun_v2u/attribuer.py temoins
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import statistics
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
from src.eval.multiversion.temps_normalise import resume, temps_normalise  # noqa: E402

V1_MARGE_S = 5.0


def _module(nom: str, chemin: Path):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    sys.modules[nom] = m
    spec.loader.exec_module(m)
    return m


l3 = _module("lire_eclaireur_l3", ICI.parent / "2026-10-30_eclaireur_l3/lire_eclaireur.py")


def _med(x: list[float]) -> float | None:
    return round(statistics.median(x), 2) if x else None


def vitesse(a: list[dict], b: list[dict]) -> dict:
    ra, rb = resume(a), resume(b)
    ca = [x.get("cout_usd") or 0.0 for x in a]
    cb = [x.get("cout_usd") or 0.0 for x in b]
    v = {"V1_mediane": rb["mediane_s"] <= ra["mediane_s"] - V1_MARGE_S, "V2_p90": rb["p90_s"] <= ra["p90_s"],
         "V3_echeances": rb["echeances_simulees"] <= ra["echeances_simulees"],
         "V4_cout_median": statistics.median(cb) <= statistics.median(ca)}
    return {"A": ra, "B": rb, "cout_median_usd": {"A": round(statistics.median(ca), 4), "B": round(statistics.median(cb), 4)},
            "verdicts": v, "tenus": all(v.values())}


def paires(a: list[dict], b: list[dict]) -> list[tuple[dict, dict]]:
    pa = {(x["id"], x["turn"]): x for x in a}
    pb = {(x["id"], x["turn"]): x for x in b}
    if set(pa) != set(pb) or not pa:
        raise ValueError(f"tours de A ({len(pa)}) et de B ({len(pb)}) différents : aucune attribution sur des jeux inégaux")
    return [(pa[k], pb[k]) for k in sorted(pa)]


def ecarts(xa: dict, xb: dict, juge: dict) -> dict:
    k = (xb["id"], xb["turn"])
    ja, jb = juge.get(("A",) + k), juge.get(("B",) + k)
    return {"tour": f"{k[0]}.{k[1]}", "mecanismes": l3.mecanismes(xb),
            "dT": round(temps_normalise(xb)["s"] - temps_normalise(xa)["s"], 2),
            "dCout": round((xb.get("cout_usd") or 0.0) - (xa.get("cout_usd") or 0.0), 4),
            "dRaisonnement": l3.raisonnement_recherche(xb) - l3.raisonnement_recherche(xa),
            "dOutilsRates": l3.outils_rates(xb) - l3.outils_rates(xa),
            "erreur_B": bool(jb and jb["erreur_factuelle"]), "erreur_A": bool(ja and ja["erreur_factuelle"]),
            "dReferences": (jb["references"] - ja["references"]) if ja and jb else None}


def attribuer(a: list[dict], b: list[dict], juge: dict | None = None) -> dict:
    juge = juge or {}
    lignes = [ecarts(xa, xb, juge) for xa, xb in paires(a, b)]
    sans = [abs(e["dT"]) for e in lignes if not e["mecanismes"]]
    bruit = _med(sans)
    noms = sorted({m for e in lignes for m in e["mecanismes"]})
    par = {}
    for m in noms:
        actifs = [e for e in lignes if m in e["mecanismes"]]
        seuls = [e for e in actifs if e["mecanismes"] == [m]]
        med_seul = _med([e["dT"] for e in seuls])
        par[m] = {"tours_actifs": len(actifs), "tours_seul": len(seuls), "dT_mediane_seul": med_seul,
                  "dT_mediane_actifs": _med([e["dT"] for e in actifs]),
                  "dCout_somme_seul": round(sum(e["dCout"] for e in seuls), 4),
                  "dRaisonnement_somme_seul": sum(e["dRaisonnement"] for e in seuls),
                  "erreurs_propres_B": [e["tour"] for e in actifs if e["erreur_B"] and not e["erreur_A"]],
                  "effet_temps": ("non tranché : aucun tour sans mécanisme pour mesurer le bruit" if bruit is None
                                  else "aucun tour où il est seul" if med_seul is None
                                  else "au-delà du bruit" if abs(med_seul) > bruit else "dans le bruit")}
    return {"tours": len(lignes), "bruit_du_jour_s": bruit, "tours_sans_mecanisme": len(sans), "par_mecanisme": par,
            "partages": [e["tour"] for e in lignes if len(e["mecanismes"]) > 1],
            "erreurs_propres_B": [{"tour": e["tour"], "mecanismes": e["mecanismes"]} for e in lignes
                                  if e["erreur_B"] and not e["erreur_A"]],
            "par_tour": lignes}


def lire_juge(dossier: Path, versions: tuple[str, str]) -> dict:
    p = dossier / "judge/verdicts.jsonl"
    if not p.exists():
        return {}
    cote = {versions[0]: "B", versions[1]: "A"}
    return {(cote[x["version"]], x["id"], x["turn"]): x for x in map(json.loads, p.open(encoding="utf-8"))
            if x.get("banc") == "vertical" and x["version"] in cote}


def main(dossier: Path, versions: tuple[str, str]) -> dict:
    lire = lambda v: [json.loads(l) for l in (dossier / f"{v}__vertical.jsonl").open(encoding="utf-8") if l.strip()]  # noqa: E731
    b, a = lire(versions[0]), lire(versions[1])
    out = {"versions": {"B": versions[0], "A": versions[1]}, "vitesse": vitesse(a, b),
           "attribution": attribuer(a, b, lire_juge(dossier, versions))}
    (ICI / f"attribution_{dossier.name}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                           encoding="utf-8")
    return out


def _tour(conv: str, turn: int, sortie: int, cout: float = 0.1, trace: dict | None = None) -> dict:
    """Un tour fabriqué : 2 appels au cerveau (outils puis réponse), `sortie` jetons chacun, 0,5 s de filtre."""
    t = {"latence_s": {"filtre": 0.5}, "outils": [], "appels_modele": [{"finish_reason": "tool_calls"},
                                                                         {"finish_reason": "stop"}], **(trace or {})}
    ap = [{"modele": "glm-5.3", "type": "complete", "sortie": sortie, "raisonnement": sortie // 2}] * 2
    return {"id": conv, "turn": turn, "trace": t, "appels": ap, "cout_usd": cout}


def temoins() -> None:
    a = [_tour(f"C{i}", 0, 3000) for i in range(10)]
    # B : 4 tours sans mécanisme (bruit), 3 tours M1 seul, 2 tours M1 + M4 (partagés), 1 tour L3b seul sans gain.
    b = [_tour(f"C{i}", 0, 3000 + (150 if i % 2 else -150)) for i in range(4)]
    b += [_tour(f"C{i}", 0, 1500, trace={"sante_d_office": ["s"]}) for i in range(4, 7)]
    b += [_tour(f"C{i}", 0, 1500, trace={"sante_d_office": ["s"], "outils": [{"meta": {"a_la_demande": 1}}]})
          for i in range(7, 9)]
    b += [_tour("C9", 0, 3000, trace={"profil_par_le_code": {"statut": "lyceen"}})]
    r = attribuer(a, b, {("B", "C5", 0): {"erreur_factuelle": True, "references": 2},
                         ("A", "C5", 0): {"erreur_factuelle": False, "references": 3}})
    assert r["bruit_du_jour_s"] == 2.0, r["bruit_du_jour_s"]                       # 150 jetons / 150 par s, x 2 appels
    assert r["par_mecanisme"]["M1"]["tours_seul"] == 3 and r["par_mecanisme"]["M1"]["effet_temps"] == "au-delà du bruit"
    assert r["par_mecanisme"]["L3b"]["effet_temps"] == "dans le bruit"
    assert r["par_mecanisme"]["M4"]["tours_seul"] == 0 and r["par_mecanisme"]["M4"]["effet_temps"] == "aucun tour où il est seul"
    assert r["partages"] == ["C7.0", "C8.0"]                                         # jamais répartis
    assert r["erreurs_propres_B"] == [{"tour": "C5.0", "mecanismes": ["M1"]}]
    assert r["par_mecanisme"]["M1"]["erreurs_propres_B"] == ["C5.0"]
    tous = [_tour(f"C{i}", 0, 1500, trace={"sante_d_office": ["s"]}) for i in range(10)]
    assert attribuer(a, tous)["par_mecanisme"]["M1"]["effet_temps"].startswith("non tranché")
    try:
        attribuer(a, b[:9])
        raise AssertionError("jeux inégaux acceptés")
    except ValueError:
        pass
    # V1 à V4 : chacun rougit sur son cas.
    rapide = [_tour(f"C{i}", 0, 1500) for i in range(10)]
    assert all(vitesse(a, rapide)["verdicts"].values())
    assert not vitesse(a, [_tour(f"C{i}", 0, 2800) for i in range(10)])["verdicts"]["V1_mediane"]      # -2,7 s : < 5 s
    queue = rapide[:8] + [_tour("C8", 0, 9000), _tour("C9", 0, 9000)]
    assert not vitesse(a, queue)["verdicts"]["V2_p90"]
    lents = rapide[:7] + [_tour(f"C{i}", 0, 9500) for i in range(7, 10)]                # 3 tours au-delà de 120 s
    assert not vitesse(a, lents)["verdicts"]["V3_echeances"]
    assert not vitesse(a, [_tour(f"C{i}", 0, 1500, cout=0.2) for i in range(10)])["verdicts"]["V4_cout_median"]
    print("témoins verts : V1 à V4, le bruit, l'attribution directe, les partagés et les erreurs propres rougissent ou "
          "se lisent chacun sur leur cas")


if __name__ == "__main__":
    if sys.argv[1:2] == ["temoins"]:
        temoins()
    else:
        ap = argparse.ArgumentParser()
        ap.add_argument("--dossier", default=str(ICI))
        ap.add_argument("--versions", nargs=2, default=("v2u", "v2t"), metavar=("B", "A"))
        x = ap.parse_args()
        r = main(Path(x.dossier), tuple(x.versions))
        print(json.dumps({"vitesse": r["vitesse"]["verdicts"], "bruit": r["attribution"]["bruit_du_jour_s"],
                          "par_mecanisme": {k: v["effet_temps"] for k, v in r["attribution"]["par_mecanisme"].items()}},
                         ensure_ascii=False, indent=1))
