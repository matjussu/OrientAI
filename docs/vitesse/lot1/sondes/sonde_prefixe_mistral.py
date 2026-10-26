"""Suite de `sonde_repli_mistral.py` (même appel, même garde, plafond cumulé 0,25 USD avec la première sonde) : chez
Mistral, un message assistant final en mode préfixe (`"prefix": True`, la réponse continue ce texte) fait-il écrire le
modèle sans raisonner ? Deux appels : préfixe vide, puis les premiers mots de la réponse v2l de ce tour.

Usage : python docs/vitesse/lot1/sondes/sonde_prefixe_mistral.py --env ~/projets/OrientIA/.env --deja 0.115318
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import sonde_repli_mistral as s  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", required=True, type=Path)
    ap.add_argument("--deja", type=float, required=True, help="dépense de la première sonde")
    a = ap.parse_args()
    from mistralai.client import Mistral

    from src.eval.grille_d import texte_reponse
    from src.v2.pipeline import MODELE, SERVEUR, TEMPERATURE
    client = Mistral(api_key=s.cle(a.env.expanduser()), server_url=SERVEUR, timeout_ms=120_000)
    f = s.RACINE / "results/multiversion/2026-10-13_recette_v2l/v2l__vertical.jsonl"
    reponse = next(json.loads(x) for x in f.open() if '"id": "V-INF-07"' in x and '"turn": 0' in x)["answer"]
    debut = " ".join(reponse.split()[:5])
    cumul, lignes = a.deja, []
    for prefixe in ("", debut):
        if cumul + s.MARGE_APPEL > s.PLAFOND_USD:
            print(f"garde : {cumul:.4f} USD, arrêt"); break
        msgs = s.messages() + [{"role": "assistant", "content": prefixe, "prefix": True}]
        t0 = time.perf_counter()
        ligne = {"prefixe": prefixe, "max_tokens": 3000}
        try:
            r = client.chat.complete(model=MODELE, messages=msgs, temperature=TEMPERATURE, max_tokens=3000)
            texte, pensee = texte_reponse(r.choices[0].message)
            u = r.usage
            d = getattr(u, "completion_tokens_details", None)
            ligne.update({"secondes": round(time.perf_counter() - t0, 2), "fin": r.choices[0].finish_reason,
                          "entree": u.prompt_tokens, "sortie": u.completion_tokens,
                          "details_sortie": d.model_dump() if hasattr(d, "model_dump") else d,
                          "caracteres_texte": len(texte), "caracteres_raisonnement": pensee, "debut_texte": texte[:400]})
            cout = (u.prompt_tokens * s.PIN + u.completion_tokens * s.POUT) / 1e6
        except Exception as e:  # noqa: BLE001
            ligne.update({"secondes": round(time.perf_counter() - t0, 2), "erreur": f"{type(e).__name__}: {e}"[:400]})
            cout = 0.0
        cumul += cout
        ligne["cout_usd"], ligne["cumul_usd"] = round(cout, 6), round(cumul, 6)
        lignes.append(ligne)
        print(json.dumps(ligne, ensure_ascii=False), flush=True)
    (ICI / "prefixe_mistral.json").write_text(json.dumps({"date": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                                                          "appels": lignes, "cumul_usd": round(cumul, 6)},
                                                         ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
