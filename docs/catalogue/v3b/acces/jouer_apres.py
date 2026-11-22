"""V3b, C5 : test d'accès « après » hors ligne sur la base de travail (couche 1, nœuds de concours), outils de la version
servie avec C3. Trois jeux : la spécification de la conception (`spec_couche1.json`, 18 cas et 5 cas des blocs D4,
harnais `acces.jouer`), les 15 cas des noms de métier (`acces_noms.CAS`) et les 16 cas des concours
(`cas_concours.json`). Verdict des deux derniers : VERT si l'identifiant visé est dans la sortie.

    unshare -rn .venv/bin/python docs/catalogue/v3b/acces/jouer_apres.py <base.sqlite> <dossier de sortie>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(DEPOT))
sys.path.insert(0, str(Path(__file__).parent))


def main() -> None:
    base, sortie = sys.argv[1], Path(sys.argv[2])
    sortie.mkdir(parents=True, exist_ok=True)
    from src.eval.couverture import acces
    from src.v2.pipeline import EtatConversation
    acces.jouer(str(Path(__file__).with_name("spec_couche1.json")), base, str(sortie / "acces_apres.json"))
    import acces_noms
    o = acces.outils_servis(base)
    cas = [(v, f, n, a) for v, l in acces_noms.CAS.items() for f, n, a in l]
    cas += [(c["vise"], c["formulation"], c["outil"], c["arguments"])
            for c in json.loads(Path(__file__).with_name("cas_concours.json").read_text(encoding="utf-8"))["cas"]]
    out = []
    for vise, formulation, outil, args in cas:
        try:
            t, err = o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation()).texte, None
        except Exception as e:  # noqa: BLE001
            t, err = "", f"{type(e).__name__}: {e}"
        out.append({"vise": vise, "formulation": formulation, "outil": outil, "arguments": args, "erreur": err,
                    "verdict": "VERT" if vise in t else "ROUGE", "texte": t[:2000]})
    (sortie / "acces_apres_cas.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    spec = json.loads(Path(__file__).with_name("spec_couche1.json").read_text(encoding="utf-8"))
    res = json.loads((sortie / "acces_apres.json").read_text(encoding="utf-8"))
    lignes = ["| Jeu | Type | Formulation | Outil | Verdict |", "|---|---|---|---|---|"]
    for x in res["cas"]:
        lignes.append(f"| conception | {x['type']} | {x['formulation']} | {x['outil']} | {acces.verdict(x, spec)} |")
    for x in out:
        jeu = "concours" if x["vise"].startswith("concours:") else "noms"
        lignes.append(f"| {jeu} | {x['vise']} | {x['formulation']} | {x['outil']} | {x['verdict']} |")
    (sortie / "TABLEAU.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    vs = [acces.verdict(x, spec) for x in res["cas"]] + [x["verdict"] for x in out]
    print(json.dumps({"cas": len(vs), "verts": sum(v.startswith("VERT") or v.startswith("ACCEPT") for v in vs),
                      "rouges": sum(v.startswith("ROUGE") for v in vs)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
