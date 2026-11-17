"""Mesure 1 : ce que l'Onisep contient pour les familles d'écoles hors base.

Une ligne Onisep 1a = une formation dans un lieu (action). Pour chaque famille : volume, établissements distincts,
statut, niveaux de sortie, durée, niveau d'entrée CALCULÉ (sortie moins durée : aucun champ ne le donne), domaines,
et taux de remplissage de chaque champ utile. Les champs absents de 1a sont cherchés dans 1b (code RNCP), dans 1d
(fiches : accès, attendus, métiers, poursuites) et, pour la date de fin de reconnaissance, dans le RNCP.

Sortie : m1_onisep_familles.json à côté du script. Lancement : python m1_onisep_familles.py
"""
from __future__ import annotations

import json
import re
import statistics
from collections import Counter
from pathlib import Path

from communs import (FAMILLES, VOISINES, annees, bac_plus, empreinte, fiches_xml, for_id, lire_csv, num_rncp)

ICI = Path(__file__).resolve().parent

ENTREE = {0: "après le bac", 1: "bac+1", 2: "bac+2", 3: "bac+3", 4: "bac+4", 5: "bac+5"}


def taux(n: int, total: int) -> str:
    return f"{n} / {total} ({100 * n / total:.0f} %)" if total else "0 / 0"


def montant_annuel(cout: str) -> int | None:
    """Montant par an quand le texte le dit (« 6800 euros par an »), sinon total divisé par la durée n'est PAS
    calculé : on ne garde que ce que le texte écrit."""
    # Décimales tolérées (« 6273,75 euros par an », « 3062.5 euros par an ») : sans elles, 6273,75 se lisait 75.
    m = re.search(r"(\d[\d\s]*(?:[.,]\d+)?)\s*euros?\s*par an", cout or "")
    if m:
        return int(float(re.sub(r"\s", "", m.group(1)).replace(",", ".")))
    return None


def mesure_famille(lignes: list[dict], fiches: dict, rncp_par_for: dict, rncp_std: dict) -> dict:
    n = len(lignes)
    fors = {for_id(r["FOR URL et ID Onisep"]) for r in lignes}
    uais = {r["ENS code UAI"].strip() for r in lignes if r["ENS code UAI"].strip()}
    ens = {r["ENS URL et ID Onisep"] for r in lignes}

    entree = Counter()
    for r in lignes:
        s, d = bac_plus(r["FOR niveau de sortie"]), annees(r["AF durée cycle standard"])
        entree[ENTREE.get(s - d, f"incohérent (sortie bac+{s}, {d} ans)") if s is not None and d is not None
               else "non calculable"] += 1

    domaines = Counter()
    for r in lignes:
        doms = {x.split("/")[0].strip() for x in (r["FOR indexation domaine web Onisep"] or "").split("|") if x.strip()}
        domaines.update(doms or {"(vide)"})

    def plein(col):
        return sum(1 for r in lignes if (r[col] or "").strip())

    def mention(motif):
        rx = re.compile(motif, re.I)
        return sum(1 for r in lignes if rx.search(r["AF modalités scolarité"] or "") or rx.search(r["AF coût scolarité"] or ""))

    couts = [montant_annuel(r["AF coût scolarité"]) for r in lignes]
    couts_an = sorted(c for c in couts if c)
    chiffre = sum(1 for r in lignes if re.search(r"\d+\s*euros?", r["AF coût scolarité"] or ""))
    gratuit = sum(1 for r in lignes if re.search(r"gratuit", r["AF coût scolarité"] or "", re.I))

    # Champs portés par la fiche formation (1d), au niveau FOR, comptés par action.
    def fiche_a(f, chemin):
        e = f.find(chemin) if f is not None else None
        return e is not None and (len(e) > 0 or (e.text or "").strip())

    a_fiche = sum(1 for r in lignes if for_id(r["FOR URL et ID Onisep"]) in fiches)
    acces = sum(1 for r in lignes if fiche_a(fiches.get(for_id(r["FOR URL et ID Onisep"])), "descriptif_acces"))
    attendus = sum(1 for r in lignes if fiche_a(fiches.get(for_id(r["FOR URL et ID Onisep"])), "attendus"))
    metiers = sum(1 for r in lignes if fiche_a(fiches.get(for_id(r["FOR URL et ID Onisep"])), "metiers_formation"))
    poursuites = sum(1 for r in lignes if fiche_a(fiches.get(for_id(r["FOR URL et ID Onisep"])), "poursuites_etudes"))

    # Code RNCP : URL référentiel de l'action, sinon champ « code RNCP » de 1b.
    def rncp(r):
        return num_rncp(r["FOR URL référentiel"]) or rncp_par_for.get(for_id(r["FOR URL et ID Onisep"]))

    codes = [rncp(r) for r in lignes]
    avec_code = sum(1 for c in codes if c)
    dans_rncp = sum(1 for c in codes if c and c in rncp_std)
    actif = sum(1 for c in codes if c and rncp_std.get(c, {}).get("Actif") == "ACTIVE")
    date_fin = sum(1 for c in codes if c and (rncp_std.get(c, {}).get("Date_Fin_Enregistrement") or "").strip())

    champs = {
        "coût (texte non vide)": taux(plein("AF coût scolarité"), n),
        "coût chiffré en euros": taux(chiffre, n),
        "coût annuel écrit (« par an »)": taux(len(couts_an), n),
        "mention « gratuit » (souvent : en apprentissage)": taux(gratuit, n),
        "durée du cycle": taux(plein("AF durée cycle standard"), n),
        "modalités de scolarité": taux(plein("AF modalités scolarité"), n),
        "apprentissage ou alternance mentionné (modalités ou coût)": taux(mention(r"apprenti|alternance"), n),
        "modalités d'accueil": taux(plein("AF modalités accueil"), n),
        "éléments d'enseignement (options)": taux(plein("AF éléments d'enseignement"), n),
        "page web de l'action": taux(plein("AF page web"), n),
        "site web de l'établissement": taux(plein("ENS site web"), n),
        "statut de l'établissement": taux(plein("ENS statut"), n),
        "code UAI du lieu": taux(plein("ENS code UAI"), n),
        "type de reconnaissance (nature du certificat)": taux(plein("FOR nature du certificat"), n),
        "lien vers le référentiel (URL)": taux(plein("FOR URL référentiel"), n),
        "fiche formation Onisep (1d) existante": taux(a_fiche, n),
        "modalités d'admission (descriptif d'accès, 1d)": taux(acces, n),
        "attendus (1d)": taux(attendus, n),
        "métiers liés (1d)": taux(metiers, n),
        "poursuites d'études (1d)": taux(poursuites, n),
        "code RNCP (URL référentiel ou 1b)": taux(avec_code, n),
        "code RNCP trouvé dans l'export RNCP du 17/11": taux(dans_rncp, n),
        "fiche RNCP active": taux(actif, n),
        "date de fin de reconnaissance (Onisep)": taux(0, n) + " : aucun champ dans 1a, 1b ni 1d",
        "date de fin d'enregistrement (RNCP, par le code)": taux(date_fin, n),
    }
    res = {
        "actions": n,
        "formations_distinctes_FOR": len(fors),
        "etablissements_distincts_UAI": len(uais),
        "lieux_distincts_ENS": len(ens),
        "statut": dict(Counter(r["ENS statut"] for r in lignes).most_common()),
        "niveau_de_sortie": dict(Counter(r["FOR niveau de sortie"] for r in lignes).most_common()),
        "duree": dict(Counter(r["AF durée cycle standard"] for r in lignes).most_common()),
        "niveau_d_entree_calcule": dict(entree.most_common()),
        "domaines_top12": dict(domaines.most_common(12)),
        "nature_du_certificat": dict(Counter(r["FOR nature du certificat"] for r in lignes).most_common()),
        "types_FOR": dict(Counter((r["FOR type"] or "").strip() for r in lignes).most_common()),
        "champs": champs,
    }
    if couts_an:
        q = statistics.quantiles(couts_an, n=4)
        res["cout_annuel_ecrit_euros"] = {"n": len(couts_an), "min": couts_an[0], "q1": q[0], "mediane": q[1],
                                          "q3": q[2], "max": couts_an[-1]}
    return res


def main() -> None:
    actions = lire_csv("actions")
    formations = lire_csv("formations")
    rncp_par_for = {for_id(f["URL et ID Onisep"]): num_rncp(f["code RNCP"]) for f in formations if num_rncp(f["code RNCP"])}
    rncp_std = {r["Numero_Fiche"]: r for r in lire_csv("rncp_standard")}
    fiches = fiches_xml()

    sortie = {
        "entrees": {k: empreinte(k) for k in ("actions", "formations", "fiches", "rncp_standard")},
        "total_actions_onisep": len(actions),
        "familles": {},
        "voisines": {},
    }
    for nom, test in FAMILLES.items():
        sortie["familles"][nom] = mesure_famille([r for r in actions if test(r)], fiches, rncp_par_for, rncp_std)
    for nom, test in VOISINES.items():
        lignes = [r for r in actions if test(r)]
        sortie["voisines"][nom] = {"actions": len(lignes),
                                   "etablissements_distincts_UAI": len({r["ENS code UAI"] for r in lignes if r["ENS code UAI"]})}
    (ICI / "m1_onisep_familles.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1))
    print(json.dumps(sortie, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
