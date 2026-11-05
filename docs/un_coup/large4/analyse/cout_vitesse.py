"""Coût et rapidité, sur les mêmes questions, recalculés depuis les jetons et les durées journalisés. Aucun appel au modèle. Sorties : `cout_vitesse.txt`, `cout_vitesse.json`.

Prix, USD par million (entrée, entrée en cache, sortie) :
- GLM chez Scaleway : 1,80 et 5,50 EUR HT, cache non remisé, `src/eval/battery/config.py` lignes 49-52 (page lue le 20/10), `docs/un_coup/REGLE-eclaireur.md` ligne 129 (facture du 02/11 rapprochée par Jarvis). Taux BCE du 19/10 : 1,1225.
- GLM chez Mistral : 1,4 ; 0,14 ; 4,4, docs.mistral.ai lu le 25/09 et 06/10 (config.py lignes 40-43, 62).
- Large 4, prix doc : 0,7 ; 0,07 ; 2,1 (lu le 02/11). Prix catalogue : 1,36 ; 0,14 ; 4,18, tiers, non confirmé par Mistral (config.py lignes 53-56).
- Filtre mistral-small : 0,15 ; 0,6. Embedding : 0,1. Toujours chez Mistral.
- UE chez Mistral : +10 %, supposé (`docs/un_coup/large4/ETUDE.md`, section 4), sur tout ce qui passe chez Mistral. Scaleway : aucune majoration.
"""
from __future__ import annotations

import json
import statistics as st
import sys

import charger as ch

EUR = 1.1225
PRIX = {"glm_scaleway": (1.80 * EUR, 1.80 * EUR, 5.50 * EUR, 1.0), "glm_mistral": (1.4, 0.14, 4.4, 1.1),
        "l4_doc": (0.7, 0.07, 2.1, 1.1), "l4_cat": (1.36, 0.14, 4.18, 1.1)}
NOMS = {"glm_scaleway": "GLM chez Scaleway", "glm_mistral": "GLM chez Mistral", "l4_doc": "Large 4, prix doc", "l4_cat": "Large 4, prix catalogue"}
AUTRES = {"mistral-small-2603": (0.15, 0.6), "mistral-embed-2312": (0.1, 0.0)}


def med(v):
    return round(st.median(v), 1) if v else None


def p90(v):
    v = sorted(v)
    return round(v[max(0, int(0.9 * len(v) + .999) - 1)], 1) if v else None


def parts(t: dict, modeles: tuple) -> tuple[int, int, int]:
    """(entrée, dont cache, sortie) du cerveau sur un tour, lus au relevé d'usage ; le cache, appel par appel."""
    u = t.get("usage") or {}
    e = sum((u.get(m) or {}).get("entree") or 0 for m in modeles)
    s = sum((u.get(m) or {}).get("sortie") or 0 for m in modeles)
    c = sum(a.get("cache") or 0 for a in t.get("appels") or [] if (a.get("modele") or a.get("modele_rendu")) in modeles)
    return e, min(c, e), s


def autres(t: dict) -> float:
    u = t.get("usage") or {}
    return sum(((u.get(m) or {}).get("entree") or 0) * p + ((u.get(m) or {}).get("sortie") or 0) * q for m, (p, q) in AUTRES.items()) / 1e6 * 1.1


def cout(t: dict, modeles: tuple, prix: tuple) -> float:
    e, c, s = parts(t, modeles)
    pe, pc, ps, maj = prix
    return ((e - c) * pe + c * pc + s * ps) / 1e6 * maj + autres(t)


L4 = ("mistral-large-4",)
GLM = ("zai-glm-5-3", "glm-5.3")


def sans_reecriture(t: dict) -> dict:
    """La v2t relançait le modèle quand le vérificateur réécrivait. En observation (la prod d'aujourd'hui), non : on retire ces appels pour estimer un GLM sans réécriture."""
    n = len((t.get("trace") or {}).get("brouillons") or [])
    if n <= 1:
        return t
    appels = list(t.get("appels") or [])
    cerveau = [k for k, a in enumerate(appels) if a.get("modele") in GLM]
    retires = set(cerveau[-(n - 1):])
    u = {m: dict(v) for m, v in (t.get("usage") or {}).items()}
    for k in retires:
        a = appels[k]
        u[a["modele"]]["entree"] -= a.get("entree") or 0
        u[a["modele"]]["sortie"] -= a.get("sortie") or 0
    return {**t, "usage": u, "appels": [a for k, a in enumerate(appels) if k not in retires]}


def main() -> int:
    L, R = ch.tours_large4(), ch.tours_reference()
    Q = {q["id"]: q for q in ch.questions()}
    out, lignes = {}, []
    w = lignes.append
    sec_ref = {i for i, q in Q.items() if len(q["reponses"]) == 2 and q["reponses"][1]["reponse_de_secours"]}
    sec_l4 = {i for i, t in L.items() if t["trace"].get("echeance")}
    court = {i for i, t in L.items() if t["trace"].get("court_circuit")}

    # Contrôle de l'instrument : mes totaux contre ceux du lanceur.
    tot = {k: sum(cout(L[i], L4, PRIX[k]) for i in L) for k in ("l4_doc", "l4_cat")}
    w(f"Contrôle : total Large 4 recalculé {tot['l4_doc']:.4f} (doc, UE) et {tot['l4_cat']:.4f} (catalogue, UE) ; lire.txt : 3,9076 et 7,5965.")
    v2t = [i for i in R if R[i]["source"] == "v2t"]
    w(f"Contrôle : total GLM chez Mistral sans UE, recalculé {sum(cout(R[i], GLM, (1.4, .14, 4.4, 1.0)) - autres(R[i]) + autres(R[i]) / 1.1 for i in v2t):.4f} ; cout_facture_usd de la recette : {sum(R[i]['cout'] or 0 for i in v2t):.4f}.")
    w("")

    # 1. Coût par question sur les mêmes tours.
    w("1. COÛT PAR QUESTION, MÊMES TOURS (USD ; tours qui appellent le cerveau, échéances de l'un ou l'autre retirées, sauf mention)")
    Jeu = lambda f: [i for i in R if i not in court and i not in sec_ref and i not in sec_l4 and f(i)]  # noqa: E731
    jeux = {"v2t, 3 bancs": Jeu(lambda i: R[i]["source"] == "v2t"), "neuves, v2v": Jeu(lambda i: R[i]["source"] == "v2v"), "tous": Jeu(lambda i: True),
            "vertical": Jeu(lambda i: Q[i]["banc"] == "vertical"), "lot v2": Jeu(lambda i: Q[i]["banc"] == "lot_v2"), "éco": Jeu(lambda i: Q[i]["banc"] == "eco")}
    w("| Jeu | n | GLM Scaleway, tel quel | GLM Scaleway, sans réécriture | GLM Mistral, tel quel | GLM Mistral, sans réécriture | Large 4 doc | Large 4 catalogue |")
    w("|---|---|---|---|---|---|---|---|")
    for nom, ids in jeux.items():
        c = {k: [cout(sans_reecriture(R[i]) if sr else R[i], GLM, PRIX[k]) for i in ids] for k, sr in (("glm_scaleway", False), ("glm_mistral", False))}
        cs = {k: [cout(sans_reecriture(R[i]), GLM, PRIX[k]) for i in ids] for k in ("glm_scaleway", "glm_mistral")}
        d = [cout(L[i], L4, PRIX["l4_doc"]) for i in ids]
        k = [cout(L[i], L4, PRIX["l4_cat"]) for i in ids]
        m = lambda v: round(st.mean(v), 4) if v else None  # noqa: E731
        out[f"cout_{nom}"] = {"n": len(ids), "glm_scaleway": m(c["glm_scaleway"]), "glm_scaleway_sr": m(cs["glm_scaleway"]), "glm_mistral": m(c["glm_mistral"]), "glm_mistral_sr": m(cs["glm_mistral"]), "l4_doc": m(d), "l4_cat": m(k)}
        w(f"| {nom} | {len(ids)} | {m(c['glm_scaleway'])} | {m(cs['glm_scaleway'])} | {m(c['glm_mistral'])} | {m(cs['glm_mistral'])} | {m(d)} | {m(k)} |")
    ids = jeux["tous"]
    w("")
    w("Distribution sur 'tous' (médiane, 1 sur 10 au-delà, max) :")
    for nom, f in (("GLM Scaleway sans réécriture", lambda i: cout(sans_reecriture(R[i]), GLM, PRIX["glm_scaleway"])), ("GLM Mistral sans réécriture", lambda i: cout(sans_reecriture(R[i]), GLM, PRIX["glm_mistral"])),
                   ("Large 4 doc", lambda i: cout(L[i], L4, PRIX["l4_doc"])), ("Large 4 catalogue", lambda i: cout(L[i], L4, PRIX["l4_cat"]))):
        v = sorted(f(i) for i in ids)
        w(f"  {nom}: {st.median(v):.4f} ; {v[int(.9 * len(v))]:.4f} ; {v[-1]:.4f}")
    w("")
    w("Jetons moyens par tour sur 'tous' :")
    for nom, tours, mods in (("GLM (tel quel)", R, GLM), ("Large 4", L, L4)):
        p = [parts(tours[i], mods) for i in ids]
        ee, cc, ss = (st.mean(x[j] for x in p) for j in range(3))
        w(f"  {nom}: entrée {ee:.0f}, dont cache {cc:.0f} ({100 * cc / ee:.0f} %), sortie {ss:.0f}")
    pc = st.mean(autres(L[i]) for i in ids)
    w(f"  Filtre et embedding : {pc:.5f} USD par tour, UE comprise.")
    # Part de la sortie dans le coût.
    for k, tours, mods, nom in (("glm_scaleway", R, GLM, "GLM Scaleway"), ("l4_cat", L, L4, "Large 4 catalogue")):
        e, c, s = (st.mean(parts(tours[i], mods)[j] for i in ids) for j in range(3))
        pe, pcx, ps, maj = PRIX[k]
        w(f"  Part de la sortie dans le coût {nom} : {100 * s * ps / ((e - c) * pe + c * pcx + s * ps):.0f} %")
    w("")

    # 2. Rapidité.
    w("2. DURÉE DU TOUR, MÊMES QUESTIONS (s)")
    w("| Jeu | n | GLM médiane | Large 4 médiane | GLM 1 sur 10 | Large 4 1 sur 10 | GLM max | Large 4 max | Large 4 plus rapide sur |")
    w("|---|---|---|---|---|---|---|---|---|")
    for nom, ids2 in (("neuves, v2v (échéance N-03.0 comprise)", [i for i in R if R[i]["source"] == "v2v"]), ("neuves, v2v, sans échéance", jeux["neuves, v2v"]), ("v2t, sans échéance", jeux["v2t, 3 bancs"]),
                      ("v2t, sans échéance ni réécriture", [i for i in jeux["v2t, 3 bancs"] if not R[i]["reecrit"]])):
        a, b = [R[i]["duree_s"] for i in ids2], [L[i]["latence_s"] for i in ids2]
        out[f"duree_{nom}"] = {"n": len(ids2), "glm_med": med(a), "l4_med": med(b), "glm_p90": p90(a), "l4_p90": p90(b)}
        w(f"| {nom} | {len(ids2)} | {med(a)} | {med(b)} | {p90(a)} | {p90(b)} | {max(a)} | {max(b)} | {sum(x < y for x, y in zip(b, a))} sur {len(ids2)} |")
    w("")
    tout_v2t = [i for i in R if R[i]["source"] == "v2t" and i not in court]
    w(f"Queue longue, 159 tours v2t moins court-circuits ({len(tout_v2t)}) : GLM à l'échéance de 120 s : {sum(i in sec_ref for i in tout_v2t)} ; Large 4 au-delà de 120 s sur ces mêmes tours : {sum(L[i]['latence_s'] > 120 for i in tout_v2t)} ; Large 4 à l'échéance de 210 s : {sum(i in sec_l4 for i in tout_v2t)}.")
    w(f"Sur les {sum(i in sec_ref for i in tout_v2t)} tours où GLM v2t a manqué 120 s, durée de Large 4 : médiane {med([L[i]['latence_s'] for i in tout_v2t if i in sec_ref])}, max {max(L[i]['latence_s'] for i in tout_v2t if i in sec_ref)}.")
    w("")

    # 3. Où part le temps : Large 4, journal par appel.
    w("3. OÙ PART LE TEMPS, LARGE 4 (168 tours moins 2 échéances : 'debut_s', 'secondes', 'premier_texte_s' de chaque appel)")
    D = [i for i, t in L.items() if i not in court and i not in sec_l4 and t["appels"]]
    rows = []
    for i in D:
        t = L[i]
        a = t["appels"]
        der = a[-1]
        premier = t.get("premier_mot_s")
        ptx = der.get("premier_texte_s")
        rows.append({"id": i, "total": t["latence_s"], "premier": premier, "avant_dernier": der.get("debut_s"), "reflexion_finale": ptx, "ecriture": (der["secondes"] - ptx) if ptx is not None else None,
                     "n_appels": len(a), "plafond": bool(t["trace"].get("plafond_atteint")), "rais": der.get("raisonnement") or 0, "sortie": der.get("sortie") or 0, "secondes_der": der["secondes"],
                     "outils_s": sum(o.get("secondes") or 0 for o in t["trace"]["outils"]), "boucle_s": sum(x["secondes"] for x in a[:-1])})
    non_mes = [r["id"] for r in rows if r["reflexion_finale"] is None]
    R2 = [r for r in rows if r["reflexion_finale"] is not None]
    w(f"Tours : {len(rows)}, premier texte mesuré sur {len(R2)}, non mesuré sur {len(non_mes)}.")
    S = sum(r["total"] for r in R2)
    w(f"Durée médiane {med([r['total'] for r in R2])} ; premier mot médian {med([r['premier'] for r in R2])} ; 1 sur 10 au-delà de {p90([r['premier'] for r in R2])} ; max {max(r['premier'] for r in R2)}.")
    for nom, k in (("Appels de recherche avant le dernier (modèle et outils)", "avant_dernier"), ("Dernier appel : réflexion avant le premier mot", "reflexion_finale"), ("Dernier appel : écriture", "ecriture")):
        w(f"  {nom} : médiane {med([r[k] for r in R2])} s, {100 * sum(r[k] for r in R2) / S:.0f} % de la somme des durées")
    w(f"  Dont exécution des outils : médiane {med([r['outils_s'] for r in R2])} s, {100 * sum(r['outils_s'] for r in R2) / S:.1f} % de la somme.")
    w(f"  Réflexion dans la sortie du dernier appel : {100 * sum(r['rais'] for r in R2) / sum(r['sortie'] for r in R2):.0f} % des jetons ; débit du dernier appel {sum(r['sortie'] for r in R2) / sum(r['secondes_der'] for r in R2):.0f} jetons/s.")
    pl, np_ = [r for r in R2 if r["plafond"]], [r for r in R2 if not r["plafond"]]
    w(f"  Plafond atteint : {len(pl)} tours, durée médiane {med([r['total'] for r in pl])}, premier mot {med([r['premier'] for r in pl])}, appels {st.mean(r['n_appels'] for r in pl):.1f}, recherches avant le dernier {med([r['avant_dernier'] for r in pl])} s.")
    w(f"  Plafond non atteint : {len(np_)} tours, durée médiane {med([r['total'] for r in np_])}, premier mot {med([r['premier'] for r in np_])}, appels {st.mean(r['n_appels'] for r in np_):.1f}, recherches avant le dernier {med([r['avant_dernier'] for r in np_])} s.")
    w("")
    # Même décomposition, GLM v2v sur les neuves ; v2t sur les autres (pas de premier texte journalisé : estimation par les jetons).
    w("4. MÊME DÉCOMPOSITION, GLM")
    N = [i for i in jeux["neuves, v2v"]]
    r2 = []
    for i in N:
        a = R[i]["appels"]
        der = a[-1]
        ptx = der.get("premier_texte_s")
        if ptx is None:
            continue
        r2.append({"id": i, "total": R[i]["duree_s"], "avant": R[i]["duree_s"] - der["secondes"], "refl": ptx, "ecr": der["secondes"] - ptx, "premier": R[i]["duree_s"] - (der["secondes"] - ptx), "sortie": der.get("sortie") or 0, "secondes": der["secondes"], "rais": der.get("raisonnement") or 0})
    w(f"GLM Scaleway, neuves ({len(r2)} tours) : durée médiane {med([x['total'] for x in r2])} ; premier mot possible médian {med([x['premier'] for x in r2])} ; avant le dernier appel {med([x['avant'] for x in r2])} ; réflexion finale {med([x['refl'] for x in r2])} ; écriture {med([x['ecr'] for x in r2])} ; débit dernier appel {sum(x['sortie'] for x in r2) / sum(x['secondes'] for x in r2):.0f} jetons/s.")
    same = [L[x["id"]] for x in r2]
    w(f"Large 4, mêmes neuves : durée médiane {med([t['latence_s'] for t in same])} ; premier mot médian {med([t['premier_mot_s'] for t in same if t.get('premier_mot_s') is not None])} ; avant le dernier appel {med([t['appels'][-1]['debut_s'] for t in same])} ; réflexion finale {med([t['appels'][-1]['premier_texte_s'] for t in same if t['appels'][-1].get('premier_texte_s') is not None])} ; débit dernier appel {sum(t['appels'][-1]['sortie'] for t in same) / sum(t['appels'][-1]['secondes'] for t in same):.0f} jetons/s.")
    V = [i for i in jeux["v2t, 3 bancs"] if not R[i]["reecrit"] and R[i]["banc"] != "eco"]
    deb, sor, rai = [], [], []
    for i in V:
        der = [a for a in R[i]["appels"] if a.get("modele") in GLM]
        if der and der[-1].get("secondes"):
            deb.append(der[-1]["sortie"] / der[-1]["secondes"])
            sor.append(der[-1]["sortie"])
            rai.append(der[-1].get("raisonnement") or 0)
    w(f"GLM Mistral v2t, sans réécriture, {len(deb)} tours : débit médian du dernier appel {med(deb)} jetons/s ; sortie médiane {med(sor)} ; réflexion médiane {med(rai)}.")
    der4 = [L[i]["appels"][-1] for i in V]
    w(f"Large 4, mêmes tours : débit médian du dernier appel {med([a['sortie'] / a['secondes'] for a in der4 if a['secondes']])} jetons/s ; sortie médiane {med([a['sortie'] for a in der4])} ; réflexion médiane {med([a.get('raisonnement') or 0 for a in der4])}.")
    # Jetons par seconde sur tous les appels Large 4.
    w("")
    w(f"Premier octet, Large 4 : max {max((a.get('premier_octet_s') or 0) for t in L.values() for a in t['appels'])} s ; plus long silence : {max((a.get('silence_max_s') or 0) for t in L.values() for a in t['appels'])} s.")
    w(f"Cache Large 4, appel par appel : {100 * sum(a.get('cache') or 0 for t in L.values() for a in t['appels'] if a.get('modele_rendu') == 'mistral-large-4') / sum(a.get('entree') or 0 for t in L.values() for a in t['appels'] if a.get('modele_rendu') == 'mistral-large-4'):.0f} % de l'entrée ; appels à cache nul {sum(1 for t in L.values() for a in t['appels'] if a.get('modele_rendu') == 'mistral-large-4' and not a.get('cache'))} sur {sum(1 for t in L.values() for a in t['appels'] if a.get('modele_rendu') == 'mistral-large-4')}.")

    (ch.ICI / "cout_vitesse.txt").write_text("\n".join(lignes) + "\n")
    (ch.ICI / "cout_vitesse.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print("\n".join(lignes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
