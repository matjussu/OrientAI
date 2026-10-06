"""Mesure A/B appel par appel des 4 tours lourds de la passe 1 (décision de Jarvis du 06/10, dans le go de Matteo 11597 ;
plafond 1,00 USD, garde au tour). Un tour par lancement, ajouté à `ab_appels.jsonl` :

    railway run env ORIENTIA_BASE_C_PATH=<base> PYTHONPATH=<code> python ab_appels.py --code <étiquette> --tour Q1.2

`<code>` est la racine du code mesuré : le worktree (candidat `6d7baa92f6eb`) ou l'export de main hors de l'arbre (prod
`1bcaad534375`, `git archive 97413b24`). Le cerveau est construit par la fonction du serveur de CE code
(`src.api.v2.demarrer`, empreintes vérifiées). Rien n'est écrit ailleurs que dans `ab_appels.jsonl`.

Archivé par appel au modèle : durée, outils permis, finish_reason, caractères du texte et du raisonnement rendus
(`trace.appels_modele`), tokens d'entrée et de sortie (relevé du client), et l'objet `usage` brut de l'API (pour un
éventuel détail des tokens de raisonnement), avec le motif déduit de l'ordre : appel d'outil, réponse (1er brouillon)
ou réécriture (2e). Q1.2 est le 2e message de Q1 : son contexte est reconstruit à l'identique pour les deux codes, sans
payer Q1.1 (historique = question et réponse de Q1.1 de la passe 1, état = appels de Q1.1 rejoués sur la base).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ICI = Path(__file__).resolve().parent
JOURNAL = Path(os.environ.get("AB_JOURNAL") or ICI / "ab_appels.jsonl")      # autre fichier pour un essai à blanc
PASSE1 = ICI / "reponses_passe1.json"
PLAFOND_USD = 1.40         # relevé de 1,00 à 1,40 par Jarvis le 06/10 après l'incident (2 tours perdus comptés 0,20)
MARGE_TOUR_USD = 0.20          # le tour le plus cher de la passe 1 : 0,186 USD
QUESTIONS = {"Q1.2": ("Q1", 2), "Q2.1": ("Q2", 1), "Q8.1": ("Q8", 1), "Q10.1": ("Q10", 1)}


def depense() -> float:
    if not JOURNAL.exists():
        return 0.0
    return sum((json.loads(l).get("cout_usd") or MARGE_TOUR_USD) for l in JOURNAL.read_text().splitlines() if l.strip())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", required=True)
    ap.add_argument("--tour", required=True, choices=sorted(QUESTIONS))
    a = ap.parse_args()
    deja = depense()
    if deja + MARGE_TOUR_USD > PLAFOND_USD:
        print(f"garde : {deja:.4f} USD dépensés, un tour de plus risquerait de passer {PLAFOND_USD} USD")
        return 2
    if not os.environ.get("MISTRAL_API_KEY"):
        print("MISTRAL_API_KEY absente")
        return 1
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "docs/metiers/mesures"))
    from effet_c5_v05 import _noter            # noter_resultat du code mesuré, ou ses lignes pour le code de prod
    from src.api import v2 as sv2
    service = sv2.demarrer()
    qid, message = QUESTIONS[a.tour]
    p1 = json.loads(PASSE1.read_text(encoding="utf-8"))
    conv = next(c for c in p1["conversations"] if c["id"] == qid)
    cible = conv["tours"][message - 1]
    etat = service.memoire.etat(f"ab-{a.code}-{a.tour.replace('.', '-')}-{int(time.time())}")
    for avant in conv["tours"][:message - 1]:   # contexte de Q1.2 : Q1.1 rejoué sans modèle
        for o in avant["outils"]:
            if o.get("execute", True) and not o.get("erreur"):
                _noter(o["nom"], service.outils.executer(o["nom"], json.dumps(o.get("arguments") or {}), etat), etat)
        etat.messages_eleve.append(avant["question"])
        etat.historique += [{"role": "user", "content": avant["question"]},
                            {"role": "assistant", "content": avant["reponse"]}]
    client, pipeline = service.fil()
    usages = []
    interne = client.chat._chat
    origine = interne.complete

    def complete(**kw):                          # objet usage brut de chaque appel, dans ce script seulement
        r = origine(**kw)
        u = getattr(r, "usage", None)
        usages.append(u.model_dump() if hasattr(u, "model_dump") else repr(u))
        return r
    interne.complete = complete
    releve = client.nouveau_releve()
    t0 = time.time()
    try:
        r, erreur = pipeline.repondre(cible["question"], etat), None
    except Exception as e:                       # une panne se garde avec ce qu'elle a consommé
        r, erreur = {"reponse": "", "trace": getattr(e, "trace", {})}, f"{type(e).__name__}: {e}"[:300]
    duree = round(time.time() - t0, 2)
    cout = sv2.cout_usd(releve.par_modele())
    try:
        ligne = assembler(a.code, service.empreinte["src_v2_sha"], a.tour, r, erreur, releve.appels, usages, duree, cout,
                          pipeline.modele)
    except Exception as e:                       # le coût est journalisé même si la mise en forme échoue (incident du 06/10)
        ligne = {"code": a.code, "tour": a.tour, "cout_usd": cout, "duree_s": duree,
                 "erreur": f"assemblage : {type(e).__name__}: {e}"[:300]}
    with JOURNAL.open("a", encoding="utf-8") as f:
        f.write(json.dumps(ligne, ensure_ascii=False, default=str) + "\n")
    print(f"{a.code} {a.tour} : {cout} USD, {duree} s, {len(ligne.get('appels', []))} appels GLM, "
          f"brouillons {ligne.get('brouillons')}" + (f", ERREUR {ligne['erreur']}" if ligne.get("erreur") else ""), flush=True)
    return 0


def assembler(code, sha, tour, r, erreur, appels_releve, usages, duree, cout, modele) -> dict:
    """Ligne du journal : appels au modèle par motif, relevé, outils, brouillons. `raisonnement` est la longueur du
    raisonnement en caractères (`src.eval.grille_d.texte_reponse`), un entier."""
    tr = r.get("trace") or {}
    glm = [x for x in appels_releve if x.type == "complete" and x.modele == modele]
    appels, phase = [], "brouillon 1"
    for i, am in enumerate(tr.get("appels_modele", [])):
        motif = "outil" if am.get("finish_reason") == "tool_calls" else ("réponse" if phase == "brouillon 1" else "réécriture")
        rel = glm[i] if i < len(glm) else None
        appels.append({"n": i + 1, "phase": phase, "motif": motif, "secondes": am.get("secondes"),
                       "outils_permis": am.get("outils_permis"), "finish_reason": am.get("finish_reason"),
                       "car_texte": am.get("caracteres_texte"), "car_raisonnement": am.get("raisonnement") or 0,
                       "entree": rel.entree if rel else None, "sortie": rel.sortie if rel else None})
        if motif == "réponse":
            phase = "réécriture"
    return {"code": code, "src_v2_sha": sha, "tour": tour, "cout_usd": cout,
             "duree_s": duree, "erreur": erreur, "appels": appels, "usage_brut": usages,
             "releve": [{"modele": x.modele, "type": x.type, "entree": x.entree, "sortie": x.sortie} for x in appels_releve],
             "outils": [{"nom": o.get("nom"), "arguments": o.get("arguments"), "car": len(o.get("texte") or "")}
                        for o in tr.get("outils", [])],
             "brouillons": [len(b) for b in tr.get("brouillons", [])],
             "releves_brouillon1": sorted(k for k, v in (tr.get("verifications") or [{}])[0].items()
                                          if isinstance(v, list) and v and isinstance(v[0], dict)),
             "reponse": r.get("reponse", ""), "latence_pipeline": tr.get("latence_s")}


if __name__ == "__main__":
    sys.exit(main())
