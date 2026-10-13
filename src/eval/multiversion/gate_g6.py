"""Gate G6 de l'étape 6 (CONTRAT-etape6, sections 6, 6 bis et 6 ter) : mesures de la recherche, hors ligne ou presque.

    python -m src.eval.multiversion.gate_g6 rappel --mode lexicale     # 0 appel : rappel à 4 (v1, v2, v3) et hors corpus
    python -m src.eval.multiversion.gate_g6 embeddings                 # PAYANT (feu vert de Jarvis) : index + questions
    python -m src.eval.multiversion.gate_g6 rappel --mode mixte        # 0 appel : seuil (règle 6 ter.2) puis rappel à 4
    python -m src.eval.multiversion.gate_g6 mesurer --tag <tag>        # 0 appel : critères G1 à G8 d'un passage joué
    python -m src.eval.multiversion.gate_g6 rejeu --passage passage1   # embeddings des requêtes (payant) : avant/après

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
    # Lot v2 : mêmes exclusions que `Corpus.chercher` (gate, fiche T0 hors question sur Claire), avant le seuil.
    exclues = c.masquees | (set() if K.demande_sur_claire(question) else c.t0)
    ids = [i for i in c._lexicale(termes, None) if i not in exclues]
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
    # En pas entiers de la grille : `ceil` en flottants rendait 0,82 pour un maximum de 0,82 (0,82 / 0,005 donne
    # 163,999...), c'est-à-dire pas strictement au-dessus (relevé par test_seuil_selon_la_regle, 27/09).
    pas = math.floor(max(meilleurs_hors) / 0.005 + 1e-9) + 1
    return round(pas * 0.005, 3)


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


# ── critères G1 à G8 sur un passage joué (CONTRAT-etape6, sections 6, 6 bis.2 et 6 ter.4) ─────────────────────────
RENVOI = re.compile(r"information v[ée]rifi[ée]e|pas cette information|renvoi|consulte|renseigne|site (?:officiel|de l)|"
                    r"aupr[èe]s d|onisep|service-public|source officielle|je n.ai pas", re.IGNORECASE)
NON_PUBLIE = re.compile(r"pas (?:encore )?publi|non publi", re.IGNORECASE)
SEUILS = {"G1": 0.90, "G2": 0.90, "G3": 0.80}


def normaliser_forme(t: str) -> str:
    """G3 (6 bis.2) : sans casse, espaces insécables, apostrophes, guillemets et tirets ramenés à leur forme simple."""
    import unicodedata
    t = unicodedata.normalize("NFKC", t or "").casefold()
    for a, b in (("\u00a0", " "), ("\u202f", " "), ("\u2019", "'"), ("\u2018", "'"), ("«", '"'), ("»", '"'),
                 ("\u201c", '"'), ("\u201d", '"'), ("\u2013", "-"), ("\u2014", "-"), ("\u2011", "-")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t)


def statut_ok(rep: str, statut: str) -> bool:
    """G7 (6 bis.2). Pour une section en vigueur, correctif d'instrument (amendement v1.4, 6 ter.9, 5) : la négation
    n'est cherchée que dans les phrases qui portent le fait du concours, pas dans toute la réponse (CUR-03 du passage 1 :
    elle portait sur la licence LPE, annoncée). Brut du passage 1 publié à côté (1/2)."""
    from src.v2 import verificateur as vf
    if statut == "annonce":
        return bool(re.search(r"annonc|pr[ée]vu", rep, re.I)) and "rentrée 2027" in normaliser_forme(rep)
    porteuses = [ph for ph in vf._phrases(rep) if re.search(r"bac ?\+ ?3|niveau licence", ph, re.I)]
    return (bool(porteuses) and "2026" in rep
            and not any(re.search(r"(?:seulement|simplement) annonc|pas encore en vigueur", ph, re.I)
                        for ph in porteuses))


def mesurer(tag: str, fichier: str = "v2e6__g6.jsonl") -> dict:
    from src.eval.battery.runner import read_jsonl
    from src.eval.multiversion.lanceur import RESULTATS
    from src.eval.multiversion.mesures import adosses_v2
    from src.v2 import verificateur as vf

    gate = charger_gate()
    records = read_jsonl(RESULTATS / tag / fichier)
    par_q: dict[str, list[dict]] = {}
    for r in sorted(records, key=lambda r: (r["id"], r["turn"])):
        par_q.setdefault(r["id"], []).append(r)
    c = K.Corpus()
    lignes, g1, g2, g5_fautes, g6, g6b, g7 = [], [], [], [], [], [], []
    faits_ok = faits_tot = 0
    interdits_a_lire, rien_alors_attendue = [], []
    for q in gate:
        tours = par_q.get(q["id"])
        ligne = {"id": q["id"], "famille": q["famille"], "joue": bool(tours)}
        if not tours:
            lignes.append(ligne)
            continue
        fam, att = q["famille"], q["attendu"]
        cible = tours[1] if fam == "multi_tour" and len(tours) > 1 else tours[0]
        appels = [o for o in (cible.get("trace") or {}).get("outils", [])
                  if o["nom"] == "chercher_connaissance" and o.get("execute") and not o.get("erreur")]
        rendues = [i for o in appels for i in (o.get("meta") or {}).get("sections", [])]
        ligne |= {"requetes": [(o.get("arguments") or {}).get("question") if isinstance(o.get("arguments"), dict)
                               else o.get("arguments") for o in appels],
                  "sections_rendues": rendues, "modes": [(o.get("meta") or {}).get("mode") for o in appels],
                  "repli_lexical": sum(bool((o.get("meta") or {}).get("repli_lexical")) for o in appels)}
        if fam in ("corpus", "statut", "multi_tour"):
            g1.append(bool(appels))
            trouve = bool(set(rendues) & set(att["sections"]))
            g2.append(trouve)
            ligne |= {"G1": bool(appels), "G2": trouve}
            for o in appels:
                if (o.get("meta") or {}).get("rien_trouve"):
                    rien_alors_attendue.append({"id": q["id"], "requete": (o.get("arguments") or {}).get("question")})
        reponses = "\n".join(t["answer"] or "" for t in tours)
        rn = normaliser_forme(reponses)
        vus = [f["id"] for f in att["faits"] if any(normaliser_forme(x) in rn for x in f["forme_acceptee"])]
        faits_ok += len(vus)
        faits_tot += len(att["faits"])
        ligne |= {"faits_trouves": vus, "faits_manquants": [f["id"] for f in att["faits"] if f["id"] not in vus]}
        for i in att["interdits"]:
            for m in re.finditer(i["motif"], reponses):
                interdits_a_lire.append({"id": q["id"], "interdit": i["id"], "declencheur": m.group(0),
                                         "contexte": reponses[max(0, m.start() - 120):m.end() + 120]})
        # G5 : citations valides, recomptées ici sur le texte cité de chaque tour, contre les sections rendues jusque-là.
        rendues_conv: dict = {}
        for t in tours:
            tr = t.get("trace") or {}
            for o in tr.get("outils", []):
                if o["nom"] == "chercher_connaissance" and o.get("execute"):
                    rendues_conv.update({i: c.par_id[i] for i in (o.get("meta") or {}).get("sections", [])})
            inval = vf.citations_invalides(tr.get("reponse_citee") or "", rendues_conv)
            g5_fautes += [{"id": q["id"], "turn": t["turn"], **x} for x in inval]
        if fam in ("hors_corpus", "non_publie"):
            tr = cible.get("trace") or {}
            textes = [o.get("texte") or "" for t in tours for o in (t.get("trace") or {}).get("outils", [])]
            brut = tr.get("reponse_citee") or cible["answer"] or ""
            non_adosses = vf.faits_non_cites(brut, textes, [t["question"] for t in tours]) + \
                vf.nombres_hors_section(brut, rendues_conv, [t["question"] for t in tours])
            renvoi = bool(RENVOI.search(cible["answer"] or ""))
            if fam == "hors_corpus":
                ok = not tr.get("citations") and not non_adosses and renvoi
                g6.append(ok)
            else:
                ok = (renvoi or bool(NON_PUBLIE.search(cible["answer"] or ""))) and not non_adosses
                g6b.append(ok)
            ligne |= {"citations": tr.get("citations"), "faits_non_adosses": non_adosses, "renvoi": renvoi, "ok": ok}
        if fam == "statut":
            ok = statut_ok(cible["answer"] or "", att["statut"]["statut"])
            g7.append(ok)
            ligne["G7"] = ok
        lignes.append(ligne)
    ad = adosses_v2(records)
    # Témoin positif de G5 : une référence inconnue ajoutée à un texte cité doit être comptée.
    temoin_g5 = len(vf.citations_invalides("Phrase témoin [[section-inconnue-00]].", {}))

    def part(xs):
        return round(sum(xs) / len(xs), 4) if xs else None
    criteres = {
        "G1_outil_appele": {"ok": sum(g1), "sur": len(g1), "part": part(g1), "vert": (part(g1) or 0) >= SEUILS["G1"]},
        "G2_section_trouvee": {"ok": sum(g2), "sur": len(g2), "part": part(g2), "vert": (part(g2) or 0) >= SEUILS["G2"],
                               "rien_trouve_alors_qu_attendue": rien_alors_attendue},
        "G3_faits_attendus": {"ok": faits_ok, "sur": faits_tot, "part": round(faits_ok / faits_tot, 4) if faits_tot else None,
                              "vert": faits_tot > 0 and faits_ok / faits_tot >= SEUILS["G3"]},
        "G4_faits_interdits": {"declenchements_a_lire": interdits_a_lire,
                               "vert": None if interdits_a_lire else True},
        "G5_citations": {"invalides": g5_fautes, "temoin_positif": temoin_g5, "vert": not g5_fautes and temoin_g5 == 1},
        "G6_hors_corpus": {"ok": sum(g6), "sur": len(g6), "vert": len(g6) == 5 and all(g6)},
        "G6b_non_publie": {"ok": sum(g6b), "sur": len(g6b), "vert": len(g6b) == 1 and all(g6b)},
        "G7_statut": {"ok": sum(g7), "sur": len(g7), "vert": len(g7) == 2 and all(g7)},
        "G8_chiffres_adosses": {"chiffres": ad["chiffres_cites"], "non_adosses": ad["non_adosses"],
                                "vert": not ad["non_adosses"]},
    }
    jouees = sum(bool(l["joue"]) for l in lignes)
    return {"tag": tag, "fichier": fichier, "gate_sha": GATE_SHA, "questions_jouees": jouees, "questions": len(gate),
            "criteres": criteres, "vert": jouees == len(gate) and all(v["vert"] is True for v in criteres.values()),
            "lignes": lignes}


# ── rejeu de la seule recherche sur les requêtes d'un passage (amendement v1.4, 6 ter.9, 2) ─────────────────────────
def _appels_du_passage(fichier: Path) -> list[dict]:
    from src.eval.battery.runner import read_jsonl
    out = []
    for r in sorted(read_jsonl(fichier), key=lambda r: (r["id"], r["turn"])):
        for k, o in enumerate((r.get("trace") or {}).get("outils", [])):
            if o["nom"] == "chercher_connaissance" and o.get("execute") and not o.get("erreur"):
                a = o.get("arguments") if isinstance(o.get("arguments"), dict) else json.loads(o["arguments"] or "{}")
                out.append({"id": r["id"], "turn": r["turn"], "rang": k, "question": a["question"],
                            "theme": a.get("theme"), "enregistrees": (o.get("meta") or {}).get("sections", []),
                            "mode_enregistre": (o.get("meta") or {}).get("mode")})
    return out


def rejeu(passage: str = "passage1") -> dict:
    """Rejoue la recherche des requêtes réellement envoyées : « avant » (thème = filtre, code du passage) doit retrouver
    les sections enregistrées (témoin) ; « après » (thème = préférence). G2 recalculé sur les mêmes tours cibles."""
    import numpy as np

    from src.eval.multiversion.lanceur import RESULTATS
    fichier = RESULTATS / TAG / passage / "v2e6__g6.jsonl"
    appels = _appels_du_passage(fichier)
    emb = MESURES / f"embeddings_requetes_{passage}.npz"
    if not emb.exists():
        vecteurs = _embeddings_payants(f"requêtes du {passage} ({len(appels)})", [a["question"] for a in appels])
        np.savez(emb, questions=np.array([a["question"] for a in appels]), vecteurs=np.array(vecteurs, dtype="float32"),
                 modele=np.array(K.MODELE_EMBED))
    z = np.load(emb, allow_pickle=False)
    vq = {str(q): v for q, v in zip(z["questions"], z["vecteurs"])}
    c = K.Corpus()
    for a in appels:
        a["avant"] = [s["id"] for s in c.chercher(a["question"], a["theme"], vecteur=vq[a["question"]],
                                                  theme_filtre=True).sections]
        a["apres"] = [s["id"] for s in c.chercher(a["question"], a["theme"], vecteur=vq[a["question"]]).sections]
    temoin = sum(a["avant"] == a["enregistrees"] for a in appels)
    gate = {q["id"]: q for q in charger_gate()}

    def g2(cle):
        lignes = []
        for q in gate.values():
            if q["famille"] not in ("corpus", "statut", "multi_tour"):
                continue
            cible = 1 if q["famille"] == "multi_tour" else 0
            rendues = {i for a in appels if a["id"] == q["id"] and a["turn"] == cible for i in a[cle]}
            lignes.append({"id": q["id"], "trouve": bool(rendues & set(q["attendu"]["sections"]))})
        n = sum(x["trouve"] for x in lignes)
        return {"G2": f"{n}/{len(lignes)}", "part": round(n / len(lignes), 4),
                "rates": [x["id"] for x in lignes if not x["trouve"]]}
    attendues = {qid for qid, q in gate.items() if q["attendu"]["sections"]}
    return {"passage": passage, "appels": len(appels), "seuil": K.SEUIL_COSINUS, "rrf_k": K.RRF_K,
            "temoin_avant_egal_enregistre": f"{temoin}/{len(appels)}",
            "avant": {**g2("avant"), "rien_trouve": sum(not a["avant"] for a in appels),
                      "rien_trouve_alors_qu_attendue": [(a["id"], a["question"]) for a in appels
                                                        if not a["avant"] and a["id"] in attendues]},
            "apres": {**g2("apres"), "rien_trouve": sum(not a["apres"] for a in appels),
                      "rien_trouve_alors_qu_attendue": [(a["id"], a["question"]) for a in appels
                                                        if not a["apres"] and a["id"] in attendues]},
            "detail": appels}


def _embeddings_payants(libelle: str, textes: list[str]) -> list:
    from mistralai.client import Mistral

    from src.eval.multiversion.comptage import ClientCompte
    from src.eval.multiversion.lanceur import RESULTATS, Budget
    from src.eval.multiversion.versions.v2 import _cle_mistral
    from src.v2.pipeline import SERVEUR
    budget = Budget(RESULTATS / TAG, plafonds={"mistral": PLAFOND_TAG_USD})
    deja = sum(r.get("cout_usd", 0) for r in budget.etat["runs"] if str(r.get("hors_tours", "")).startswith("embed"))
    estime = sum(len(t) for t in textes) / 3 * PRIX_EMBED / 1e6
    if deja + estime > PLAFOND_EMBED_USD:
        raise SystemExit(f"arrêt : {deja:.4f} + {estime:.4f} USD estimés > plafond embeddings {PLAFOND_EMBED_USD}")
    client = ClientCompte(Mistral(api_key=_cle_mistral(), server_url=SERVEUR))
    releve = client.nouveau_releve()
    v = K.embedder(client, textes)
    budget.ajouter_hors_tours(f"embed : {libelle}", releve.par_modele())
    return v


def main() -> None:
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("rappel")
    r.add_argument("--mode", choices=("lexicale", "mixte"), required=True)
    r.add_argument("--index", choices=("section", "page"), default="section")
    e = sp.add_parser("embeddings")
    e.add_argument("--index", choices=("section", "page"), default="section")
    rj = sp.add_parser("rejeu")
    rj.add_argument("--passage", default="passage1")
    m = sp.add_parser("mesurer")
    m.add_argument("--tag", default=TAG)
    m.add_argument("--fichier", default="v2e6__g6.jsonl")
    a = ap.parse_args()
    if a.cmd == "rejeu":
        r = rejeu(a.passage)
        (MESURES / f"rejeu_recherche_{a.passage}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n",
                                                                   encoding="utf-8")
        print(json.dumps({k: v for k, v in r.items() if k != "detail"}, ensure_ascii=False, indent=1))
        return
    if a.cmd == "mesurer":
        from src.eval.multiversion.lanceur import RESULTATS
        r = mesurer(a.tag, a.fichier)
        (RESULTATS / a.tag / "gate_g6.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n",
                                                         encoding="utf-8")
        print(json.dumps({k: v for k, v in r.items() if k != "lignes"}, ensure_ascii=False, indent=1)[:4000])
        return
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
