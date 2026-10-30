"""Éclaireur du lot L3 : lecture des critères K1 à K4 (REGLE.md de ce dossier), et garde d'artefact par conversation.

Usage :
  python3 lire_eclaireur.py lire                   -> lecture.json et verdicts, depuis v2t__vertical.jsonl (A) et
                                                      v2u__vertical.jsonl (B)
  python3 lire_eclaireur.py garde <jsonl> <conv>   -> sort 1 si l'artefact attendu manque dans la conversation (voir
                                                      `garde`)
  python3 lire_eclaireur.py temoins                -> chaque critère et la garde rougissent sur un cas fabriqué
Jetons de raisonnement : champ `raisonnement` des appels au cerveau relevés par le client (`appels`, modèle glm,
type complete), appariés aux appels de la trace (`trace.appels_modele`) pour savoir lesquels appellent des outils.
Temps normalisé : src/eval/multiversion/temps_normalise.py (f8071a70), relevé sans décider.
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
A, B = "v2t", "v2u"
# Tours de l'éclaireur où le déclencheur de M1 prend (SANTE_D_OFFICE de src/v2/pipeline.py sur les messages de l'élève
# cumulés), calculés par script sur tirage.json le 30/10, avant le jeu.
SANTE_TOUCHES = ("V-SAN-01.0", "V-SAN-01.1", "V-SAN-10.0", "V-SAN-10.1", "V-SAN-20.1")
OUTILS_DE_RECHERCHE = ("chercher_formations", "chercher_masters", "trouver_formation", "chercher_connaissance", "suites",
                       "metiers")


def appels(ligne: dict) -> list[tuple[dict, dict]]:
    """(appel de la trace, appel relevé par le client) pour chaque appel au cerveau ; [] si les deux listes divergent
    (on ne devine pas l'appariement)."""
    am = (ligne.get("trace") or {}).get("appels_modele") or []
    ap = [a for a in ligne.get("appels") or [] if "glm" in (a.get("modele") or "") and a.get("type") == "complete"]
    return list(zip(am, ap)) if len(am) == len(ap) else []


def raisonnement_recherche(ligne: dict) -> int:
    """Jetons de raisonnement des appels qui demandent des outils (la délibération que L3 vise)."""
    return sum(a.get("raisonnement") or 0 for m, a in appels(ligne) if m.get("finish_reason") == "tool_calls")


def raisonnement_premier(ligne: dict) -> int:
    p = appels(ligne)
    return (p[0][1].get("raisonnement") or 0) if p else 0


def outils_rates(ligne: dict) -> int:
    """Appels d'outils du modèle en erreur, ou de recherche sans résultat (les relances que M2 vise)."""
    n = 0
    for o in (ligne.get("trace") or {}).get("outils") or []:
        if o.get("par_le_code"):
            continue
        vide = o.get("nom") in OUTILS_DE_RECHERCHE and (o.get("meta") or {}).get("nb_resultats") == 0
        n += bool(o.get("erreur")) or vide
    return n


def mecanismes(ligne: dict) -> list[str]:
    """Les mécanismes de la v2u visibles dans la trace d'un tour (relevé, et base de l'attribution du banc commun).
    M5 (liste d'outils réduite) agit sur tous les tours de la v2u : il n'a pas de marque par tour."""
    t = ligne.get("trace") or {}
    m = []
    if t.get("sante_d_office"):
        m.append("M1")
    textes = [o.get("texte") or "" for o in t.get("outils") or []]
    if any("compris comme" in x or x.startswith("Rayon choisi par l'outil") for x in textes):
        m.append("M2")
    if any((o.get("meta") or {}).get("bloc_resolu") for o in t.get("outils") or []):
        m.append("M3")
    if any((o.get("meta") or {}).get("a_la_demande") for o in t.get("outils") or []):
        m.append("M4")
    if t.get("profil_par_le_code"):
        m.append("L3b")
    if t.get("reecriture_effort") == "none":
        m.append("L2")
    if t.get("reecriture_sautee"):
        m.append("B305")
    return m


def _charger(nom: str) -> list[dict]:
    return [json.loads(l) for l in (ICI / nom).open(encoding="utf-8")]


def mesurer(lignes: list[dict]) -> dict:
    from src.eval.multiversion.temps_normalise import resume
    sante = [x for x in lignes if f"{x['id']}.{x['turn']}" in SANTE_TOUCHES]
    couts = [x.get("cout_usd") or 0.0 for x in lignes]
    return {"tours": len(lignes), "raisonnement_recherche": sum(raisonnement_recherche(x) for x in lignes),
            "raisonnement_premier_sante": sum(raisonnement_premier(x) for x in sante), "tours_sante": len(sante),
            "outils_rates": sum(outils_rates(x) for x in lignes),
            "cout_median_usd": round(statistics.median(couts), 4) if couts else None,
            "cout_total_usd": round(sum(couts), 3), "temps": resume(lignes),
            "mecanismes": {f"{x['id']}.{x['turn']}": mecanismes(x) for x in lignes}}


def verdicts(a: dict, b: dict) -> dict:
    if not a["tours"] or not b["tours"] or a["tours"] != b["tours"]:
        raise ValueError(f"tours A {a['tours']}, B {b['tours']} : une lecture sur des jeux inégaux ne prouve rien")
    if not a["raisonnement_recherche"] or not a["raisonnement_premier_sante"]:
        raise ValueError("A sans jetons de raisonnement relevés : K1 et K2 seraient aveugles")
    return {"K1_raisonnement_recherche": b["raisonnement_recherche"] <= 0.8 * a["raisonnement_recherche"],
            "K2_premier_appel_sante": b["tours_sante"] == a["tours_sante"] == len(SANTE_TOUCHES)
            and b["raisonnement_premier_sante"] < a["raisonnement_premier_sante"],
            "K3_outils_rates": b["outils_rates"] <= a["outils_rates"],
            "K4_cout_median": b["cout_median_usd"] <= a["cout_median_usd"]}


def garde(lignes: list[dict], version: str) -> list[str]:
    """L'artefact attendu de la conversation : en B, M1 sur chaque tour de santé touché, et des jetons de raisonnement
    relevés ; en A, aucun mécanisme de la v2u, et des jetons relevés. Rend les fautes (vide = conforme)."""
    fautes = []
    for x in lignes:
        nom = f"{x['id']}.{x['turn']}"
        if not appels(x):
            fautes.append(f"{nom} : appels du client et de la trace non appariés")
        if version == B and nom in SANTE_TOUCHES and "M1" not in mecanismes(x):
            fautes.append(f"{nom} : tour de santé touché sans santé d'office")
        if version == A and mecanismes(x):
            fautes.append(f"{nom} : la v2t porte {mecanismes(x)}")
    if lignes and not any(a.get("raisonnement") for x in lignes for _, a in appels(x)):
        fautes.append(f"{lignes[0]['id']} : aucun jeton de raisonnement relevé (K1 et K2 aveugles)")
    return fautes


def _ligne(conv="V-SAN-10", turn=0, raison=(400, 200), fin=("tool_calls", "stop"), trace_en_plus=None, outils=None,
           cout=0.15):
    t = {"appels_modele": [{"finish_reason": f} for f in fin], "outils": outils or [],
         "latence_s": {"filtre": 0.5}, **(trace_en_plus or {})}
    ap = [{"modele": "glm-5.3", "type": "complete", "raisonnement": r, "sortie": 300} for r in raison]
    return {"id": conv, "turn": turn, "trace": t, "appels": ap, "cout_usd": cout}


def temoins() -> None:
    sys.path.insert(0, str(ICI.parents[2]))
    a = [_ligne(conv=c.split(".")[0], turn=int(c.split(".")[1])) for c in SANTE_TOUCHES]
    b_bon = [_ligne(conv=c.split(".")[0], turn=int(c.split(".")[1]), raison=(200, 200), cout=0.12,
                    trace_en_plus={"sante_d_office": ["s1"]}) for c in SANTE_TOUCHES]
    v = verdicts(mesurer(a), mesurer(b_bon))
    assert all(v.values()), v
    lent = [_ligne(conv=c.split(".")[0], turn=int(c.split(".")[1]), raison=(390, 200)) for c in SANTE_TOUCHES]
    assert not verdicts(mesurer(a), mesurer(lent))["K1_raisonnement_recherche"]          # 97,5 % : K1 rougit
    egal = [_ligne(conv=c.split(".")[0], turn=int(c.split(".")[1]), raison=(400, 0)) for c in SANTE_TOUCHES]
    assert not verdicts(mesurer(a), mesurer(egal))["K2_premier_appel_sante"]             # 1er appel égal à A : K2 rougit
    rate = [_ligne(conv=c.split(".")[0], turn=int(c.split(".")[1]), raison=(200, 200),
                   outils=[{"nom": "suites", "erreur": "filtre_invalide"}]) for c in SANTE_TOUCHES]
    assert not verdicts(mesurer(a), mesurer(rate))["K3_outils_rates"]
    cher = [_ligne(conv=c.split(".")[0], turn=int(c.split(".")[1]), raison=(200, 200), cout=0.2) for c in SANTE_TOUCHES]
    assert not verdicts(mesurer(a), mesurer(cher))["K4_cout_median"]
    try:
        verdicts(mesurer(a), mesurer(b_bon[:2]))
        raise AssertionError("jeux inégaux acceptés")
    except ValueError:
        pass
    try:
        verdicts(mesurer([_ligne(conv=c.split(".")[0], turn=int(c.split(".")[1]), raison=(0, 0)) for c in SANTE_TOUCHES]),
                 mesurer(b_bon))
        raise AssertionError("A sans raisonnement accepté")
    except ValueError:
        pass
    assert garde(b_bon, B) == [] and garde(a, A) == []
    assert garde(a, B)                                     # B sans santé d'office sur un tour touché
    assert garde(b_bon, A)                                 # A qui porterait M1
    assert garde([_ligne(raison=(0, 0))], A)               # aucun jeton relevé
    assert garde([_ligne(fin=("tool_calls",))], A)         # appariement impossible
    m3 = _ligne(outils=[{"nom": "trouver_formation", "meta": {"bloc_resolu": "psup:1"}}])
    assert mecanismes(m3) == ["M3"] and garde([m3], A)    # un bloc M3 dans A est un artefact faux
    print("témoins verts : K1 à K4 et la garde rougissent chacun sur leur cas")


def main() -> None:
    if sys.argv[1] == "temoins":
        temoins()
    elif sys.argv[1] == "garde":
        lignes = [x for x in map(json.loads, open(sys.argv[2], encoding="utf-8")) if x["id"] == sys.argv[3]]
        version = B if Path(sys.argv[2]).name.startswith(B) else A
        fautes = garde(lignes, version) if lignes else [f"{sys.argv[3]} : aucun tour"]
        if fautes:
            print("ARRÊT, artefact : " + " ; ".join(fautes))
            sys.exit(1)
    elif sys.argv[1] == "lire":
        sys.path.insert(0, str(ICI.parents[2]))
        a, b = mesurer(_charger(f"{A}__vertical.jsonl")), mesurer(_charger(f"{B}__vertical.jsonl"))
        v = verdicts(a, b)
        sortie = {f"A_{A}": a, f"B_{B}": b, "verdicts": v,
                  "passe_sur_K1_K4": all(v.values()), "K5": "lecture de Jarvis, à recopier dans le rapport"}
        (ICI / "lecture.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(v, ensure_ascii=False))


if __name__ == "__main__":
    main()
