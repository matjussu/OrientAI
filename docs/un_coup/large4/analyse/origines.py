"""Le verdict selon ce qui s'est passé au tour : modèle, plafond, lecture de fiches. Une corrélation, pas une cause : un seul tirage. Sortie : `origines.txt`."""
import json

import charger as ch

S = json.load(open(ch.ICI / "paires_scores.json"))
L, R = ch.tours_large4(), ch.tours_reference()
lignes = []


def rech(o):
    return [x["nom"] for x in o if x.get("execute") and not x.get("erreur") and x["nom"] != "mettre_a_jour_profil" and not x.get("par_le_code")]


def info(i):
    ol, or_ = L[i]["trace"].get("outils") or [], R[i]["outils"] or []
    rl, rr = rech(ol), rech(or_)
    return {"pl": bool(L[i]["trace"].get("plafond_atteint")), "pr": bool(R[i]["trace"].get("plafond_atteint")), "lf": rl.count("lire_fiche"), "lfr": rr.count("lire_fiche"), "n": len(rl), "nr": len(rr),
            "fiches": any(x in rl for x in ("lire_fiche", "chercher_formations", "trouver_formation", "chercher_masters", "comparer")) or any(x in rr for x in ("lire_fiche", "chercher_formations", "trouver_formation", "chercher_masters", "comparer"))}


def net(ids, j):
    v = [S[i][j] for i in ids]
    return f"{sum(x > 0 for x in v)}/{sum(x < 0 for x in v)}/{sum(x == 0 for x in v)} net {100 * (sum(x > 0 for x in v) - sum(x < 0 for x in v)) / max(1, len(v)):+.0f}"


def ligne(titre, ids):
    lignes.append(f"| {titre} | {len(ids)} | {net(ids, 'j1')} | {net(ids, 'j2')} |")


I = {i: info(i) for i in S}
lignes += ["Large 4 / GLM / égal, net en points, par juge. Corrélation sur un tirage par tour.", "", "| Cas | n | J1 | J2 |", "|---|---|---|---|"]
ligne("Tous", list(S))
ligne("Large 4 au plafond", [i for i in S if I[i]["pl"]])
ligne("Large 4 sous le plafond", [i for i in S if not I[i]["pl"]])
ligne("Large 4 au plafond, aucune fiche lue", [i for i in S if I[i]["pl"] and not I[i]["lf"]])
ligne("Large 4 au plafond, au moins une fiche lue", [i for i in S if I[i]["pl"] and I[i]["lf"]])
ligne("Large 4 sans fiche lue, GLM en a lu", [i for i in S if not I[i]["lf"] and I[i]["lfr"]])
ligne("Large 4 a lu une fiche, GLM non", [i for i in S if I[i]["lf"] and not I[i]["lfr"]])
ligne("Les deux ont lu une fiche", [i for i in S if I[i]["lf"] and I[i]["lfr"]])
ligne("Aucun n'a lu de fiche", [i for i in S if not I[i]["lf"] and not I[i]["lfr"]])
ligne("Mêmes recherches ou moins que GLM", [i for i in S if I[i]["n"] <= I[i]["nr"]])
ligne("Plus de recherches que GLM", [i for i in S if I[i]["n"] > I[i]["nr"]])
ligne("Question où un outil de formations a servi", [i for i in S if I[i]["fiches"]])
ligne("Question sans outil de formations (procédure, fonctionnement, conseil)", [i for i in S if not I[i]["fiches"]])
ligne("Tour 1", [i for i in S if i.endswith(".0")])
ligne("Tour 2 ou plus", [i for i in S if not i.endswith(".0")])
(ch.ICI / "origines.txt").write_text("\n".join(lignes) + "\n")
print("\n".join(lignes))
