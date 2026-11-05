"""Compteurs des deux côtés sur les 125 paires, sans modèle. Ce ne sont pas des verdicts : à quoi ressemble la recherche et le texte de chacun. Sortie : `mecanique.txt`."""
import json
import re
import statistics as st

import charger as ch

L, R = ch.tours_large4(), ch.tours_reference()
P = ch.paires()
CTRL = json.load(open(ch.ICI / "controle_chiffres.json"))
MOTIFS = {"je n'ai pas": r"je n'ai (?:pas|aucun|rien)", "n'est pas sorti / n'a rien rendu / ne ressort": r"n'est pas sorti|n'a rien rendu|ne ressort|ce qui ressort|ressort de", "ma recherche": r"ma recherche|mes recherches",
          "mes sources": r"mes sources", "je n'ai pas lu": r"je n'ai pas (?:pu )?lu|pas lu (?:les|la|sa|ses|leur)|n'ai pas regardé", "regarde / renvoi Parcoursup": r"regarde (?:sa|la|les|leur|ses)|cherche(?:-la|-le|-les)? sur parcoursup|sur parcoursup",
          "selon l'université": r"selon l'universit"}


def outils(t, cote):
    return (t["trace"].get("outils") if cote == "l4" else t["outils"]) or []


def recherches(o):
    return [x["nom"] for x in o if x.get("execute") and not x.get("erreur") and x["nom"] != "mettre_a_jour_profil" and not x.get("par_le_code")]


def compter(cote, idx, tours, ids=None):
    Q = [q for q in P if ids is None or q["id"] in ids]
    txt = [ch.masque(q["reponses"][idx]["reponse"]) for q in Q]
    corps = [ch.sans_sources(q["reponses"][idx]["reponse"])[0].replace("’", "'") for q in Q]
    o = [outils(tours[q["id"]], cote) for q in Q]
    tr = [tours[q["id"]]["trace"] for q in Q]
    d = {"n": len(Q), "car_med": st.median(len(c) for c in corps), "car_p90": sorted(len(c) for c in corps)[int(.9 * len(corps))], "recherches_moy": round(st.mean(len(recherches(x)) for x in o), 2),
         "lire_fiche_moy": round(st.mean(sum(y == "lire_fiche" for y in recherches(x)) for x in o), 2), "tours_sans_lire_fiche": sum(not any(y == "lire_fiche" for y in recherches(x)) for x in o),
         "plafond": sum(bool(t.get("plafond_atteint")) for t in tr), "cartes_moy": round(st.mean(len(q["reponses"][idx]["fiches_montrees"]) for q in Q), 2), "sans_carte": sum(not q["reponses"][idx]["fiches_montrees"] for q in Q),
         "questions_finales_2plus": sum(c.rstrip()[-400:].count("?") >= 2 for c in corps)}
    for nom, m in MOTIFS.items():
        d[nom] = sum(bool(re.search(m, c, re.I)) for c in corps)
    k = "l4" if cote == "l4" else "ref"
    ch_ = [x for q in Q for x in CTRL[q["id"]].get(k, [])]
    avec_id = [x for x in ch_ if x["ids"]]
    d["chiffres"] = len(ch_)
    d["chiffres_par_reponse_med"] = st.median(len(CTRL[q["id"]].get(k, [])) for q in Q)
    d["sur_ligne_avec_id"] = len(avec_id)
    d["id_mais_pas_dans_la_fiche"] = sum(x["classe"] != "adosse_id" for x in avec_id)
    d["introuvables"] = sum(x["classe"] == "introuvable" for x in ch_)
    return d


lignes = []
for titre, ids in (("125 paires", None), ("sans éco (la référence n'a pas les cartes)", {q["id"] for q in P if q["banc"] != "eco"}), ("neuves", {q["id"] for q in P if q["banc"] == "neuves"})):
    a, b = compter("l4", 0, L, ids), compter("ref", 1, R, ids)
    lignes.append(f"== {titre}")
    lignes.append("| compteur | Large 4 | GLM |")
    lignes.append("|---|---|---|")
    lignes += [f"| {k} | {a[k]} | {b[k]} |" for k in a]
    lignes.append("")
# Le plafond : tours où Large 4 l'atteint et pas GLM, et ce qu'il y a dans le dernier refus.
pl = [q["id"] for q in P if L[q["id"]]["trace"].get("plafond_atteint")]
sans_lf = [q["id"] for q in P if L[q["id"]]["trace"].get("plafond_atteint") and not any(y == "lire_fiche" for y in recherches(outils(L[q["id"]], "l4")))]
lignes.append(f"Large 4 au plafond : {len(pl)} tours sur les paires ; dont sans aucune lecture de fiche : {len(sans_lf)} : {', '.join(sans_lf)}")
ordre = {}
for q in P:
    for n, x in enumerate(recherches(outils(L[q["id"]], "l4"))[:6]):
        ordre.setdefault(n, {}).setdefault(x, 0)
        ordre[n][x] += 1
lignes.append("Large 4, outils par rang de recherche : " + json.dumps({k: dict(sorted(v.items(), key=lambda kv: -kv[1])[:3]) for k, v in ordre.items()}, ensure_ascii=False))
ordre = {}
for q in P:
    for n, x in enumerate(recherches(outils(R[q["id"]], "ref"))[:6]):
        ordre.setdefault(n, {}).setdefault(x, 0)
        ordre[n][x] += 1
lignes.append("GLM, outils par rang de recherche : " + json.dumps({k: dict(sorted(v.items(), key=lambda kv: -kv[1])[:3]) for k, v in ordre.items()}, ensure_ascii=False))
# Les 2 échéances de Large 4.
for i in ("V-SAN-06.0", "E8.0"):
    t = L[i]
    lignes.append(f"Échéance {i} : {t['latence_s']} s, appels " + json.dumps([{k: a.get(k) for k in ("secondes", "sortie", "raisonnement", "premier_octet_s", "silence_max_s", "finish_reason", "fin", "essais")} for a in t["appels"]], ensure_ascii=False))
    lignes.append("   début réponse : " + (t["reponse"] or "")[:200].replace("\n", " "))
(ch.ICI / "mecanique.txt").write_text("\n".join(lignes) + "\n")
print("\n".join(lignes))
