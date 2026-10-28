"""Comptage de l'éclaireur v2q contre v2p (REGLE.md, sections 3 et 4), écrit AVANT tout appel payant.

Lit `v2p__vertical.jsonl` et `v2q__vertical.jsonl` de ce dossier (sorties du lanceur multiversion) et `budget.json`,
écrit `eclaireur.json`. Aucun appel de modèle.

    .venv/bin/python results/multiversion/2026-10-27_eclaireur_v2q/compter_eclaireur.py   (depuis la racine du dépôt)
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
CERVEAU_SCALEWAY = "glm-5.3"
CERVEAU_MISTRAL = "zai-glm-5-3"
GARANTIES = ("garantie_adosses", "garantie_citations", "garantie_metiers", "garantie_suites")


def lire(version: str, dossier: Path = ICI) -> list[dict]:
    p = dossier / f"{version}__vertical.jsonl"
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def cerveau(r: dict) -> list[dict]:
    """Appels au cerveau aboutis, dans l'ordre : Scaleway, et Mistral quand il a servi le secours."""
    return [a for a in r.get("appels") or [] if a.get("modele") in (CERVEAU_SCALEWAY, CERVEAU_MISTRAL)]


def recherches(r: dict) -> int:
    return sum(1 for o in (r.get("trace") or {}).get("outils", []) if o.get("execute") and o["nom"] != "mettre_a_jour_profil")


def panne_b153(r: dict) -> bool:
    """Avenant 13601 : un appel refusé par Scaleway, rejoué chez Mistral avec « none », que Mistral refuse (400). Vu par
    un appel coupé dont le motif porte un 400, ou par un tour en erreur qui le porte."""
    coupes = (r.get("trace") or {}).get("appels_coupes") or []
    return any("400" in (c.get("motif") or "") for c in coupes) or "400" in (r.get("error") or "")


def servi_par_mistral(r: dict) -> bool:
    return any(a.get("modele") == CERVEAU_MISTRAL for a in r.get("appels") or [])


def _q(v: list[float], f: float):
    v = sorted(v)
    return v[min(len(v) - 1, int(f * len(v)))] if v else None


def _med(v):
    v = [x for x in v if x is not None]
    return round(st.median(v), 2) if v else None


def par_version(rs: list[dict]) -> dict:
    ok = [r for r in rs if not r.get("error")]
    tr = lambda r: r.get("trace") or {}  # noqa: E731
    premiers = [cerveau(r)[0] for r in ok if cerveau(r)]
    return {
        "tours": len(rs), "erreurs": [r["id"] for r in rs if r.get("error")],
        "pannes_b153": [r["id"] for r in rs if panne_b153(r)],
        "servis_en_partie_par_mistral": [r["id"] for r in rs if servi_par_mistral(r)],
        "latence_mediane_s": _med([r["latency_s"] for r in ok]), "latence_p90_s": _q([r["latency_s"] for r in ok], .9),
        "premier_appel_s_mediane": _med([a.get("secondes") for a in premiers]),
        "premier_appel_raisonnement": [a.get("raisonnement") for a in premiers],
        "effort_premier_appel": sorted({str(tr(r).get("effort_premier_appel")) for r in ok}),
        "appels_par_tour_mediane": _med([len(cerveau(r)) for r in ok]),
        "appels_total": sum(len(cerveau(r)) for r in ok),
        "recherches_par_tour_mediane": _med([recherches(r) for r in ok]),
        "sans_recherche": [r["id"] for r in ok if recherches(r) == 0],
        "echeances": [r["id"] for r in ok if tr(r).get("echeance")],
        "secours": {r["id"]: tr(r).get("secours") for r in ok if tr(r).get("secours")},
        "garanties_rouges": {r["id"]: [g for g in GARANTIES if tr(r).get(g) is False] for r in ok
                             if any(tr(r).get(g) is False for g in GARANTIES)},
        "cout_facture_usd": round(sum(r.get("cout_facture_usd") or 0 for r in rs), 6),
        "cout_facture_inconnu": [r["id"] for r in rs if r.get("cout_facture_usd") is None],
        "cout_par_tour_mediane": _med([r.get("cout_facture_usd") for r in rs]),
        "cout_par_tour_max": max((r.get("cout_facture_usd") or 0 for r in rs), default=None),
    }


def apparier(q: list[dict], p: list[dict]) -> dict:
    """Paires complètes : même question, aucun des deux tours en erreur ni touché par B153 (comptés à part)."""
    vp = {r["id"]: r for r in p}
    paires = [(r, vp[r["id"]]) for r in q if r["id"] in vp and not r.get("error") and not vp[r["id"]].get("error")
              and not panne_b153(r) and not panne_b153(vp[r["id"]])]
    if not paires:
        return {"paires": 0}
    ecarts = [a["latency_s"] - b["latency_s"] for a, b in paires]
    prem = [cerveau(a)[0].get("secondes") - cerveau(b)[0].get("secondes") for a, b in paires
            if cerveau(a) and cerveau(b) and cerveau(a)[0].get("secondes") is not None
            and cerveau(b)[0].get("secondes") is not None]
    return {
        "paires": len(paires), "ids": [a["id"] for a, _ in paires],
        "ecart_latence_s": {"mediane": _med(ecarts), "p10": _q(ecarts, .1), "p90": _q(ecarts, .9),
                            "par_question": {a["id"]: round(a["latency_s"] - b["latency_s"], 1) for a, b in paires}},
        "ecart_premier_appel_s": {"mediane": _med(prem), "p10": _q(prem, .1), "p90": _q(prem, .9)},
        "ecart_appels_par_tour": {a["id"]: len(cerveau(a)) - len(cerveau(b)) for a, b in paires
                                  if len(cerveau(a)) != len(cerveau(b))},
        "sans_recherche_v2q_seule": [a["id"] for a, b in paires if recherches(a) == 0 and recherches(b) > 0],
        "moins_de_recherches_v2q": {a["id"]: (recherches(a), recherches(b)) for a, b in paires
                                    if recherches(a) < recherches(b)},
        "ecart_cout_usd": {"v2q": round(sum(a.get("cout_facture_usd") or 0 for a, _ in paires), 6),
                           "v2p": round(sum(b.get("cout_facture_usd") or 0 for _, b in paires), 6)},
    }


def main(dossier: Path = ICI) -> dict:
    q, p = lire("v2q", dossier), lire("v2p", dossier)
    budget = json.loads((dossier / "budget.json").read_text(encoding="utf-8")) if (dossier / "budget.json").exists() else {}
    out = {"v2q": par_version(q), "v2p": par_version(p), "apparie": apparier(q, p),
           "budget_registre_usd": budget.get("depense_usd"),
           "recompte_usd": round(sum(r.get("cout_facture_usd") or 0 for r in q + p), 6)}
    (dossier / "eclaireur.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1]) if len(sys.argv) > 1 else ICI), ensure_ascii=False, indent=1))
