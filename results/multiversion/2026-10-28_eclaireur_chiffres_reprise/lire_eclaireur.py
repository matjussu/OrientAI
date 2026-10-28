"""Lecture de l'éclaireur des chiffres désignés sur les 24 tours : 1er passage (5 tours) et reprise (19 tours). Celle du
1er passage (`../2026-10-28_eclaireur_chiffres/lire_eclaireur.py`, écrite avant son premier appel), étendue aux deux
dossiers (REGLE.md de la reprise, point 4) ; chaque tour porte sa partie. 0 USD.

Sorties dans ce dossier :
- `lecture.json` : mesures automatiques 1, 2, 4 (comptes), 7 et 8, par tour et au total, v2r9 contre v2r ;
- `a_relire_releves.md` : mesure 3 (B259), chaque phrase relevée au 1er brouillon et chaque phrase retirée ;
- `a_relire_valeurs.md` : mesures 4 et 5 (B258, B257), chaque jeton de valeur et chaque relevé de même proposition ;
- `a_relire_pertinence.md` : mesure 6, chaque chiffre rendu (v2r9) et chaque chiffre adossé (v2r), avec la question ;
- `trois_reponses.md` : mesure 9, les 3 tours choisis avant lecture, v2r9 et v2r côte à côte.

Usage : .venv/bin/python results/multiversion/2026-10-28_eclaireur_chiffres/lire_eclaireur.py
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
from src.v2 import chiffres as ch  # noqa: E402

REF = RACINE / "results/multiversion/2026-10-28_recette_v2r"
PREMIER = RACINE / "results/multiversion/2026-10-28_eclaireur_chiffres"
IDS = ("V-INF-02 V-INF-03 V-INF-05 V-INF-10 V-INF-11 V-INF-12 V-INF-14 V-INF-16 V-INF-21 V-MAT-02 V-MAT-04 V-SAN-04 "
       "V-SAN-12 V-SAN-19 V-SAN-20 PIE-02").split()
COUT = {("V-INF-05", 0), ("V-INF-05", 1), ("V-INF-16", 0)}
TROIS = [("V-INF-11", 0), ("V-SAN-19", 1), ("V-INF-05", 1)]
RELEVES = ("chiffres_libres", "jetons_invalides", "lieux_concurrents", "valeurs_hors_phrase")


def charger(dossier: Path, version: str) -> dict:
    out = {}
    for banc in ("vertical", "lot_v2"):
        p = dossier / f"{version}__{banc}.jsonl"
        if p.exists():
            for ligne in p.read_text(encoding="utf-8").splitlines():
                x = json.loads(ligne)
                if x.get("id") in IDS:
                    out[(x["id"], x.get("turn") or 0)] = x
    return out


def mots(t: str) -> int:
    return len(re.findall(r"\w+", (t or "").split("\nSources :")[0]))


def formes(texte: str) -> dict:
    return {"valeur_dans_la_phrase": len(ch.VALEUR.findall(texte or "")), "jeton_de_fiche": len(ch.JETON.findall(texte or "")),
            "fourchette": len(ch.PLAGE.findall(texte or ""))}


def main() -> int:
    premier, reprise = charger(PREMIER, "v2r9"), charger(ICI, "v2r9")
    partie = {**{c: "1er passage" for c in premier}, **{c: "reprise" for c in reprise}}
    neuf, ref = {**premier, **reprise}, charger(REF, "v2r")
    par_tour, releves_md, valeurs_md, pertinence_md = [], [], [], []
    for cle in sorted(neuf):
        x = neuf[cle]
        t = x.get("trace") or {}
        b = [y for y in (t.get("brouillons") or []) if y]
        v1 = (t.get("verifications") or [{}])[0] if t.get("verifications") else {}
        rel = {k: v1.get(k) or [] for k in RELEVES}
        seul_b258 = bool(rel["valeurs_hors_phrase"]) and not any(rel[k] for k in RELEVES if k != "valeurs_hors_phrase")
        fin = (t.get("verification_finale") or {})
        rendus = [c for c in fin.get("adosses") or [] if c.get("jeton")]
        r = ref.get(cle) or {}
        par_tour.append({
            "tour": f"{cle[0]}.{cle[1]}", "partie": partie[cle], "cout_usd": x.get("cout_usd"), "cout_v2r": r.get("cout_usd"),
            "cout_facture": x.get("cout_facture_usd"), "cout_facture_v2r": r.get("cout_facture_usd"),
            "latence_s": x.get("latency_s"), "latence_v2r": r.get("latency_s"), "erreur": x.get("error"),
            "secours": t.get("secours"), "echeance": bool(t.get("echeance")), "reecrit": len(b) > 1,
            "releves_b1": {k: len(v) for k, v in rel.items()}, "seule_regle_meme_proposition": seul_b258,
            "jetons_invalides_motifs": [j["motif"] for j in rel["jetons_invalides"]],
            "phrases_retirees": len(t.get("phrases_retirees") or []),
            "chiffres_rendus": len(rendus), "fragments_retires": len((t.get("chiffres_designes") or {}).get(
                "fragments_retires") or []),
            "formes_dernier_brouillon": formes(b[-1] if b else ""),
            "mots": mots(x.get("answer")), "mots_v2r": mots(r.get("answer")),
            "garantie_adosses": t.get("garantie_adosses")})
        q = x.get("question") or ""
        for k in RELEVES:
            for item in rel[k]:
                phrase = item.get("phrase") or item.get("ligne") or item.get("jeton")
                releves_md.append(f"- **{cle[0]}.{cle[1]}** [{k}] {phrase}\n  - motif : {item.get('motif', '')}"
                                  f" {item.get('valeur', '')} {item.get('unite', '')}\n  - verdict : (juste / fausse)")
        for ph in t.get("phrases_retirees") or []:
            releves_md.append(f"- **{cle[0]}.{cle[1]}** [retirée de la réponse] {ph}\n  - verdict : (juste / fausse)")
        dernier = b[-1] if b else ""
        for ligne in dernier.split("\n"):
            for m in ch.VALEUR.finditer(ligne):
                valeurs_md.append(f"- **{cle[0]}.{cle[1]}** `{m.group(0)}` dans : {ligne.strip()[:400]}\n"
                                  f"  - notion : (juste / mal nommée)")
        for item in rel["valeurs_hors_phrase"]:
            valeurs_md.append(f"- **{cle[0]}.{cle[1]}** [règle de même proposition, {item['motif']}] {item['phrase']}\n"
                              f"  - paire : (juste / fausse)")
        pertinence_md.append(f"\n### {cle[0]}.{cle[1]} : {q}\n\nv2r9 (chiffres écrits par le code) :")
        pertinence_md += [f"- {c['valeur']} {c['unite']} ({c['porteurs'][0]['id']}, {c['porteurs'][0]['cle']}) : "
                          f"(pertinent / non)" for c in rendus]
        pertinence_md.append("\nv2r (chiffres adossés) :")
        pertinence_md += [f"- {c['valeur']} {c['unite']} : {c['ligne'][:160]} : (pertinent / non)"
                          for c in ((r.get("trace") or {}).get("verification_finale") or {}).get("adosses") or []]

    def somme(k, tours=None):
        return round(sum((p.get(k) or 0) for p in (par_tour if tours is None else tours)), 6)

    def med(k):
        vals = [p[k] for p in par_tour if p.get(k) is not None]
        return round(statistics.median(vals), 1) if vals else None
    total = {
        "tours": len(par_tour), "tours_v2r_appaires": sum(1 for p in par_tour if p["cout_v2r"] is not None),
        "cout_usd_prix_public": somme("cout_usd"), "cout_v2r_prix_public_memes_tours": somme("cout_v2r"),
        "cout_facture_usd": somme("cout_facture"), "cout_facture_v2r_memes_tours": somme("cout_facture_v2r"),
        "erreurs": sum(1 for p in par_tour if p["erreur"]), "secours": sum(1 for p in par_tour if p["secours"]),
        "reecrits": sum(p["reecrit"] for p in par_tour),
        "tours_avec_chiffre_libre_b1": sum(1 for p in par_tour if p["releves_b1"]["chiffres_libres"]),
        "chiffres_libres_b1": sum(p["releves_b1"]["chiffres_libres"] for p in par_tour),
        "jetons_invalides_b1": sum(p["releves_b1"]["jetons_invalides"] for p in par_tour),
        "lieux_concurrents_b1": sum(p["releves_b1"]["lieux_concurrents"] for p in par_tour),
        "valeurs_hors_phrase_b1": sum(p["releves_b1"]["valeurs_hors_phrase"] for p in par_tour),
        "tours_reecrits_seule_regle_meme_proposition": sum(p["seule_regle_meme_proposition"] for p in par_tour),
        "phrases_retirees": sum(p["phrases_retirees"] for p in par_tour),
        "chiffres_rendus": sum(p["chiffres_rendus"] for p in par_tour),
        "fragments_retires": sum(p["fragments_retires"] for p in par_tour),
        "formes": {k: sum(p["formes_dernier_brouillon"][k] for p in par_tour)
                   for k in ("valeur_dans_la_phrase", "jeton_de_fiche", "fourchette")},
        "latence_mediane_s": med("latence_s"), "latence_mediane_v2r_s": med("latence_v2r"),
        "latence_questions_cout": [{k: p[k] for k in ("tour", "latence_s", "latence_v2r")} for p in par_tour
                                   if tuple(p["tour"].rsplit(".", 1)) in {(i, str(n)) for i, n in COUT}],
        "mots_medians": med("mots"), "mots_medians_v2r": med("mots_v2r"),
        "garanties_rouges": [p["tour"] for p in par_tour if p["garantie_adosses"] is False],
    }
    total["par_partie"] = {
        nom: {"tours": len(ts), "cout_facture_usd": somme("cout_facture", ts),
              "cout_facture_v2r_memes_tours": somme("cout_facture_v2r", ts),
              "reecrits": sum(t["reecrit"] for t in ts),
              "tours_avec_releve_b1": sum(1 for t in ts if any(t["releves_b1"].values())),
              "releves_b1": {k: sum(t["releves_b1"][k] for t in ts) for k in RELEVES},
              "phrases_retirees": sum(t["phrases_retirees"] for t in ts),
              "secours": sum(1 for t in ts if t["secours"])}
        for nom, ts in (("1er passage", [p for p in par_tour if p["partie"] == "1er passage"]),
                        ("reprise", [p for p in par_tour if p["partie"] == "reprise"]))}
    (ICI / "lecture.json").write_text(json.dumps({"total": total, "par_tour": par_tour}, ensure_ascii=False, indent=1),
                                      encoding="utf-8")
    (ICI / "a_relire_releves.md").write_text("# Phrases relevées et retirées (mesure 3, B259)\n\n" + "\n".join(releves_md)
                                             + "\n", encoding="utf-8")
    (ICI / "a_relire_valeurs.md").write_text("# Jetons de valeur et règle de même proposition (mesures 4 et 5)\n\n"
                                             + "\n".join(valeurs_md) + "\n", encoding="utf-8")
    (ICI / "a_relire_pertinence.md").write_text("# Pertinence des chiffres (mesure 6)\n" + "\n".join(pertinence_md) + "\n",
                                                encoding="utf-8")
    trois = ["# Trois réponses rendues (choisies avant lecture, REGLE section 2.9)\n"]
    for cle in TROIS:
        x, r = neuf.get(cle) or {}, ref.get(cle) or {}
        trois += [f"\n## {cle[0]} tour {cle[1]} ({partie.get(cle, 'non joué')})\n\n**Question** : "
                  f"{x.get('question') or r.get('question')}\n",
                  "### v2r9 (prompt v9, chiffres écrits par le code)\n", x.get("answer") or "(non joué)",
                  "\n### v2r (référence, recette du 28/10)\n", r.get("answer") or "(absent)"]
    (ICI / "trois_reponses.md").write_text("\n".join(trois) + "\n", encoding="utf-8")
    print(json.dumps(total, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
