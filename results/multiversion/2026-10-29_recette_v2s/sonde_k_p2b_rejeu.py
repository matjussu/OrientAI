"""K-P2b, comparaison v2s / v2r (demande de Jarvis, 29/10) : la v2r n'a pas B241, ses outils ne rendaient aucune borne
d'ensemble ; lue telle quelle, la sonde y trouverait 0 ensemble et donc 0 relevé (zéro non discriminant). Ici, les appels
`chercher_formations` et `lire_fiche` de CHAQUE tour sont rejoués hors ligne, mêmes arguments, avec le code actuel (B241)
sur la base que la version servait (v2r : base L3 53587eaf2615 ; v2s : base P2 a54f69f9a042) ; la fonction de relevé de
`controle_k_p2b.py` est appliquée, inchangée, à la réponse rendue. Même méthode des deux côtés : les comptes se comparent.
Bancs communs : vertical, lot v2, éco, neuves (le banc L4 n'existe pas en v2r). Aucun modèle, 0 USD.
"""
import importlib.util
import json
from pathlib import Path

from src.v2 import outils as o
from src.v2.pipeline import EtatConversation

ICI = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("k", ICI / "controle_k_p2b.py")
K = importlib.util.module_from_spec(_s)
import sys  # noqa: E402
_argv, sys.argv = sys.argv, ["x"]
_s.loader.exec_module(K)          # écrit controle_k_p2b.json à l'identique (même entrée) ; on n'en garde que les fonctions
sys.argv = _argv
REF = ICI.parent / "2026-10-28_recette_v2r"
BASES = {"v2r": "/home/matteo_linux/projets/.orientia-bases-ref/l3_v2r/base_etape_c.sqlite",
         "v2s": str(ICI.parents[2] / "data/processed/base_etape_c.sqlite")}


def tours(version):
    d = REF if version == "v2r" else ICI
    for nom in (f"reponses_recette_neuves_{version}.json", f"reponses_recette_eco_{version}.json",
                f"reponses_recette_eco_suite_{version}.json"):
        if (d / nom).exists():
            for c in json.loads((d / nom).read_text(encoding="utf-8"))["conversations"]:
                for t in c["tours"]:
                    yield nom.split("_")[2], c["id"], t["reponse_rendue"] or "", t["outils"] or []
    for b in ("vertical", "lot_v2"):
        for l in (d / f"{version}__{b}.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(l)
            if not r.get("error"):
                yield b, f"{r['id']}.{r['turn']}", r["answer"], (r.get("trace") or {}).get("outils") or []


def rejouer(x, outils):
    out = []
    for a in outils:
        if a.get("nom") not in ("chercher_formations", "lire_fiche"):
            continue
        try:
            r = x.executer(a["nom"], a.get("arguments"), EtatConversation())
        except Exception:      # un appel refusé à l'origine l'est encore : rien à lire
            continue
        out.append({"texte": r.texte, "valeurs": [v for v in (r.valeurs or [])]})
    return out


res = {}
for version in ("v2r", "v2s"):
    x = o.Outils(chemin_base=BASES[version], conversation=True, fil=True, l4=True)
    x.activer_metiers(v06=True)
    n = avec = 0
    rel = {}
    for banc, qid, ans, outils in tours(version):
        n += 1
        rj = rejouer(x, outils)
        avec += bool(K.ensembles(rj))
        r = K.releves(ans, rj)
        if r:
            rel[f"{banc}:{qid}"] = r
    res[version] = {"tours": n, "avec_ensemble": avec, "releves": len(rel),
                    "plus_etroites": sum(x["cas"] == "plus étroite que l'ensemble" for v in rel.values() for x in v),
                    "hors": sum(x["cas"] == "hors de l'enveloppe" for v in rel.values() for x in v), "detail": rel}
(ICI / "sonde_k_p2b_rejeu.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({v: {k: r[k] for k in ("tours", "avec_ensemble", "releves", "plus_etroites", "hors")} for v, r in res.items()},
                 ensure_ascii=False))
print("V-SAN-13.0 v2r :", res["v2r"]["detail"].get("vertical:V-SAN-13.0"))
