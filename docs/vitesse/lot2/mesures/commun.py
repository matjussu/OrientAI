"""Lot vitesse 2 (ordre 2026-10-26-1830), analyse sans dépense : lecture commune des traces, appel par appel.

Deux sortes de traces :
- EXACTES : les rejeux du 20/10 et du 26/10 (`_orientai-ref/diagnostic-latence-2026-10-20/rejeu_fournisseurs/`,
  `.../rejeu/tours_zai-glm-5-3-defaut.jsonl`, `_orientai-ref/vitesse-cout-2026-10-26/leviers/banc*/`, variante REF
  seulement) : chaque appel y porte `outils_demandes`, donc le rattachement outil -> appel est lu, pas déduit.
- BANCS (v2l du 13/10, v2n et v2o du 26/10, rejeu v2o du 26/10) : `trace.appels_modele` (raison de fin, outils permis)
  apparié dans l'ordre au relevé du client (`appels` du modèle GLM : entrée, sortie, raisonnement, secondes), comme
  `docs/vitesse/lot1/mesures/plafond_sur_traces.py`. Les outils (`trace.outils`, dans l'ordre d'exécution) ne disent pas
  quel appel les a demandés : on le RECONSTRUIT. Entre l'appel k et l'appel k+1, l'entrée grossit de ce que le pipeline
  a ajouté aux messages (`src/v2/pipeline.py`, `_boucle`) : le texte visible de l'appel k, ses appels d'outils
  (arguments) et le texte rendu par chaque outil. On cherche le découpage contigu des outils entre les appels « outils »
  qui colle le mieux à ces écarts, à JETONS_PAR_CARACTERE près.

JETONS_PAR_CARACTERE = 0,31 : mesuré sur les tours des bancs où chaque appel « outils » n'a demandé qu'un outil (donc
rattachement certain), 10 à 14 frontières par banc, outils de plus de 2 000 caractères : 0,315 (v2l), 0,316 (v2n),
0,310 (v2o), résidu médian 25 à 36 jetons (calcul du 26/10, refait par `etalonnage()` ci-dessous, sortie dans
`repartition_appels.txt`). Il recoupe la mesure du catalogue du 26/10 chez Scaleway : 7 014 jetons pour 22 754
caractères, 0,308 (`_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, section 3).

Un découpage est dit SÛR quand aucun autre découpage n'a un écart total à moins de MARGE jetons du meilleur. Les
frontières où le catalogue change (6e recherche faite : l'appel suivant part sans outils, avec MESSAGE_FIN) et le dernier
appel « outils » d'un tour coupé ne contraignent rien : un tour qui en dépend pour départager est NON SÛR.
"""
from __future__ import annotations

import glob
import itertools
import json
import os
import statistics as st

JETONS_PAR_CARACTERE = 0.31
SURCOUT_OUTIL = 20          # enveloppe d'un message d'outil et de son appel (rôle, id, nom) ; ordre de grandeur, résidu médian
MARGE = 300
PROFIL = "mettre_a_jour_profil"

REF = os.path.expanduser("~/projets/_orientai-ref")
RACINE = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.abspath(os.path.join(RACINE, "../../../.."))
TRACES_V2N = os.environ.get("TRACES_V2N", "")   # extraites de origin/feat/eco-gestion-lot1 par `git show` (lecture)

BANCS = {
    "v2l vertical 13/10": f"{DEPOT}/results/multiversion/2026-10-13_recette_v2l/v2l__vertical.jsonl",
    "v2l lot_v2 13/10": f"{DEPOT}/results/multiversion/2026-10-13_recette_v2l/v2l__lot_v2.jsonl",
    "v2n vertical 26/10": f"{TRACES_V2N}/v2n__vertical.jsonl",
    "v2n lot_v2 26/10": f"{TRACES_V2N}/v2n__lot_v2.jsonl",
    "v2o vertical 26/10": f"{DEPOT}/results/multiversion/2026-10-26_recette_v2o/v2o__vertical.jsonl",
    "rejeu v2l 26/10": f"{DEPOT}/results/multiversion/2026-10-26_rejeu_v2o_l2/v2l__vertical.jsonl",
    "rejeu v2o 26/10": f"{DEPOT}/results/multiversion/2026-10-26_rejeu_v2o_l2/v2o__vertical.jsonl",
}
EXACTES = {
    "Scaleway 20/10 (rejeu, 12 tours)": sorted(glob.glob(f"{REF}/diagnostic-latence-2026-10-20/rejeu_fournisseurs/tours_scaleway-p*.jsonl")),
    "Scaleway 26/10 (leviers, REF)": sorted(glob.glob(f"{REF}/vitesse-cout-2026-10-26/leviers/banc*/tours.jsonl")),
    "Mistral 20/10 (rejeu, 12+6 tours)": sorted(glob.glob(f"{REF}/diagnostic-latence-2026-10-20/rejeu_fournisseurs/tours_mistral-p*.jsonl"))
    + [f"{REF}/diagnostic-latence-2026-10-20/rejeu/tours_zai-glm-5-3-defaut.jsonl"],
}


def _jetons(caracteres: int) -> float:
    return caracteres * JETONS_PAR_CARACTERE


def _cout_outil(o: dict) -> float:
    args = o.get("arguments")
    brut = args if isinstance(args, str) else json.dumps(args or {}, ensure_ascii=False)
    texte = o.get("texte") if o.get("execute", True) else "x" * 120    # MESSAGE_PLAFOND
    return _jetons(len(texte or "")) + _jetons(len(brut)) + SURCOUT_OUTIL


def _decoupages(n: int, m: int):
    """Découpages contigus de n outils en m groupes non vides."""
    for coupes in itertools.combinations(range(1, n), m - 1):
        bornes = (0, *coupes, n)
        yield [(bornes[i], bornes[i + 1]) for i in range(m)]


def rattacher(appels: list[dict], outils: list[dict]) -> tuple[list[list[int]] | None, bool, float]:
    """Rend, pour chaque appel « outils », les indices des outils rattachés ; le découpage est-il sûr ; son écart."""
    T = [k for k, a in enumerate(appels) if a["fin"] == "tool_calls"]
    n, m = len(outils), len(T)
    if m == 0:
        return [], n == 0, 0.0
    if n < m:
        return None, False, float("inf")
    couts = [_cout_outil(o) for o in outils]
    scores = []
    for dec in _decoupages(n, m):
        ecart, libre = 0.0, False
        for (i, j), k in zip(dec, T):
            if k + 1 >= len(appels) or appels[k + 1]["permis"] != appels[k]["permis"]:
                libre = True
                continue
            d = appels[k + 1]["entree"] - appels[k]["entree"] - _jetons(appels[k].get("texte", 0))
            ecart += abs(d - sum(couts[i:j]))
        scores.append((ecart, dec))
        if len(scores) > 5000:
            break
    scores.sort(key=lambda x: x[0])
    meilleur, dec = scores[0]
    sur = len(scores) == 1 or scores[1][0] - meilleur > MARGE
    return [list(range(i, j)) for i, j in dec], sur, meilleur


def tours_banc(chemin: str):
    """Tours d'un banc : appels apparié trace/relevé, outils rattachés. Un tour non apparié est rendu avec `appels`=None."""
    for x in open(chemin):
        l = json.loads(x)
        t = l.get("trace") or {}
        am = t.get("appels_modele") or []
        ap = [a for a in (l.get("appels") or []) if "glm" in a["modele"]]
        outils = t.get("outils") or []
        tour = {"id": f"{l['id']}.{l.get('turn', 0)}", "latence": l.get("latency_s"), "question": l.get("question"),
                "history": l.get("history") or [], "secours": t.get("secours"), "echeance": bool(t.get("echeance")),
                "outils": outils, "coupes": [c["secondes"] for c in t.get("appels_coupes") or []],
                "court_circuit": bool(t.get("court_circuit")) or not am, "trace": t, "answer": l.get("answer"),
                "profil_avant": t.get("profil_avant") or {}, "exact": False}
        if len(am) != len(ap):
            tour["appels"] = None
            yield tour
            continue
        appels = [{"fin": a["finish_reason"], "permis": a["outils_permis"], "s": a["secondes"], "entree": b["entree"],
                   "sortie": b["sortie"], "raisonnement": b.get("raisonnement") or 0, "cache": b.get("cache") or 0,
                   "texte": a.get("caracteres_texte") or 0} for a, b in zip(am, ap)]
        groupes, sur, ecart = rattacher(appels, outils)
        tour.update(appels=appels, sur=sur, ecart=ecart)
        if groupes is not None:
            T = [k for k, a in enumerate(appels) if a["fin"] == "tool_calls"]
            for k, g in zip(T, groupes):
                appels[k]["outils"] = [outils[i]["nom"] for i in g]
                appels[k]["indices"] = g
        yield tour


def tours_exacts(chemins: list[str]):
    for f in chemins:
        for x in open(f):
            o = json.loads(x)
            if o.get("variante", "REF") != "REF":
                continue
            appels = [{"fin": a["finish_reason"], "permis": a["outils_permis"], "s": a["secondes"],
                       "entree": a["jetons_entree"] or 0, "sortie": a["jetons_sortie"] or 0,
                       "raisonnement": a["jetons_raisonnement"] or 0, "cache": a["jetons_cache"] or 0,
                       "texte": a["caracteres_texte"] or 0, "outils": a["outils_demandes"],
                       "premier_jeton_s": a.get("premier_jeton_s"), "raisonnement_s": a.get("raisonnement_s")}
                      for a in o["appels"] if "finish_reason" in a]
            # Un appel coupé à l'échéance n'a ni raison de fin ni jetons : compté à part, comme dans les bancs.
            coupes = [a["secondes"] for a in o["appels"] if "finish_reason" not in a]
            yield {"id": o["id"], "latence": o["latence_s"], "question": o["question"], "appels": appels, "sur": True,
                   "exact": True, "secours": o.get("secours"), "echeance": bool(o.get("echeance")),
                   "coupes": coupes, "court_circuit": not appels,
                   "outils": o.get("outils") or []}


def roles(tour: dict) -> list[str]:
    """Rôle de chaque appel : PROFIL (ne demande que le profil), RECHERCHE (au moins un autre outil ; « +profil » s'il
    demande aussi le profil), REDACTION (premier appel qui rend du texte), puis REECRITURE (après la vérification ;
    REECRITURE+RECHERCHE si elle rappelle un outil). Un appel dont le rattachement est inconnu : OUTILS?."""
    out, redige = [], False
    for a in tour["appels"]:
        if a["fin"] == "tool_calls":
            o = a.get("outils")
            if o is None:
                r = "OUTILS?"
            elif set(o) == {PROFIL}:
                r = "PROFIL"
            else:
                r = "RECHERCHE+profil" if PROFIL in o else "RECHERCHE"
            out.append(("REECRITURE+" + r) if redige else r)
        else:
            out.append("REECRITURE" if redige else "REDACTION")
            redige = True
    return out


def q(valeurs, p):
    s = sorted(valeurs)
    return s[min(len(s) - 1, int(p * len(s)))] if s else float("nan")


def med(valeurs):
    return st.median(valeurs) if valeurs else float("nan")
