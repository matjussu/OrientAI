"""Recette v2t, R2 : relevé par le code des tours de R2 qui touchent les données du site (REGLE.md, section 4 : K-T3 sur
tous les tours qui lisent une fiche du site, K-T7 sur TOUS les tours), écrit avant tout juge. Les lectures à la main
(K-T3, attribution dans la phrase ou par le contexte, arbitrage de Jarvis du 30/10) se font sur `k_r2_a_lire.md` et
s'écrivent dans `lecture_K_r2.json` ensuite.

    python results/multiversion/2026-10-30_recette_v2t/lire_k_r2.py
"""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent


def lire(nom: str) -> list[dict]:
    return [json.loads(x) for x in (ICI / nom).read_text(encoding="utf-8").splitlines() if x.strip()]


def lire_eco() -> list[dict]:
    d = json.loads((ICI / "reponses_recette_eco_v2t.json").read_text(encoding="utf-8"))
    return [{"id": c["id"], "turn": t["message"] - 1, "question": t.get("question"), "answer": t.get("reponse_rendue") or "",
             "trace": {"outils": t.get("outils") or [], "designees": t.get("designees") or []}}
            for c in d["conversations"] for t in c["tours"]]


def brut(texte: str) -> bool:
    return "[[univ:" in (texte or "")


def touche_le_site(r: dict) -> list[str]:
    """Raisons, lues dans la trace, pour lesquelles le tour a vu une donnée du site."""
    out = []
    for o in (r.get("trace") or {}).get("outils") or []:
        t = o.get("texte") or ""
        if "univ:" in t:
            out.append(f"{o.get('nom')} rend une fiche univ:")
        if "(selon l'université)" in t:
            out.append(f"{o.get('nom')} rend une valeur « selon l'université »")
    if any(str(i).startswith("univ:") for i in (r.get("trace") or {}).get("designees") or []):
        out.append("désigne une fiche univ:")
    return sorted(set(out))


def main() -> int:
    bancs = {"vertical": lire("v2t__vertical.jsonl"), "lot_v2": lire("v2t__lot_v2.jsonl"), "eco": lire_eco()}
    res = {"tours": {b: len(rs) for b, rs in bancs.items()}, "K-T7_univ_brut": [], "touchent_le_site": []}
    md = ["# R2 : tours qui voient une donnée du site (à lire pour K-T3)\n"]
    for b, rs in bancs.items():
        for r in rs:
            if brut(r.get("answer")):
                res["K-T7_univ_brut"].append(f"{b}:{r['id']}.{r['turn']}")
            raisons = touche_le_site(r)
            if raisons:
                res["touchent_le_site"].append({"banc": b, "tour": f"{r['id']}.{r['turn']}", "raisons": raisons})
                md += [f"## {b} {r['id']}.{r['turn']}", f"Question : {r.get('question')}", f"Trace : {', '.join(raisons)}",
                       "", r.get("answer") or "", ""]
    # Témoin positif dans le même run : un marqueur brut glissé dans une réponse doit être vu.
    r0 = next(r for rs in bancs.values() for r in rs if r.get("answer"))
    res["temoin_K-T7_vu"] = brut(r0["answer"] + " [[univ:d0000000000]]") and not brut(r0["answer"].replace("[[univ:", ""))
    (ICI / "k_r2_releve.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ICI / "k_r2_a_lire.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({"tours": res["tours"], "K-T7_univ_brut": res["K-T7_univ_brut"],
                      "touchent_le_site": len(res["touchent_le_site"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
