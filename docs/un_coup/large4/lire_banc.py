"""Lecture d'un journal du lanceur Large 4 (`src/un_coup/banc_large4.py`), sans modèle : chiffres, puis les réponses au format de `reponses.json`, avec le texte
que voit l'élève (garde de rendu de la route, identifiants retirés comme le front). Aucune note, aucun verdict : c'est la lecture de Matteo.

La référence, copiée à l'octet, aucune prod rejouée : recette v2t du 30/10 (`results/multiversion/2026-10-30_recette_v2t/`, GLM 5.3 chez Mistral, vérificateur
actif, 120 s, premier passage) ; pour les 15 neuves, `prod` du banc du 03/11 (v2v, Scaleway, observation, 210 s). Son nom est écrit sur chaque réponse.

Lancement : PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/un_coup/large4/lire_banc.py results/un_coup/<tag> [--sans-reference]
Sorties dans ce dossier : `lire.txt`, `lire.json`, `reponses.json`.
"""
from __future__ import annotations

import json
import math
import os
import statistics
import sys
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(DEPOT))
from src.un_coup import banc_large4 as bl  # noqa: E402

REC = DEPOT / "results/multiversion/2026-10-30_recette_v2t"
COMBO = DEPOT / "results/un_coup/2026-11-03_combo/tours.jsonl"
NOMS = {"bh": "Large 4, boucle de la prod, high", "bm": "Large 4, boucle de la prod, medium", "ah": "Large 4, prototype A, high",
        "am": "Large 4, prototype A, plan high, rédaction medium", "ref_v2t": "référence : recette v2t du 30/10 (GLM 5.3 chez Mistral, vérificateur actif, 120 s)",
        "ref_prod": "référence : prod v2v du 03/11 (GLM 5.3 chez Scaleway, observation, 210 s)"}


def med(v):
    return round(statistics.median(v), 2) if v else None


def p90(v):
    v = sorted(v)
    return v[math.ceil(0.9 * len(v)) - 1] if v else None


def recherches(t: dict) -> list[str]:
    return [o["nom"] for o in (t.get("trace") or {}).get("outils") or [] if o.get("execute") and not o.get("erreur") and o["nom"] != "mettre_a_jour_profil" and not o.get("par_le_code")]


def references() -> dict[str, dict]:
    """Par identifiant de tour, la réponse de référence et ses chiffres. Texte à l'octet ; le texte élève se calcule ensuite comme pour le banc."""
    out = {}
    for nom in ("v2t__vertical.jsonl", "v2t__lot_v2.jsonl"):
        for ligne in open(REC / nom):
            t = json.loads(ligne)
            tr = t.get("trace") or {}
            out[f"{t['id']}.{t['turn']}"] = {"bras": "ref_v2t", "reponse": t.get("answer") or "", "duree_s": t.get("latency_s"), "cout_usd": t.get("cout_facture_usd"),
                                             "secours": bool(tr.get("secours")), "panne": t.get("error"), "designees": tr.get("designees") or [], "recherches": recherches(t), "trace": tr, "fournisseur": ["mistral"]}
    for c in json.loads((REC / "reponses_recette_eco_v2t.json").read_text())["conversations"]:
        for k, x in enumerate(c["tours"]):
            out[f"{c['id']}.{k}"] = {"bras": "ref_v2t", "reponse": x.get("reponse") or "", "duree_s": x.get("latence_s"), "cout_usd": x.get("cout_facture_usd"), "secours": bool(x.get("echeance")),
                                     "panne": x.get("erreur"), "designees": x.get("designees") or [], "recherches": [o.get("nom") for o in x.get("outils") or [] if o.get("nom") != "mettre_a_jour_profil"], "trace": {}, "fournisseur": ["mistral"]}
    for ligne in open(COMBO):
        t = json.loads(ligne)
        if t["bras"] == "prod":
            tr = t.get("trace") or {}
            out[t["id"]] = {"bras": "ref_prod", "reponse": t.get("reponse") or "", "duree_s": t.get("latence_s"), "cout_usd": t.get("cout_facture_usd"), "secours": bool(tr.get("secours")),
                            "panne": t.get("erreur"), "designees": tr.get("designees") or [], "recherches": recherches(t), "trace": tr, "fournisseur": sorted({a.get("fournisseur") for a in t.get("appels") or [] if a.get("fournisseur")})}
    return out


def chiffres(ts: list[dict]) -> dict:
    ok = [t for t in ts if not t.get("erreur")]
    hors_court = [t for t in ok if not t["trace"].get("court_circuit")]
    lat = [t["latence_s"] for t in hors_court]
    roles = {}
    for t in hors_court:
        for a in t["appels"]:
            roles.setdefault(a.get("role") or "?", []).append(a)
    cout = lambda p: round(sum(bl.cout_ue(t, p) or 0 for t in ts), 4)  # noqa: E731
    return {"tours": len(ts), "court_circuit": len(ok) - len(hors_court), "pannes": [t["id"] for t in ts if t.get("erreur")], "vides": [t["id"] for t in ok if not (t.get("reponse") or "").strip()],
            "secours": [t["id"] for t in ok if t["trace"].get("secours")], "echeances": [t["id"] for t in ok if t["trace"].get("echeance")],
            "duree_mediane": med(lat), "duree_p90": p90(lat), "duree_max": max(lat, default=None), "premier_mot_median": med([t["premier_mot_s"] for t in hors_court if t.get("premier_mot_s") is not None]),
            "cout_doc": round(sum(t.get("cout_facture_usd") or 0 for t in ts), 4), "cout_doc_ue": cout(bl.PRIX_DOC), "cout_catalogue_ue": cout(bl.PRIX_CATALOGUE),
            "cout_moyen_doc_ue": round(cout(bl.PRIX_DOC) / max(1, len(hors_court)), 4), "cout_moyen_catalogue_ue": round(cout(bl.PRIX_CATALOGUE) / max(1, len(hors_court)), 4),
            "appels_par_tour": round(statistics.mean(len(t["appels"]) for t in hors_court), 2) if hors_court else None, "recherches_par_tour": round(statistics.mean(len(recherches(t)) for t in hors_court), 2) if hors_court else None,
            "sans_recherche": [t["id"] for t in hors_court if not recherches(t)], "plafond_atteint": [t["id"] for t in hors_court if t["trace"].get("plafond_atteint")],
            "fin_length": [t["id"] for t in hors_court for a in t["appels"] if a.get("finish_reason") == "length"], "motif_garde": [t["id"] for t in ok if bl.texte_eleve(t.get("reponse") or "", t["trace"])[1]],
            "identifiants_dans_le_texte": [t["id"] for t in ok if bl.sans_identifiants(t.get("reponse") or "") != (t.get("reponse") or "")], "sans_fiche_montree": [t["id"] for t in hors_court if not t["trace"].get("designees")],
            "premier_octet_max": max((a.get("premier_octet_s") or 0 for t in hors_court for a in t["appels"]), default=None), "silence_max": max((a.get("silence_max_s") or 0 for t in hors_court for a in t["appels"]), default=None),
            "rss_max_mo": max((t.get("rss_mo") or 0 for t in ts), default=None), "ram_min_mo": min((t.get("ram_dispo_mo") or 10 ** 9 for t in ts), default=None),
            "roles": {r: {"n": len(x), "duree_mediane": med([a["secondes"] for a in x]), "duree_max": max(a["secondes"] for a in x), "entree_moyenne": round(statistics.mean(a.get("entree") or 0 for a in x)),
                          "cache_moyen": round(statistics.mean(a.get("cache") or 0 for a in x)), "sortie_moyenne": round(statistics.mean(a.get("sortie") or 0 for a in x))} for r, x in roles.items()}}


def nommeur():
    os.environ.update(ORIENTIA_V2_VERSION="v2v", ORIENTIA_BASE_C_PATH=str(DEPOT / "data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite"))
    from src.v2.outils import Outils
    outils = Outils(chemin_base=Path(os.environ["ORIENTIA_BASE_C_PATH"]), conversation=True, fil=True, l4=True)

    def nom(i):
        f = outils.par_id.get(i)
        return ", ".join(filter(None, [f.get("intitule"), f.get("etablissement"), f.get("commune")])) if f else i
    return nom, outils.par_id


def main() -> int:
    dossier = Path(sys.argv[1])
    refs = {} if "--sans-reference" in sys.argv else references()
    tours = bl.lire_journal(dossier / "tours.jsonl")
    bras = tuple(dict.fromkeys(t["bras"] for t in tours))
    stats = {b: chiffres([t for t in tours if t["bras"] == b]) for b in bras}
    bancs = sorted({t.get("banc") for t in tours if t.get("banc")})
    if len(bancs) > 1:
        for banc in bancs:
            stats[f"banc {banc}"] = chiffres([t for t in tours if t.get("banc") == banc])
    nom, par_id = nommeur()
    qs = []
    par = {(t["id"], t["bras"]): t for t in tours}
    for q in dict.fromkeys(t["id"] for t in tours):
        t0 = next(par[(q, b)] for b in bras if (q, b) in par)
        rep = []
        for b in bras:
            t = par.get((q, b))
            if t is None:
                continue
            tr = t.get("trace") or {}
            texte, garde = bl.texte_eleve(t.get("reponse") or "", tr, par_id)
            rep.append({"bras": b, "nom": NOMS.get(b, b), "joue": "ce banc", "fournisseur": sorted({a.get("fournisseur") for a in t["appels"] if a.get("fournisseur")}), "reponse": texte,
                        "fiches_montrees": [nom(i) for i in tr.get("designees") or []], "duree_s": t["latence_s"], "premier_mot_s": t.get("premier_mot_s"), "cout_usd": t.get("cout_facture_usd"),
                        "cout_usd_catalogue_ue": round(bl.cout_ue(t) or 0, 6), "appels": len(t["appels"]), "recherches": recherches(t), "relances": (tr.get("un_coup") or {}).get("relances"),
                        "reponse_de_secours": bool(tr.get("secours")), "reponse_vide": not texte.strip(), "panne": t.get("erreur"), "garde_rendu": garde})
        r = refs.get(q)
        if r:
            texte, garde = bl.texte_eleve(r["reponse"], r["trace"], par_id)
            rep.append({"bras": r["bras"], "nom": NOMS[r["bras"]], "joue": "référence, copiée, non rejouée", "fournisseur": r["fournisseur"], "reponse": texte, "fiches_montrees": [nom(i) for i in r["designees"]],
                        "duree_s": r["duree_s"], "premier_mot_s": None, "cout_usd": r["cout_usd"], "cout_usd_catalogue_ue": None, "appels": None, "recherches": r["recherches"], "relances": None,
                        "reponse_de_secours": r["secours"], "reponse_vide": not texte.strip(), "panne": r["panne"], "garde_rendu": garde})
        conv, _, rang = q.rpartition(".")
        pas_relire = bl.raison_de_ne_pas_relire(q, bool((t0.get("trace") or {}).get("court_circuit")))
        qs.append({"id": q, "conversation": conv, "tour": int(rang), "banc": t0.get("banc"), "question": t0["question"], "a_relire": pas_relire is None, "raison_de_ne_pas_relire": pas_relire, "reponses": rep})
    court_ref = {i for i, r in refs.items() if r["trace"].get("court_circuit")}
    joues = {q["id"] for q in qs}
    ecarts = bl.ecarts_de_routage({t["id"] for t in tours if (t.get("trace") or {}).get("court_circuit")}, court_ref & joues) if refs else {}
    stats["relecture"] = {"a_relire": sum(q["a_relire"] for q in qs), "a_ne_pas_relire": sum(not q["a_relire"] for q in qs), "ecarts_de_routage_avec_la_recette": ecarts}
    (dossier / "reponses.json").write_text(json.dumps({"ordre": "2026-11-03-1644", "bras": {b: NOMS.get(b, b) for b in (*bras, *sorted({r["bras"] for r in refs.values()}))}, "questions": qs}, ensure_ascii=False, indent=1) + "\n")
    (dossier / "lire.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1) + "\n")
    lignes = [f"{len(tours)} tours ; {len(bras)} montage(s) : {bras}", "Coûts estimés par jetons, pas la facture. Prix doc : 0,7 ; 0,07 ; 2,1. Catalogue : 1,36 ; 0,14 ; 4,18 (tiers, non confirmé). UE : +10 % sur tout, supposé. Aucun verdict ici.", ""]
    lignes += [f"Relecture : {json.dumps(stats.pop('relecture'), ensure_ascii=False)}", ""]
    for b, s in stats.items():
        lignes.append(f"== {b} : {NOMS.get(b, '')}")
        for k, v in s.items():
            if k == "roles":
                for r, x in v.items():
                    lignes.append(f"  {r}: {json.dumps(x, ensure_ascii=False)}")
            else:
                lignes.append(f"  {k}: {len(v)} : {', '.join(v)}" if isinstance(v, list) and v else f"  {k}: {0 if isinstance(v, list) else v}")
        lignes.append("")
    lignes.append("Par tour : " + " ".join(b for b in bras))
    for q in dict.fromkeys(t["id"] for t in tours):
        lignes.append(f"  {q:24} " + " | ".join((f"{par[(q, b)]['latence_s']:6.1f} s {len(par[(q, b)]['appels'])}a {len(recherches(par[(q, b)]))}r {par[(q, b)]['cout_facture_usd'] or 0:.4f} {len(par[(q, b)].get('reponse') or ''):5}c {len((par[(q, b)]['trace'] or {}).get('designees') or []):2}f" if (q, b) in par else "non joué") for b in bras))
    (dossier / "lire.txt").write_text("\n".join(lignes) + "\n")
    print("\n".join(lignes))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
