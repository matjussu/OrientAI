"""Livrable 1 : répartition des tours par nombre d'appels au cerveau et par rôle d'appel, temps et jetons par rôle.

Aucun appel, aucune dépense. Usage (depuis la racine du dépôt) :
  TRACES_V2N=<dossier> python docs/vitesse/lot2/mesures/repartition_appels.py > docs/vitesse/lot2/mesures/repartition_appels.txt
où <dossier> contient v2n__vertical.jsonl et v2n__lot_v2.jsonl extraits par
  git show origin/feat/eco-gestion-lot1:results/multiversion/2026-10-26_recette_v2n/<fichier>
Rôles et rattachement : voir `commun.py`. Coût au tarif affiché Scaleway (1,80 EUR entrée, 5,50 EUR sortie par million,
cache non remisé, supposé : `_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, 2.1), pour comparer les rôles entre eux,
pas pour une facture.
"""
from __future__ import annotations

import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import BANCS, EXACTES, JETONS_PAR_CARACTERE, med, q, roles, tours_banc, tours_exacts  # noqa: E402

PIN, POUT = 1.80, 5.50
ORDRE = ["PROFIL", "RECHERCHE", "RECHERCHE+profil", "OUTILS?", "REDACTION", "REECRITURE", "REECRITURE+RECHERCHE",
         "REECRITURE+RECHERCHE+profil", "REECRITURE+PROFIL", "REECRITURE+OUTILS?"]


def etalonnage(nom: str, chemin: str) -> None:
    """Jetons par caractère des sorties d'outils, sur les tours où chaque appel « outils » a demandé un seul outil."""
    pts = []
    for t in tours_banc(chemin):
        a = t["appels"]
        if not a or sum(x["fin"] == "tool_calls" for x in a) != len(t["outils"]) or not t["outils"]:
            continue
        j = 0
        for k, x in enumerate(a[:-1]):
            if x["fin"] != "tool_calls":
                continue
            o = t["outils"][j]
            j += 1
            n = len(o.get("texte") or "")
            if a[k + 1]["permis"] == x["permis"] and n > 2000:
                pts.append((a[k + 1]["entree"] - x["entree"]) / n)
    if pts:
        print(f"  étalonnage {nom} : {len(pts)} frontières à un outil (> 2 000 car.), jetons/caractère médian "
              f"{med(pts):.3f} (p10 {q(pts, .1):.3f}, p90 {q(pts, .9):.3f}) ; retenu {JETONS_PAR_CARACTERE}")


def resume(nom: str, tours: list[dict]) -> None:
    complets = [t for t in tours if t["appels"] and not t["court_circuit"]]
    non_apparies = sum(1 for t in tours if t["appels"] is None)
    surs = [t for t in complets if t["sur"]]
    print(f"\n== {nom}")
    print(f" tours {len(tours)} ; avec cerveau et appariés {len(complets)} (non appariés écartés : {non_apparies}) ; "
          f"rattachement des outils sûr : {len(surs)}")
    n_app = collections.Counter(len(t["appels"]) for t in complets)
    print(" appels au cerveau par tour : " + ", ".join(f"{k}: {v}" for k, v in sorted(n_app.items()))
          + f" ; médiane {med([len(t['appels']) for t in complets])}")
    lat = [t["latence"] for t in complets if t["latence"]]
    cerv = [sum(a["s"] for a in t["appels"]) + sum(t["coupes"]) for t in complets]
    print(f" durée du tour médiane {med(lat):.1f} s (p90 {q(lat, .9):.1f}) ; temps du cerveau médian {med(cerv):.1f} s ; "
          f"tours à l'échéance {sum(t['echeance'] for t in complets)}")
    # Rôles : tous les tours pour le temps, les tours sûrs pour la part PROFIL/RECHERCHE.
    par = collections.defaultdict(lambda: {"n": 0, "s": [], "entree": [], "sortie": [], "rais": [], "cout": 0.0})
    tot_s = tot_cout = 0.0
    for t in complets:
        rs = roles(t) if t["sur"] else ["OUTILS?" if a["fin"] == "tool_calls" else r
                                        for a, r in zip(t["appels"], roles(t))]
        for a, r in zip(t["appels"], rs):
            if r.startswith("REECRITURE+") and r != "REECRITURE":
                r = "REECRITURE+" + r.split("+", 1)[1]
            p = par[r]
            c = (a["entree"] * PIN + a["sortie"] * POUT) / 1e6
            p["n"] += 1; p["s"].append(a["s"]); p["entree"].append(a["entree"]); p["sortie"].append(a["sortie"])
            p["rais"].append(a["raisonnement"]); p["cout"] += c
            tot_s += a["s"]; tot_cout += c
    coupes = sum(sum(t["coupes"]) for t in complets)
    print(f" {'rôle':28} {'appels':>6} {'part temps':>10} {'part coût':>9} {'s méd':>6} {'s p90':>6} {'entrée méd':>10} "
          f"{'sortie méd':>10} {'raisonn.':>8}")
    for r in sorted(par, key=lambda x: ORDRE.index(x) if x in ORDRE else 99):
        p = par[r]
        rais = sum(p["rais"]) / max(1, sum(p["sortie"]))
        print(f" {r:28} {p['n']:6} {sum(p['s']) / (tot_s + coupes):10.0%} {p['cout'] / tot_cout:9.0%} {med(p['s']):6.1f} "
              f"{q(p['s'], .9):6.1f} {med(p['entree']):10.0f} {med(p['sortie']):10.0f} {rais:8.0%}")
    if coupes:
        print(f" {'(appels coupés, sans jetons)':28} {sum(len(t['coupes']) for t in complets):6} "
              f"{coupes / (tot_s + coupes):10.0%}")
    # Profil : appel à part, ou avec une recherche.
    seul = sum(1 for t in surs if "PROFIL" in roles(t))
    avec = sum(1 for t in surs if any(r.endswith("RECHERCHE+profil") for r in roles(t)))
    sans = len(surs) - seul - avec
    print(f" profil (tours sûrs) : appel à part {seul}, demandé avec une recherche {avec}, pas demandé {sans}")
    # Réécriture
    reec = [t for t in complets if any(r.startswith("REECRITURE") for r in roles(t))]
    s_reec = [sum(a["s"] for a, r in zip(t["appels"], roles(t)) if r.startswith("REECRITURE")) for t in reec]
    print(f" tours avec réécriture : {len(reec)} sur {len(complets)} ; temps de la réécriture médian {med(s_reec):.1f} s")
    # Appels de recherche successifs (avant la rédaction)
    n_rech = collections.Counter(sum(1 for r in roles(t) if r.startswith("RECHERCHE") or r == "OUTILS?")
                                 for t in surs)
    print(" appels de recherche avant la rédaction (tours sûrs, profil seul exclu) : "
          + ", ".join(f"{k}: {v}" for k, v in sorted(n_rech.items())))


def main() -> None:
    print("Répartition des appels au cerveau par rôle. Rôles : commun.roles ; rattachement outils -> appel : commun.rattacher.")
    for nom, chemin in BANCS.items():
        if os.path.exists(chemin):
            etalonnage(nom, chemin)
    for nom, chemins in EXACTES.items():
        resume(nom + " [exact]", [t for f in [chemins] for t in tours_exacts(f)])
    for nom, chemin in BANCS.items():
        if not os.path.exists(chemin):
            print(f"\n== {nom} : absent ({chemin})")
            continue
        resume(nom + " [Mistral, reconstruit]", list(tours_banc(chemin)))


if __name__ == "__main__":
    main()
