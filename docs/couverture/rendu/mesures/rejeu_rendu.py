"""Lot rendu propre, phase 2 : rejeu à l'octet du rendu sur les archives, code de `main` contre code corrigé.

Pour chaque tour v2 archivé avec son texte d'avant rendu (`reponse_brute`, ou `reponse_citee` de la trace), dédoublonné
comme `mesure_rendu.py` : l'état de la conversation est reconstruit en rejouant les outils archivés des tours 1 à ce
tour (`docs/metiers/mesures/rejeu_banc_0710.py`, `chercher_connaissance` relu dans son texte archivé), puis le texte
passe par `Pipeline._fin` de la v2i : citations rendues, ligne Onisep, fusion des sources, désignation. C'est la chaîne
servie, appelée telle quelle. Le script n'importe que `src` : lancé avec `PYTHONPATH=<arbre>`, il rejoue le code de
cet arbre (témoin : `src_v2_sha` de l'arbre chargé, écrit dans la sortie).

    METIERS_BASE=<base 9b47dad5f5e5> PYTHONPATH=<arbre> unshare -rn python rejeu_rendu.py --sortie <json>

Les entrées sont identiques d'un arbre à l'autre (mêmes archives, même base, même reconstruction) : une différence de
sortie est un effet du code. `compare_rejeu.py` lit deux sorties et vérifie la portée.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archives  # noqa: E402


def src_v2_sha(racine: Path) -> str:
    paquet = hashlib.sha256()
    for p in sorted((racine / "src/v2").glob("*")):
        if p.is_file() and p.suffix in (".py", ".json"):
            paquet.update(p.name.encode() + p.read_bytes())
    return paquet.hexdigest()[:12]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
    import src
    from src.v2.pipeline import EtatConversation
    arbre = Path(src.__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("rejeu_0710", arbre / "docs/metiers/mesures/rejeu_banc_0710.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    r = m.Rejeu()
    tours, vus = [], set()
    for t in archives.tours():
        cle = (t["version"], t["question"], t["rang"], t["rendu"])
        if (t["version"] or "").startswith("v2") and cle not in vus:
            vus.add(cle)
            tours.append(t)
    par_conv: dict = {}
    for t in tours:
        par_conv.setdefault((t["fichier"], t["conversation"]), []).append(t)
    sortie, echecs = {}, 0
    for (fichier, conv), ts in par_conv.items():
        ts.sort(key=lambda x: x["rang"])
        etat = EtatConversation()
        for t in ts:
            etat.messages_eleve.append(t["question"])
            for o in t["outils"]:
                if o["execute"] and o["nom"]:
                    try:
                        r.executer({**o, "arguments": o["arguments"] if isinstance(o["arguments"], dict) else {}}, etat)
                    except Exception:  # noqa: BLE001 - compté ; l'état reste le même pour les deux arbres
                        echecs += 1
            for i in t.get("ids_rendus_conversation") or []:
                if i not in etat.ids_rendus:
                    etat.ids_rendus.append(i)
            brute = t["brute"] if t["brute"] is not None else (t["brouillons"][-1] if t["brouillons"] else None)
            if brute is None:
                continue
            trace = {"outils": [{"nom": o["nom"], "texte": o["texte"], "execute": o["execute"], "erreur": o["erreur"]}
                                for o in t["outils"]], "latence_s": {}, "brouillons": list(t["brouillons"])}
            try:
                res = r.p._fin(t["question"], brute, etat, trace, time.time())
                rendu = res["reponse"]
            except Exception as e:  # noqa: BLE001
                rendu = f"ERREUR {type(e).__name__}: {e}"[:300]
            sortie[f"{fichier}|{conv}|{t['rang']}"] = rendu
    out = {"src_v2_sha": src_v2_sha(arbre), "arbre": str(arbre), "sabotage": os.environ.get("ORIENTIA_SABOTAGE_V2"),
           "tours": len(sortie), "echecs_outils_relus": echecs + len(r.echecs), "rendus": sortie}
    Path(a.sortie).write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rendus"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
