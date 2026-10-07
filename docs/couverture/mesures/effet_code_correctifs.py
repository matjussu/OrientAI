"""Rejeu : METIERS_BASE=<base> PYTHONPATH=. unshare -rn python docs/couverture/mesures/effet_code_correctifs.py <sortie.json>
lancé depuis la racine de chaque arbre (git archive du commit) ; diff des deux JSON (revérification du 07/10 soir).
Effet du CODE seul (même base) sur les sorties d'outil et le rendu des réponses archivées.
Lancé depuis la racine d'un arbre (cwd), PYTHONPATH=. ; écrit un JSON {clé: texte}.
Archives : bancs et rebancs v0.6 du 06/10 (maths), témoins prod du 07/10, rebanc couverture du 07/10."""
import json, sys, glob
from pathlib import Path
sys.path.insert(0, "."); sys.path.insert(0, "docs/metiers/mesures")
import rejeu_banc_0710 as rb
from src.v2 import verificateur as vf
from src.v2.pipeline import EtatConversation

ARCH = sorted(glob.glob("results/demo/2026-10-06-metiers-v06/reponses_*banc_v2i_passe*.json")) + \
    ["results/demo/2026-10-07-metiers-v06-prod-temoins/reponses.json"] + \
    sorted(glob.glob("results/demo/2026-10-07-couverture-rebanc/reponses_rebanc_v2i_passe*.json"))
r = rb.Rejeu()
out, n = {}, {"conversations": 0, "appels": 0, "rendus": 0}
for a in ARCH:
    d = json.loads(Path(a).read_text(encoding="utf-8"))
    convs = d["conversations"] if isinstance(d, dict) and "conversations" in d else d
    for c in convs:
        if not isinstance(c, dict) or "tours" not in c:
            continue
        n["conversations"] += 1
        etat = EtatConversation()
        for ti, t in enumerate(c["tours"], 1):
            for oi, o in enumerate(t.get("outils") or []):
                if not o.get("execute", True):
                    continue
                res = r.executer(o, etat)
                if o["nom"] not in rb.RELUS:
                    n["appels"] += 1
                    out[f"{Path(a).parent.name}/{Path(a).name} {c['id']} T{ti} O{oi} {o['nom']} {json.dumps(o.get('arguments'), ensure_ascii=False)}"] = res.texte
            if t.get("reponse_brute"):
                n["rendus"] += 1
                out[f"{Path(a).parent.name}/{Path(a).name} {c['id']} T{ti} RENDU"] = vf.rendre_citations_v06(
                    t["reponse_brute"], etat.sections, r.outils.corpus.sources, etat.metiers_enregistrements,
                    t.get("question", ""))[0]
print(n, "échecs:", len(r.echecs), r.echecs[:5], file=sys.stderr)
Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
