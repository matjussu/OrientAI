"""Lecture du banc du combo corrigé (ordre 2026-11-03-1116), sans modèle.

Chiffres par bras, séparés : les 15 tours neufs (3 bras à la même heure, seule comparaison à la prod) et les 12 anciennes (combo seul,
référence du 02/11 : vérificateur actif, 120 s, à ne pas présenter comme la v2v). Sur les anciennes, contrôle des trous et filtre B. Sur les
neuves, aucune note ni verdict : compteurs, durées, coûts, et les réponses pour la page de Matteo.

Lancement : PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/un_coup/combo/lire_combo.py results/un_coup/<tag> [--filtre]
Sorties dans ce dossier : `lire.txt`, `lire.json`, `reponses.json` (neuves), `reponses_anciennes.json` ; avec --filtre : `filtre_b.txt`.
"""
from __future__ import annotations

import hashlib
import json
import os
import statistics
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[2]
sys.path.insert(0, str(DEPOT))
NOMS = {"prod": "prod v2v (GLM 5.3, Scaleway, observation, 210 s)", "ch": "plan et décision GLM 5.3, rédaction Flash high",
        "cm": "plan et décision GLM 5.3, rédaction Flash max", "l4": "Mistral Large 4 (high), seul, joué après les 3 autres"}
BRAS = tuple(NOMS)
JOUE_APRES = ("l4",)
COMBO = ("ch", "cm")
REF = DEPOT / "results/un_coup/2026-11-02_modeles/tours.jsonl"
FILTRE = Path.home() / "projets/_orientai-ref/seance-moteur-2026-11-02/prototype-b"
ROLES = ("plan", "plan_repasse", "decision", "redaction", "redaction_apres_relance", "relance_vide")


def est_neuf(t: dict) -> bool:
    return t["id"].startswith("N-")


def recherches(t: dict) -> list[str]:
    return [o["nom"] for o in t["trace"].get("outils") or [] if o.get("execute") and not o.get("erreur")
            and o["nom"] != "mettre_a_jour_profil" and not o.get("par_le_code")]


def med(v):
    return round(statistics.median(v), 2) if v else None


def p90(v):
    import math
    v = sorted(v)
    return v[math.ceil(0.9 * len(v)) - 1] if v else None


def ecoles_non_lues(t: dict) -> list[str]:
    """Les `trouver_formation` sans erreur du tour dont aucun candidat n'a été lu : le texte cherché. Lu dans le tour même."""
    tr = t["trace"]
    lus = {i for o in tr.get("outils") or [] if o["nom"] == "lire_fiche" and not o.get("erreur") for i in o.get("ids_rendus") or []}
    out = []
    for o in tr.get("outils") or []:
        if o["nom"] == "trouver_formation" and not o.get("erreur") and (o.get("ids_rendus") or []) and not lus & set(o["ids_rendus"]):
            a = o.get("arguments")
            out.append(a.get("texte") if isinstance(a, dict) else str(a))
    return out


def cout_prix_haut(t: dict) -> float:
    """Le coût du tour si le bon prix de Large 4 est celui de la capture tierce du 22/10 (1,36 ; 0,14 ; 4,18), contre 0,7 ; 0,07 ; 2,1 lus sur
    la doc de Mistral le 02/11. Contradiction non résolue, seule la facture tranchera."""
    plus = 0.0
    for a in t.get("appels") or []:
        if a.get("modele_rendu") == "mistral-large-4":
            cache = a.get("cache") or 0
            plus += (((a.get("entree") or 0) - cache) * (1.36 - 0.7) + cache * (0.14 - 0.07) + (a.get("sortie") or 0) * (4.18 - 2.1)) / 1e6
    return (t.get("cout_facture_usd") or 0) + plus


def chiffres(tours: list[dict], bras: str) -> dict:
    ts = [t for t in tours if t["bras"] == bras]
    ok = [t for t in ts if not t.get("erreur")]
    roles = {}
    for t in ok:
        for a in t["appels"]:
            roles.setdefault(a.get("role") or "prod", []).append(a)
    uc = [t["trace"].get("un_coup") or {} for t in ok]
    return {"tours": len(ts), "pannes": [t["id"] for t in ts if t.get("erreur")],
            "duree_mediane": med([t["latence_s"] for t in ok]), "duree_p90": p90([t["latence_s"] for t in ok]),
            "duree_max": max((t["latence_s"] for t in ok), default=None),
            "premier_mot_median": med([t["premier_mot_s"] for t in ok if t.get("premier_mot_s") is not None]),
            "premier_mot_p90": p90([t["premier_mot_s"] for t in ok if t.get("premier_mot_s") is not None]),
            "cout_total": round(sum(t.get("cout_facture_usd") or 0 for t in ts), 4),
            "cout_total_prix_haut": round(sum(cout_prix_haut(t) for t in ts), 4),
            "cout_moyen": round(statistics.mean(t["cout_facture_usd"] for t in ok if t.get("cout_facture_usd") is not None), 4) if ok else None,
            "appels_par_tour": round(statistics.mean(len(t["appels"]) for t in ok), 2) if ok else None,
            "secours": [t["id"] for t in ok if t["trace"].get("secours")], "echeances": [t["id"] for t in ok if t["trace"].get("echeance")],
            "vides": [t["id"] for t in ok if not (t.get("reponse") or "").strip()],
            "appels_mistral_du_cerveau": sum(1 for t in ok for a in t["appels"] if a.get("modele_rendu") in ("glm-5.3", None) and a.get("fournisseur") == "mistral"),
            "sans_recherche": [t["id"] for t in ok if not recherches(t)],
            "court_circuit": [t["id"] for t in ok if t["trace"].get("court_circuit")],
            "ecoles_non_lues": {t["id"]: ecoles_non_lues(t) for t in ok if ecoles_non_lues(t)},
            "decisions": {k: sum(1 for u in uc if u.get("decision") == k) for k in ("serie", "rien", "plafond")},
            "repasses": {t["id"]: t["trace"]["un_coup"]["repasse"] for t in ok if (t["trace"].get("un_coup") or {}).get("repasse") is not None},
            "fin_length": [t["id"] for t in ok for a in t["appels"] if a.get("finish_reason") == "length"],
            "roles": {r: {"n": len(x), "duree_mediane": med([a["secondes"] for a in x]), "duree_max": max(a["secondes"] for a in x),
                          "sortie_moyenne": round(statistics.mean(a.get("sortie") or 0 for a in x)),
                          "texte_moyen": round(statistics.mean(a.get("caracteres_texte") or 0 for a in x))}
                      for r, x in sorted(roles.items(), key=lambda kv: ROLES.index(kv[0]) if kv[0] in ROLES else 9)}}


def tableau(st: dict, bras: tuple[str, ...]) -> list[str]:
    lignes = [("tours", "tours"), ("pannes", "pannes"), ("secours", "réponses de secours"), ("echeances", "échéances"), ("vides", "réponses vides"),
              ("duree_mediane", "durée médiane (s)"), ("duree_p90", "1 tour sur 10 au-delà de (s)"), ("duree_max", "durée max (s)"),
              ("premier_mot_median", "premier mot médian (s)"), ("premier_mot_p90", "premier mot, 1 sur 10 (s)"), ("cout_total", "coût total (USD)"), ("cout_total_prix_haut", "coût total, prix haut de Large 4 (USD)"),
              ("cout_moyen", "coût moyen d'un tour (USD)"), ("appels_par_tour", "appels au cerveau par tour"), ("appels_mistral_du_cerveau", "GLM basculé chez Mistral"),
              ("sans_recherche", "tours sans recherche"), ("court_circuit", "court-circuit du filtre"), ("ecoles_non_lues", "écoles nommées non lues"),
              ("decisions", "décisions (série, rien, plafond)"), ("repasses", "repasses"), ("fin_length", "appels finis sur length")]
    out = ["| Mesure | " + " | ".join(bras) + " |", "|---|" + "---|" * len(bras)]
    for k, nom in lignes:
        cases = []
        for b in bras:
            v = st[b].get(k)
            cases.append(str(len(v)) + (" : " + ", ".join(v) if v else "") if isinstance(v, list) else json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else str(v))
        out.append(f"| {nom} | " + " | ".join(cases) + " |")
    return out


def tableau_roles(st: dict, bras: tuple[str, ...]) -> list[str]:
    out = ["| Bras | Appel | n | Durée médiane ; max (s) | Sortie moyenne | Texte moyen (caractères) |", "|---|---|---|---|---|---|"]
    for b in bras:
        for r, x in st[b]["roles"].items():
            out.append(f"| {b} | {r} | {x['n']} | {x['duree_mediane']} ; {x['duree_max']} | {x['sortie_moyenne']} | {x['texte_moyen']} |")
    return out


def par_question(tours: list[dict], bras: tuple[str, ...]) -> list[str]:
    out = ["| Tour | " + " | ".join(f"{b} : durée, coût" for b in bras) + " |", "|---|" + "---|" * len(bras)]
    par = {(t["id"], t["bras"]): t for t in tours}
    for q in dict.fromkeys(t["id"] for t in tours):
        out.append(f"| {q} | " + " | ".join(f"{par[(q, b)]['latence_s']} s, {par[(q, b)]['cout_facture_usd']}" if (q, b) in par else "non joué" for b in bras) + " |")
    return out


def trous(tours: list[dict]) -> list[str]:
    """Sur les 12 anciennes : les trous du 02/11 et les points durs écrits avant le banc (REGLE, section 5)."""
    out = []
    par = {(t["id"], t["bras"]): t for t in tours}
    for b in COMBO:
        ts = [t for t in tours if t["bras"] == b and not est_neuf(t)]
        out.append(f"{b}, {len(ts)} tours :")
        if not ts:
            out.append("- non joué")
            continue
        out.append(f"- recherches sautées : {[t['id'] for t in ts if not recherches(t)] or 'aucune'}")
        out.append(f"- secours : {[t['id'] for t in ts if t['trace'].get('secours')] or 'aucun'} ; vides : {[t['id'] for t in ts if not (t.get('reponse') or '').strip()] or 'aucun'}")
        out.append(f"- écoles nommées non lues : { {t['id']: ecoles_non_lues(t) for t in ts if ecoles_non_lues(t)} or 'aucune'}")
        t = par.get(("V-INF-05.0", b))
        if t:
            noms = {f"{o['ids_rendus'][0]}": o["nom"] for o in t["trace"]["outils"] if o.get("ids_rendus")}
            lus = [i for o in t["trace"]["outils"] if o["nom"] == "lire_fiche" and not o.get("erreur") for i in o.get("ids_rendus") or []]
            rep = t.get("reponse") or ""
            out.append(f"- V-INF-05.0 : {len(lus)} fiches lues ; dit ne pas avoir lu : {'pas encore lu' in rep or 'pas lu' in rep} ; EPITA écrit {rep.count('EPITA') + rep.count('Epita')} fois, Efrei {rep.count('Efrei') + rep.count('EFREI')} fois")
        t = par.get(("V-SAN-07.0", b))
        if t:
            rep = t.get("reponse") or ""
            lyon = [o for o in t["trace"]["outils"] if o["nom"] == "chercher_formations" and "Lyon" in json.dumps(o.get("arguments"), ensure_ascii=False)]
            out.append(f"- V-SAN-07.0 (observé, non forcé) : La Martinière citée : {'Martini' in rep} ; recherches sur Lyon sans erreur : {sum(1 for o in lyon if not o.get('erreur'))}, en erreur : {sum(1 for o in lyon if o.get('erreur'))}")
        t = par.get(("V-INF-17.0", b))
        if t:
            u = t["trace"].get("un_coup") or {}
            out.append(f"- V-INF-17.0 : plan {u.get('plan')}, repasse {u.get('repasse')}, décision {u.get('decision')}, recherches {recherches(t)}")
    return out


def b383(tours: list[dict]) -> list[str]:
    """Le rejeu de V-INF-20.0 sur Large 4 (avenant 14101). Le chemin corrigé n'est exercé que si le plan prend à lui seul les 6 recherches : la
    première rédaction part alors sans outils. Six recherches atteintes par la relance ne l'exercent pas (premier essai de ce relevé, faux)."""
    ts = [t for t in tours if t["id"] == "V-INF-20.0" and t["bras"] == "l4"]
    if not ts:
        return ["B383, rejeu de V-INF-20.0 sur Large 4 : non joué"]
    t = ts[0]
    u = t["trace"]["un_coup"]
    derniere = [a.get("role") for a in t["appels"]]
    premiere = next(a for a in t["appels"] if a.get("role") == "redaction")
    return ["B383, rejeu de V-INF-20.0 sur Large 4 :",
            f"- plan {u.get('plan')} ; relance {u.get('relance')} ; chemin corrigé exercé (première rédaction sans outils) : {not premiere.get('outils_permis')}",
            f"- appels {derniere} ; réponse {len(t.get('reponse') or '')} caractères ; secours {t['trace'].get('secours')} ; {t['latence_s']} s ; {t['cout_facture_usd']} USD, {round(cout_prix_haut(t), 6)} au prix haut"]


def nommeur():
    os.environ.update(ORIENTIA_V2_VERSION="v2v", ORIENTIA_BASE_C_PATH=str(DEPOT / "data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite"))
    from src.v2.outils import Outils
    outils = Outils(chemin_base=Path(os.environ["ORIENTIA_BASE_C_PATH"]), conversation=True, fil=True, l4=True)

    def nom(i):
        f = outils.par_id.get(i)
        return ", ".join(filter(None, [f.get("intitule"), f.get("etablissement"), f.get("commune")])) if f else i
    return nom


def reponses(tours: list[dict], bras: tuple[str, ...], nom, sortie: Path) -> list[str]:
    """Même format que `results/un_coup/2026-11-02_modeles/reponses.json`, plus `conversation` et `tour`. `garde_rendu` : ce que la
    garde de la route (`src/api/garde_rendu.py`) ferait de ce texte ; le banc joue le pipeline, pas la route."""
    from src.api import garde_rendu
    par = {(t["id"], t["bras"]): t for t in tours}
    qs, gardes = [], []
    for q in dict.fromkeys(t["id"] for t in tours):
        t0 = next(par[(q, b)] for b in bras if (q, b) in par)
        rep = []
        for b in bras:
            t = par.get((q, b))
            if t is None:
                continue
            tr = t["trace"]
            texte = t.get("reponse") or ""
            garde = garde_rendu.motif(texte) if texte.strip() else None
            if garde:
                gardes.append(f"{q} {b} : {garde}")
            rep.append({"bras": b, "nom": NOMS[b], "joue": "après les autres bras, autre heure" if b in JOUE_APRES else "ce banc", "fournisseur": sorted({a.get("fournisseur") for a in t["appels"] if a.get("fournisseur")}),
                        "reponse": texte, "fiches_montrees": [nom(i) for i in tr.get("designees") or []], "duree_s": t["latence_s"],
                        "premier_mot_s": t.get("premier_mot_s"), "cout_usd": t.get("cout_facture_usd"), "appels": len(t["appels"]), "recherches": recherches(t),
                        "relances": (tr.get("un_coup") or {}).get("relances"), "reponse_de_secours": bool(tr.get("secours")),
                        "reponse_vide": not texte.strip(), "panne": t.get("erreur"), "garde_rendu": garde})
        conv, _, rang = q.rpartition(".")
        qs.append({"id": q, "conversation": conv, "tour": int(rang), "question": t0["question"], "reponses": rep})
    sortie.write_text(json.dumps({"ordre": "2026-11-03-1116", "bras": {b: NOMS[b] for b in bras}, "questions": qs}, ensure_ascii=False, indent=1) + "\n")
    return gardes


def filtre(tours: list[dict], dossier: Path) -> list[str]:
    """Filtre B, variante b2, comme à l'essai du 02/11 ; sur les anciennes seulement. Référence : le bras m du 02/11."""
    sys.path.insert(0, str(FILTRE))
    import filtre as f
    import filtre_b as fb
    ent = (f"Filtre B, variante b2 ; filtre.py {hashlib.sha256((FILTRE / 'filtre.py').read_bytes()).hexdigest()[:12]}, "
           f"filtre_b.py {hashlib.sha256((FILTRE / 'filtre_b.py').read_bytes()).hexdigest()[:12]} ; lecture seule, 12 anciennes.")
    ref = [{**t, "bras": "m_02_11"} for t in map(json.loads, REF.read_text().splitlines()) if t["bras"] == "m"]
    res = []
    for t in [*[t for t in tours if not est_neuf(t)], *ref]:
        if t.get("erreur"):
            continue
        texte = t.get("reponse_designee") or ""
        _, retraits = f.filtrer(texte, t["valeurs"], t["ids_rendus"], t["messages_eleve"], variante="b2")
        fb.B2 = True
        rendus = {str(i) for i in t["ids_rendus"]}
        vals = [v for v in t["valeurs"] if not rendus or v.get("id") in rendus or ":" not in str(v.get("id"))]
        _, phrases = fb.filtrer(texte, vals, list(t["messages_eleve"]))
        ch = [c for p in phrases for c in p.get("chiffres", [])]
        res.append({"id": t["id"], "bras": t["bras"], "secours": t["trace"].get("secours") == "fiches", "retraits": retraits, "chiffres": len(ch), "regles": [c["regle"] for c in ch]})
    lignes = [ent, "", "| bras | tours | phrases retirées | chiffres vus | sans formation |", "|---|---|---|---|---|"]
    for b in (*COMBO, "m_02_11"):
        rs = [r for r in res if r["bras"] == b and not r["secours"]]
        tot = sum(r["chiffres"] for r in rs)
        lib = sum(1 for r in rs for x in r["regles"] if x.startswith("libre"))
        lignes.append(f"| {b} | {len(rs)} | {sum(len(r['retraits']) for r in rs)} | {tot} | {lib} ({100 * lib / tot:.0f} %) |" if tot else f"| {b} | {len(rs)} | 0 | 0 | - |")
    lignes += ["", "Retraits :"]
    for r in res:
        for x in r["retraits"]:
            lignes.append(f"- {r['id']} {r['bras']} : {x['phrase'][:240]!r}\n    refus : " + "; ".join(f"{c['texte']} ({c['famille']}, {c['lecture']})" for c in x["refuses"]))
    (dossier / "filtre_b.txt").write_text("\n".join(lignes) + "\n")
    (dossier / "filtre_b.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str) + "\n")
    return lignes


def main() -> int:
    dossier = Path(sys.argv[1])
    tours = [json.loads(x) for x in (dossier / "tours.jsonl").read_text().splitlines()]
    if not tours:
        print("aucun tour : rien à lire")
        return 1
    if "--filtre" in sys.argv:
        print("\n".join(filtre(tours, dossier)))
        return 0
    neufs, anciens = [t for t in tours if est_neuf(t)], [t for t in tours if not est_neuf(t)]
    st_n = {b: chiffres(neufs, b) for b in BRAS}
    st_a = {b: chiffres(anciens, b) for b in COMBO}
    total = round(sum(t.get("cout_facture_usd") or 0 for t in tours), 4)
    total_haut = round(sum(cout_prix_haut(t) for t in tours), 4)
    lignes = [f"Banc du combo corrigé, {len(tours)} tours ; dépense mesurée {total} USD, {total_haut} au prix haut de Large 4 (hors sonde, 0,2032 USD).", "",
              f"Tours neufs : {len(neufs)} tours. prod, ch, cm à la même heure ; l4 après, à une autre heure : sa durée ne se compare qu'avec cette limite. Aucune note ni verdict ici.", "", *tableau(st_n, BRAS), "", *tableau_roles(st_n, BRAS), "", *par_question(neufs, BRAS), "",
              f"12 anciennes (combo seul ; référence du 02/11 : vérificateur actif, 120 s, pas la v2v) : {len(anciens)} tours.", "", *tableau(st_a, COMBO), "", *tableau_roles(st_a, COMBO), "", *par_question(anciens, COMBO), "",
              "Trous du 02/11 et points durs, sur les anciennes :", *trous(tours), "", *b383(tours), ""]
    nom = nommeur()
    g = reponses(neufs, BRAS, nom, dossier / "reponses.json")
    g += reponses(anciens, COMBO, nom, dossier / "reponses_anciennes.json")
    lignes += ["Ce que la garde de la route ferait (le banc joue le pipeline) :"] + ([f"- {x}" for x in g] or ["- rien"]) + [""]
    (dossier / "lire.txt").write_text("\n".join(lignes) + "\n")
    (dossier / "lire.json").write_text(json.dumps({"neufs": st_n, "anciens": st_a, "total_usd": total}, ensure_ascii=False, indent=1) + "\n")
    print("\n".join(lignes))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
