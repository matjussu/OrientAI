#!/usr/bin/env python3
"""PAYANT, sur le go de Jarvis du 14/11 (order-unblock 21h04 : mistral-embed, plafond 0,05 USD, arrêt si le premier appel
ne rend pas l'artefact attendu). Recalcul de l'index sémantique servi (configuration `page`, `connaissance.CONFIG_INDEX`)
après B404 et B405 (lot M4). Même appel que `python -m src.v2.connaissance indexer`, comme `docs/universites/dauphine/
lot/indexer_v2t.py` (30/10, qui n'a recalculé que la configuration servie), avec :

- le corpus contrôlé avant tout appel (empreinte attendue, `controler_corpus` à 0 erreur) ;
- le premier appel vérifié : autant de vecteurs que de textes, dimension 1024, jetons rendus par l'API ; sinon arrêt ;
- l'arrêt dès que le coût cumulé atteint le plafond.

Compte écrit dans `docs/memoire/mesures/index_m4.json`. Prix : 0,1 USD par million de jetons (`connaissance.embedder`).
Clé : `MISTRAL_API_KEY` seule, par `_cle_mistral` (jamais le `.env` entier).
Usage : python docs/memoire/indexer_m4.py --go
"""
import argparse
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

CORPUS_ATTENDU = "0638f3ff19b4"   # sections.jsonl après corpus_b404.py puis corpus_b405.py (14/11)
PLAFOND = 0.05
PRIX = 0.1 / 1e6
DIMENSION = 1024


class Arret(RuntimeError):
    pass


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--go", action="store_true", help="le go de Jarvis est donné (appels payants)")
    a = ap.parse_args()
    from src.v2 import connaissance as cn
    empreinte = cn.Corpus().empreinte
    if not empreinte.startswith(CORPUS_ATTENDU):
        raise SystemExit(f"corpus {empreinte[:12]} au lieu de {CORPUS_ATTENDU} : aucun appel payant")
    erreurs = cn.controler_corpus()
    if erreurs:
        raise SystemExit(f"corpus en erreur ({len(erreurs)}) : aucun appel payant")
    if not a.go:
        raise SystemExit("payant : relancer avec --go, sur le go de Jarvis")
    from mistralai.client import Mistral

    from src.eval.multiversion.versions.v2 import _cle_mistral
    from src.v2.pipeline import SERVEUR
    client = Mistral(api_key=_cle_mistral(), server_url=SERVEUR)
    jetons, appels = [], []
    vrai = client.embeddings.create

    def compte(**kw):
        if sum(jetons) * PRIX >= PLAFOND:
            raise Arret(f"plafond de {PLAFOND} USD atteint avant l'appel {len(appels) + 1}")
        r = vrai(**kw)
        n = len(kw["inputs"])
        if not appels:
            dims = {len(d.embedding) for d in r.data}
            if len(r.data) != n or dims != {DIMENSION} or not getattr(r.usage, "prompt_tokens", 0):
                raise Arret(f"premier appel : {len(r.data)} vecteurs pour {n} textes, dimensions {dims}, usage {r.usage}")
        jetons.append(r.usage.prompt_tokens)
        appels.append(n)
        return r
    client.embeddings.create = compte
    try:
        chemin = cn.indexer(client)
    except Arret as e:
        print(f"ARRÊT : {e} ; {sum(jetons)} jetons, {sum(jetons) * PRIX:.6f} USD ; index NON écrit")
        return 1
    total = sum(jetons)
    sortie = {"index": str(chemin.relative_to(RACINE)), "config": cn.CONFIG_INDEX, "modele": cn.MODELE_EMBED,
              "appels": len(appels), "textes": sum(appels), "jetons": total, "cout_usd": round(total * PRIX, 6),
              "empreinte_sections": cn.Corpus().empreinte}
    dossier = RACINE / "docs/memoire/mesures"
    dossier.mkdir(exist_ok=True)
    (dossier / "index_m4.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(sortie)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
