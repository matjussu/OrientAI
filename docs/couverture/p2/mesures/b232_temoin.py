"""B232, train P2 : témoin « chaque métier nommé dans une réponse de la recette P1 après un appel de metiers sur une
licence reste atteignable en un appel ». Hors ligne (unshare -rn), lecture seule.

    python docs/couverture/p2/mesures/b232_temoin.py <base.sqlite> <sortie.json>

Couples (licence demandée, métier nommé) tirés des traces de la recette P1 (results/multiversion/2026-10-28_recette_v2r/,
champ `metiers_nommes` des tours qui ont appelé metiers avec une mention de licence), jamais tapés ; gardés : ceux dont
le métier est dans la sortie complète d'avant B232 (levier `metiers_non_regroupes`). Pour chacun : présent dans la sortie
bornée (sans `famille`), et présent dans la sortie de sa famille (un appel avec `famille`).
"""
import glob
import json
import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))


def args(a):
    g = a.get("arguments")
    if isinstance(g, str):
        try:
            g = json.loads(g)
        except ValueError:
            g = {}
    return g or {}


def couples() -> list[tuple[str, str]]:
    out = set()

    def voir(t):
        if not isinstance(t, dict):
            return
        lic = [args(a)["mention"] for a in t.get("outils", []) if isinstance(a, dict) and a.get("nom") == "metiers"
               and str(args(a).get("mention", "")).lower().startswith("licence")]
        out.update((m, n) for n in t.get("metiers_nommes") or [] for m in lic)
    dossier = RACINE / "results/multiversion/2026-10-28_recette_v2r"
    for f in glob.glob(str(dossier / "v2r__*.jsonl")):
        for ligne in open(f, encoding="utf-8"):
            voir(json.loads(ligne).get("trace"))
    for f in glob.glob(str(dossier / "reponses_recette_*_v2r.json")):
        for c in json.load(open(f, encoding="utf-8"))["conversations"]:
            for t in c["tours"]:
                voir(t)
    return sorted(out)


def main(base: str, sortie: str) -> int:
    from src.eval.couverture.acces import outils_servis
    from src.v2 import metiers as mt
    from src.v2.pipeline import EtatConversation
    o = outils_servis(base, True)
    jouer = lambda **a: o.executer("metiers", a, EtatConversation())  # noqa: E731
    lignes, cache = [], {}
    for mention, nom in couples():
        if mention not in cache:
            os.environ["ORIENTIA_SABOTAGE_V2"] = "metiers_non_regroupes"
            avant = jouer(mention=mention).texte
            del os.environ["ORIENTIA_SABOTAGE_V2"]
            cache[mention] = (avant, jouer(mention=mention).texte)
        avant, borne = cache[mention]
        if nom not in avant:
            continue
        noeud = o.base.con.execute("SELECT noeud_id FROM noeud WHERE type_noeud = 'metier' AND libelle = ?", (nom,)).fetchone()
        fam = mt.famille_de(o.base.con, noeud[0]) if noeud else None
        r = jouer(mention=mention, famille=fam) if fam else None
        lignes.append({"mention": mention, "metier": nom, "famille": fam, "dans_la_sortie_bornee": nom in borne,
                       "dans_sa_famille": bool(r and nom in r.texte)})
    if not lignes:
        raise ValueError("aucun couple : le témoin porterait sur zéro métier")
    resume = {"couples": len(lignes), "dans_la_sortie_bornee": sum(x["dans_la_sortie_bornee"] for x in lignes),
              "atteignables_en_un_appel": sum(x["dans_la_sortie_bornee"] or x["dans_sa_famille"] for x in lignes),
              "longueurs": {m: {"avant": len(a), "apres": len(b)} for m, (a, b) in sorted(cache.items())}}
    Path(sortie).write_text(json.dumps({**resume, "detail": lignes}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in resume.items() if k != "longueurs"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
