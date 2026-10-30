"""Recalcul de l'index sémantique du corpus après la fiche « Comment je fonctionne » au compte de la v2t (lot Dauphine, Matteo 13863 ; plafond 0,05 USD, Jarvis 30/10). Même appel que
`python -m src.v2.connaissance indexer` (configuration servie), avec le compte des jetons rendus par l'API écrit dans
`docs/universites/dauphine/lot/mesures/index_v2t.json`. Prix : 0,1 USD par million de jetons (`connaissance.embedder`).

    railway run -p <projet> -e production -s orientia-api python docs/universites/dauphine/lot/indexer_v2t.py
"""
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
from mistralai.client import Mistral  # noqa: E402

from src.eval.multiversion.versions.v2 import _cle_mistral  # noqa: E402
from src.v2 import connaissance as cn  # noqa: E402
from src.v2.pipeline import SERVEUR  # noqa: E402


CORPUS_ATTENDU = "feb4fb4806ed"   # sections.jsonl après recopier_compte_fiche_v2t.py (30/10) ; contrôlé avant tout appel


def main() -> int:
    empreinte = cn.Corpus().empreinte
    if not empreinte.startswith(CORPUS_ATTENDU):
        raise SystemExit(f"corpus {empreinte[:12]} au lieu de {CORPUS_ATTENDU} : aucun appel payant")
    client = Mistral(api_key=_cle_mistral(), server_url=SERVEUR)
    jetons, appels = [], []
    vrai = client.embeddings.create

    def compte(**kw):
        r = vrai(**kw)
        jetons.append(r.usage.prompt_tokens)
        appels.append(len(kw["inputs"]))
        return r
    client.embeddings.create = compte
    chemin = cn.indexer(client)
    total = sum(jetons)
    sortie = {"index": str(chemin.relative_to(RACINE)), "config": cn.CONFIG_INDEX, "modele": cn.MODELE_EMBED,
              "appels": len(appels), "textes": sum(appels), "jetons": total, "cout_usd": round(total / 1e6 * 0.1, 6),
              "empreinte_sections": cn.Corpus().empreinte}
    (RACINE / "docs/universites/dauphine/lot/mesures/index_v2t.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1),
                                                                     encoding="utf-8")
    print(sortie)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
