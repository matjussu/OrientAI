"""B685 (25/11, phrase de Matteo, plafond 0,10 USD) : copie adaptée de temoins_prod_cerveau.py du 24/11.
Témoins réels en PROD de l'inversion du cerveau (#351, ordre 2026-11-24-0720 ; PROCEDURE-cerveau-mistral.md, section 4).
ÉCRIT le 24/11, NON joué : sur la phrase de Matteo seulement, après le déploiement. Hors du dépôt, pour que main reste
à l'octet la tête testée (0b4a17aa) ; recopié dans le rapport de témoins après la mise en prod.

Différence avec `results/demo/2026-10-20-eclaireur-scaleway/temoins_prod.py` : son `verdict(ev, "mistral")` exige
`fournisseurs_cerveau` NUL (client Mistral seul, d'avant #351) et rougirait à tort ici. Ici :
- `/health` : `ecarts_sante(v2, "mistral")` du lanceur d'origine, PLUS secours Scaleway déclaré (`secours.fournisseur`
  scaleway, `silence_s` 15) et `silence_s` nul pour l'actif ;
- par tour : VERT si chaque appel au cerveau est servi par Mistral sans échec ; ORANGE si Scaleway a servi un secours (la
  prod répond, mais le principal a refusé : à lire avant de conclure) ; ROUGE sinon (pas de done, liste absente, un appel
  ni Mistral ni Scaleway, garanties, version).
Trois questions neutres, une conversation chacune, arrêt au premier rouge, plafond 0,30 USD au tarif plein (majorant).

    cd ~/projets/OrientIA-wt-vitesse2 && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \
        .venv/bin/python ~/projets/_orientai-ref/cerveau-mistral-2026-11-24/temoins_prod_cerveau.py <dossier>/tours.json
"""
from __future__ import annotations

import json
import os
import sys
import time
import uuid
from pathlib import Path

RACINE = Path(os.environ.get("ORIENTIA_DEPOT", Path.home() / "projets/OrientIA-wt-vitesse2"))
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "results/demo/2026-10-20-eclaireur-scaleway"))

PLAFOND_USD = 0.10      # phrase de Matteo du 25/11
MAJORANT_USD = 0.06     # le tour licence_droit a coûté 0,026 le 24/11       # réserve avant chaque tour, tarif plein (cout_usd du done)
VERSION = "v2w"
TOURS = [
    ("bts_info", "Je suis en terminale STI2D, c'est quoi la différence entre un BTS SIO et un BUT informatique ?"),
    ("licence_droit", "Est-ce que la licence de droit à Lyon 3 est sélective ?"),
    ("sans_recherche", "Comment tu fonctionnes, d'où viennent tes chiffres ?"),
]


def ecarts_cerveau_inverse(v2: dict | None) -> list[str]:
    from temoins_prod import ecarts_sante
    e = ecarts_sante(v2, "mistral")
    c = (v2 or {}).get("cerveau") or {}
    s = c.get("secours") or {}
    if s.get("fournisseur") != "scaleway" or s.get("silence_s") != 15.0:
        e.append(f"secours déclaré {s!r}, attendu scaleway avec silence_s 15")
    if c.get("silence_s") != 15.0:
        e.append(f"silence_s de l'actif {c.get('silence_s')!r}, attendu 15 (B685)")
    attendu = {"jetons_s": 20.0, "fenetre_s": 20.0, "caracteres_min": 1548,
               "reel": {"jetons_s": 10.0, "fenetre_s": 60.0, "caracteres_min": 2322}}
    if c.get("debit") != attendu:
        e.append(f"debit de l'actif {c.get('debit')!r}, attendu {attendu!r} (B685)")
    return e


def verdict_inverse(ev: list[dict]) -> tuple[str, list[str]]:
    fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
    if not fin:
        return "ROUGE", [f"tour sans done : {[e.get('type') for e in ev][-3:]}"]
    motifs = []
    if fin.get("secours") not in (None, "aucun"):
        motifs.append(f"secours de l'échéance : {fin.get('secours')}")
    if fin.get("version") != VERSION:
        motifs.append(f"version servie {fin.get('version')}")
    f = fin.get("fournisseurs_cerveau")
    if not f:
        return "ROUGE", motifs + [f"fournisseurs_cerveau {f!r} : le client à secours ne sert pas"]
    inconnus = [x for x in f if x.get("fournisseur") not in ("mistral", "scaleway")]
    if inconnus:
        return "ROUGE", motifs + [f"appels d'un fournisseur inattendu : {inconnus}"]
    if motifs:
        return "ROUGE", motifs
    if any(x.get("fournisseur") != "mistral" or x.get("echec") for x in f):
        return "ORANGE", [f"bascule : {[(x['fournisseur'], x.get('echec') or x.get('motif')) for x in f]}"]
    return "VERT", []


def main(sortie: Path, seulement: list[str] | None = None, deja_usd: float = 0.0) -> int:
    import httpx

    from scripts.prod.fumee_v2 import lire_flux
    from src.api.v2 import empreinte_conversation
    from temoins_prod import URL
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    out = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "plafond_usd": PLAFOND_USD, "tours": []}
    total, pire = deja_usd, "VERT"
    out["deja_usd"] = deja_usd
    with httpx.Client() as client:
        for nom, question in TOURS:
            if seulement and nom not in seulement:
                continue
            v2 = client.get(f"{URL}/health", timeout=30).json().get("v2")
            ecarts = ecarts_cerveau_inverse(v2)
            if ecarts or total + MAJORANT_USD > PLAFOND_USD:
                out["arret"] = f"arrêt avant « {nom} » : {ecarts}, total {total:.6f}"
                print(out["arret"]); pire = "ROUGE"; break
            cid = f"prod-b685-{nom}-{uuid.uuid4().hex[:8]}"
            res = lire_flux(client, URL, cle, question, cid, [])
            ev = res.get("evenements") or []
            fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
            cout = fin.get("cout_usd") if fin else MAJORANT_USD
            total += cout or 0.0
            v, motifs = verdict_inverse(ev)
            texte = "".join(e.get("content") or "" for e in ev if e.get("type") == "token")
            if not texte.strip():
                v, motifs = "ROUGE", motifs + ["réponse vide"]
            pire = max(pire, v, key=("VERT", "ORANGE", "ROUGE").index)
            out["tours"].append({"nom": nom, "question": question, "conversation": empreinte_conversation(cid),
                                 "statut": res.get("statut"), "latence_s": res.get("latence_s"), "cout_usd": cout,
                                 "verdict": v, "motifs": motifs, "fournisseurs_cerveau": fin.get("fournisseurs_cerveau"),
                                 "reponse": texte, "evenements": ev})
            print(f"{nom} : {res.get('statut')} {res.get('latence_s')} s {cout} USD {v} {motifs}")
            if v == "ROUGE":
                out["arret"] = f"arrêt au premier rouge, après « {nom} »"; print(out["arret"]); break
        out["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    apres = ecarts_cerveau_inverse(out["health_apres"])
    out.update(total_usd=round(total, 6), verdict=pire, ecarts_apres=apres)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"verdict {pire} ; total {total:.6f} USD ; health après : {apres or 'conforme'}")
    return 0 if pire == "VERT" and not apres else 1


if __name__ == "__main__":
    # usage : <sortie> [noms de tours...] ; TEMOINS_DEJA_USD = dépense d'un passage précédent, comptée dans le plafond
    sys.exit(main(Path(sys.argv[1]), sys.argv[2:] or None, float(os.environ.get("TEMOINS_DEJA_USD") or 0.0)))
