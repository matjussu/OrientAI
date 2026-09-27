"""Gate G6 de l'étape 6 (CONTRAT-etape6, sections 6, 6 bis et 6 ter) : mesures de la recherche, hors ligne ou presque.

    python -m src.eval.multiversion.gate_g6 rappel --mode lexicale     # 0 appel : rappel à 4 (v1, v2, v3) et hors corpus
    python -m src.eval.multiversion.gate_g6 embeddings                 # PAYANT (feu vert de Jarvis) : index + questions
    python -m src.eval.multiversion.gate_g6 rappel --mode mixte        # 0 appel : seuil (règle 6 ter.2) puis rappel à 4

Rappel à 4 : part des 25 questions « corpus » et « statut » dont au moins une section attendue est dans les 4 rendues,
la question de l'élève (1er tour) servant de requête. Hors corpus : les 5 questions de cette famille doivent rendre
« rien trouvé ». Les sorties vont dans `docs/cerveau/etape6/mesures/`.

Budget des embeddings (condition de Jarvis, 27/09 02h13) : dans les 17,50 USD du tag, au registre hors tours de
`results/multiversion/2026-09-27_v2e6/budget.json` ; plafond propre 0,05 USD, estimé AVANT chaque lot (1 jeton pour 3
caractères) ; usage réel relevé par `ClientCompte`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from pathlib import Path

from src.v2 import connaissance as K

RACINE = Path(__file__).resolve().parents[3]
GATE = RACINE / "docs/cerveau/etape6/gate_g6/questions_g6.json"
GATE_SHA = "8fd481c6aeca221c38350c21969c7d35d0a4107433a8f0e46b1a829c5ada7bfc"   # gel du 27/09 (6 bis.3)
MESURES = RACINE / "docs/cerveau/etape6/mesures"
EMB_QUESTIONS = MESURES / "embeddings_questions_g6.npz"
TAG = "2026-09-27_v2e6"
PLAFOND_EMBED_USD = 0.05
PLAFOND_TAG_USD = 17.5
PRIX_EMBED = 0.1   # USD par million de jetons, docs.mistral.ai/models/mistral-embed-23-12 lu le 27/09 à 00h07 UTC


def charger_gate() -> list[dict]:
    octets = GATE.read_bytes()
    if hashlib.sha256(octets).hexdigest() != GATE_SHA:
        raise SystemExit("gate G6 modifié depuis son gel (6 bis.3)")
    return json.loads(octets)["questions"]


def _requetes(gate: list[dict]) -> tuple[list[dict], list[dict]]:
    avec = [q for q in gate if q["famille"] in ("corpus", "statut")]
    hors = [q for q in gate if q["famille"] == "hors_corpus"]
    return avec, hors


# ── variantes lexicales du 27/09 (6 ter.1), rejouées à l'identique ─────────────────────────────
def _termes_v1(question: str) -> list[str]:
    out = []
    for mot in K.normaliser(question).split():
        if mot in K._VIDES or len(mot) < 2:
            continue
        if len(mot) >= 5:
            mot = re.sub(r"[sx]$", "", mot)
            if len(mot) > 6:
                mot = mot[:-2]
        if mot not in out:
            out.append(mot)
    return out


def _lexicale_variante(c: K.Corpus, question: str, variante: str) -> list[str]:
    termes = _termes_v1(question) if variante == "v1" else K.termes_requete(question)
    ids = c._lexicale(termes, None)
    requis = min(2, len(termes)) if termes else 1
    titres = {s["id"]: K.normaliser(s["titre"]) for s in c.sections}
    out = []
    for i in ids:
        vus = [t for t in termes if K._contient(c._norm[i], t)]
        if len(vus) >= requis or (variante == "v3" and any(K._contient(titres[i], t) for t in vus)):
            out.append(i)
    return out[:K.MAX_SECTIONS]


def rappel_lexicale() -> dict:
    gate = charger_gate()
    c = K.Corpus()
    avec, hors = _requetes(gate)
    out = {"gate_sha": GATE_SHA, "corpus_sha": c.empreinte, "variantes": {}}
    for v in ("v1", "v2", "v3"):
        lignes = []
        for q in avec:
            rendues = _lexicale_variante(c, q["tours"][0], v)
            lignes.append({"id": q["id"], "rendues": rendues, "attendues": q["attendu"]["sections"],
                           "trouve": bool(set(rendues) & set(q["attendu"]["sections"]))})
        hc = [{"id": q["id"], "rendues": _lexicale_variante(c, q["tours"][0], v)} for q in hors]
        n = sum(x["trouve"] for x in lignes)
        out["variantes"][v] = {"rappel_4": f"{n}/{len(lignes)}", "part": round(n / len(lignes), 4),
                               "hors_corpus_rien": f"{sum(not x['rendues'] for x in hc)}/{len(hc)}",
                               "rates": [x["id"] for x in lignes if not x["trouve"]], "questions": lignes,
                               "hors_corpus": hc}
    # Témoin : la variante v2 est celle du module (`Corpus.chercher` en mode lexical) ; les deux doivent coïncider.
    for x in out["variantes"]["v2"]["questions"]:
        q = next(q for q in avec if q["id"] == x["id"])
        assert [s["id"] for s in c.chercher(q["tours"][0]).sections] == x["rendues"], x["id"]
    return out


# ── embeddings (payant) ────────────────────────────────────────────────────────────────────────
def embeddings(config: str = "section") -> dict:
    import numpy as np
    from mistralai.client import Mistral

    from src.eval.multiversion.comptage import ClientCompte
    from src.eval.multiversion.lanceur import RESULTATS, Budget
    from src.eval.multiversion.versions.v2 import _cle_mistral
    from src.v2.pipeline import SERVEUR

    gate = charger_gate()
    c = K.Corpus(config_index=config)
    budget = Budget(RESULTATS / TAG, plafonds={"mistral": PLAFOND_TAG_USD})
    client = ClientCompte(Mistral(api_key=_cle_mistral(), server_url=SERVEUR))
    faits = {}

    def lot(libelle: str, textes: list[str]):
        deja = sum(r.get("cout_usd", 0) for r in budget.etat["runs"] if str(r.get("hors_tours", "")).startswith("embed"))
        estime = sum(len(t) for t in textes) / 3 * PRIX_EMBED / 1e6
        if deja + estime > PLAFOND_EMBED_USD:
            raise SystemExit(f"arrêt : {deja:.4f} + {estime:.4f} USD estimés > plafond embeddings {PLAFOND_EMBED_USD}")
        releve = client.nouveau_releve()
        vecteurs = K.embedder(client, textes)
        cout = budget.ajouter_hors_tours(f"embed : {libelle}", releve.par_modele())
        faits[libelle] = {"textes": len(textes), "estime_usd": round(estime, 6), "cout_usd": round(cout, 6),
                          "usage": releve.par_modele()}
        return vecteurs

    p = c.dossier / K.INDEX_EMBED[config]
    if not p.exists():
        v = lot(f"index du corpus (306 sections, configuration {config})", [K.texte_indexe(c, s, config) for s in c.sections])
        np.savez(p, ids=np.array([s["id"] for s in c.sections]), vecteurs=np.array(v, dtype="float32"),
                 empreinte=np.array(c.empreinte), modele=np.array(K.MODELE_EMBED))
    avec, hors = _requetes(gate)
    qs = avec + hors + [q for q in gate if q["famille"] not in ("corpus", "statut", "hors_corpus")]
    if not EMB_QUESTIONS.exists():
        v = lot("questions du gate G6 (1er tour)", [q["tours"][0] for q in qs])
        np.savez(EMB_QUESTIONS, ids=np.array([q["id"] for q in qs]), vecteurs=np.array(v, dtype="float32"),
                 gate_sha=np.array(GATE_SHA), modele=np.array(K.MODELE_EMBED))
    return {"lots": faits, "depense_tag": budget.etat["depense_usd"]}


# ── rappel mixte ───────────────────────────────────────────────────────────────────────────────
def _vecteurs_questions() -> dict:
    import numpy as np
    z = np.load(EMB_QUESTIONS, allow_pickle=False)
    if str(z["gate_sha"]) != GATE_SHA:
        raise SystemExit("embeddings des questions d'un autre gate")
    return {str(i): v for i, v in zip(z["ids"], z["vecteurs"])}


def seuil_selon_la_regle(meilleurs_hors: list[float]) -> float:
    """6 ter.2 : plus petite valeur d'une grille de 0,005 strictement au-dessus du meilleur cosinus hors corpus."""
    m = max(meilleurs_hors)
    s = math.ceil(m / 0.005) * 0.005
    if s <= m:
        s += 0.005
    return round(s, 3)


def rappel_mixte(config: str = "section") -> dict:
    import numpy as np
    gate = charger_gate()
    c = K.Corpus(config_index=config)
    ids, m = c.index_semantique()
    vq = _vecteurs_questions()
    avec, hors = _requetes(gate)

    def meilleur(qid):
        v = vq[qid] / np.linalg.norm(vq[qid])
        return float((m @ v).max())

    meilleurs = {q["id"]: round(meilleur(q["id"]), 4) for q in hors}
    seuil = seuil_selon_la_regle(list(meilleurs.values()))
    ancien = K.SEUIL_COSINUS
    K.SEUIL_COSINUS = seuil
    try:
        lignes = []
        for q in avec:
            t = c.chercher(q["tours"][0], vecteur=vq[q["id"]])
            rendues = [s["id"] for s in t.sections]
            lignes.append({"id": q["id"], "rendues": rendues, "attendues": q["attendu"]["sections"],
                           "trouve": bool(set(rendues) & set(q["attendu"]["sections"])), "scores": t.scores,
                           "meilleur_cosinus": round(meilleur(q["id"]), 4)})
        hc = [{"id": q["id"], "rendues": [s["id"] for s in c.chercher(q["tours"][0], vecteur=vq[q["id"]]).sections],
               "meilleur_cosinus": meilleurs[q["id"]]} for q in hors]
    finally:
        K.SEUIL_COSINUS = ancien
    n = sum(x["trouve"] for x in lignes)
    return {"gate_sha": GATE_SHA, "corpus_sha": c.empreinte, "config_index": config, "rrf_k": K.RRF_K, "seuil_regle": seuil,
            "meilleurs_cosinus_hors_corpus": meilleurs, "rappel_4": f"{n}/{len(lignes)}", "part": round(n / len(lignes), 4),
            "sous_90": n / len(lignes) < 0.90, "hors_corpus_rien": f"{sum(not x['rendues'] for x in hc)}/{len(hc)}",
            "rates": [x["id"] for x in lignes if not x["trouve"]], "questions": lignes, "hors_corpus": hc}


def main() -> None:
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("rappel")
    r.add_argument("--mode", choices=("lexicale", "mixte"), required=True)
    r.add_argument("--index", choices=("section", "page"), default="section")
    e = sp.add_parser("embeddings")
    e.add_argument("--index", choices=("section", "page"), default="section")
    a = ap.parse_args()
    MESURES.mkdir(parents=True, exist_ok=True)
    if a.cmd == "embeddings":
        res = embeddings(a.index)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return
    res = rappel_lexicale() if a.mode == "lexicale" else rappel_mixte(a.index)
    suffixe = "" if a.mode == "lexicale" or a.index == "section" else "_page"
    (MESURES / f"rappel_{a.mode}{suffixe}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n",
                                                   encoding="utf-8")
    if a.mode == "lexicale":
        for v, x in res["variantes"].items():
            print(v, x["rappel_4"], f"{x['part']:.1%}", "hors corpus", x["hors_corpus_rien"], "ratés", x["rates"])
    else:
        print("seuil", res["seuil_regle"], "rappel", res["rappel_4"], f"{res['part']:.1%}", "hors corpus",
              res["hors_corpus_rien"], "ratés", res["rates"])


if __name__ == "__main__":
    main()
