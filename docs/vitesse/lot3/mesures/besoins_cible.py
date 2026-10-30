"""Chantier vitesse, L3 recadré par les besoins : ce qu'un outil cible aurait évité, mesuré sur les 165 tours. 0 USD.

Suite de `besoins.py`. Trois mesures :
1. Les chiffres servis venus d'une lecture de fiche : quelle part tient dans un BLOC fixe de champs (chances, profil des
   admis, insertion, coût) qu'un outil de recherche nommée pourrait rendre avec son résultat.
2. Les appels de lecture qui deviennent inutiles si `trouver_formation` rend ce bloc : appel qui ne fait que lire des
   fiches, dont toutes les fiches lues ont été rendues plus tôt dans le tour par `trouver_formation`, et dont tous les
   chiffres servis sont dans le BLOC. Gain : leur durée et leur coût ; surcoût : la taille du bloc ajoutée à la sortie de
   `trouver_formation`, renvoyée aux appels suivants.
3. Ce que faisaient les appels de recherche sans apport à la réponse : outils demandés, par type de question.
Sortie : `besoins_cible.txt`.
"""
from __future__ import annotations

import os
import re
import statistics as st
import sys
from collections import Counter, defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.abspath(os.path.join(ICI, "../../../.."))
sys.path.insert(0, os.path.join(DEPOT, "docs/vitesse/lot2/mesures"))
sys.path.insert(0, ICI)
sys.path.insert(0, DEPOT)
from besoins import RACINE_CLE, TYPES, provenance  # noqa: E402
from commun import roles, tours_banc  # noqa: E402
from phase0 import JEUX, PIN, cout_appel, ids_lus  # noqa: E402

BLOC = re.compile(r"^(taux_acces|places|capacite_accueil|candidats_ont_postule|candidats_ont_pu_recevoir_une_proposition"
                  r"|repartition_admis_bac_\w+|part_acces_\w+|part_mention_\w+|part_boursiers|insertion[._]\w+"
                  r"|cout\.\w+)$")
CAR_LIGNE_BLOC = 120          # caractères par ligne de bloc rendue (une valeur, son année, sa portée) : supposé
JETONS_PAR_CAR = 0.31         # étalonnage de commun.py


def main() -> None:
    dans_bloc = Counter()
    hors_bloc = Counter()
    evitables = defaultdict(lambda: {"n": 0, "s": 0.0, "usd": 0.0, "lignes": 0, "renvois": 0})
    sans_apport = defaultdict(Counter)
    for chemin in JEUX.values():
        for t in tours_banc(chemin):
            if t["appels"] is None or t["id"] not in TYPES:
                continue
            ty = TYPES[t["id"]]
            rs = roles(t)
            p = provenance(t)
            outils = t["outils"]
            # 1. chiffres servis venus de lire_fiche, par champ, dans le bloc ou non
            servis_par_outil = defaultdict(set)
            for fam, det, i in p["utilise"]:
                if i is None:
                    continue
                servis_par_outil[i].add((fam, det))
                if fam == "chiffre" and outils[i]["nom"] == "lire_fiche":
                    (dans_bloc if BLOC.match(det) else hors_bloc)[det] += 1
            # 2. appels de lecture évitables si trouver_formation rendait le bloc
            rendus_tf: set[str] = set()
            for k, (a, r) in enumerate(zip(t["appels"], rs)):
                idx = a.get("indices") or []
                noms = {outils[i]["nom"] for i in idx}
                if (r.startswith("RECHERCHE") and noms and noms <= {"lire_fiche", "mettre_a_jour_profil"}
                        and "lire_fiche" in noms):
                    lus = [x for i in idx for x in ids_lus(outils[i])]
                    servis = {d for i in idx for f, d in servis_par_outil.get(i, set()) if f == "chiffre"}
                    if lus and set(lus) <= rendus_tf and all(BLOC.match(d) for d in servis):
                        e = evitables[ty]
                        e["n"] += 1
                        e["s"] += a["s"]
                        e["usd"] += cout_appel(a)
                        # surcoût : une ligne par champ servi du bloc, par fiche lue, renvoyée aux appels suivants
                        lignes = max(1, len(servis)) * len(set(lus))
                        e["lignes"] += lignes
                        e["renvois"] += lignes * (len(t["appels"]) - k)
                for i in idx:
                    if outils[i]["nom"] == "trouver_formation":
                        rendus_tf |= {str(x) for x in outils[i].get("ids_rendus") or []}
                # 3. appels de recherche sans apport : leurs outils
                if r.startswith("RECHERCHE") and k not in p["appels_utiles"]:
                    sans_apport[ty].update(outils[i]["nom"] + (" (erreur)" if outils[i].get("erreur") else "")
                                           + (" (vide)" if not outils[i].get("ids_rendus") and outils[i]["nom"] in
                                              ("trouver_formation", "chercher_formations", "chercher_masters")
                                              and not outils[i].get("erreur") else "") for i in idx)
    out = ["# Ce qu'un outil cible aurait évité (165 tours)\n", "## 1. Chiffres servis venus d'une lecture de fiche\n"]
    nb, nh = sum(dans_bloc.values()), sum(hors_bloc.values())
    out.append(f"Dans le bloc (chances, profil des admis, insertion, coût) : {nb} sur {nb + nh} ({nb / (nb + nh):.0%}).")
    out.append("Hors du bloc, les plus fréquents : " + ", ".join(f"{k} {v}" for k, v in hors_bloc.most_common(12)))
    out.append("\n## 2. Lectures évitables si `trouver_formation` rendait le bloc\n")
    tn = ts = tu = tr = 0
    for ty in sorted(evitables):
        e = evitables[ty]
        surcout = e["renvois"] * CAR_LIGNE_BLOC * JETONS_PAR_CAR * PIN
        out.append(f"{ty} : {e['n']} appels, {e['s']:.0f} s, {e['usd']:.3f} USD ; surcoût du bloc renvoyé "
                   f"{surcout:.3f} USD (supposé : {CAR_LIGNE_BLOC} caractères par ligne)")
        tn += e["n"]
        ts += e["s"]
        tu += e["usd"]
        tr += surcout
    out.append(f"Total : {tn} appels, {ts:.0f} s ({ts / 12644:.1%} du temps), {tu:.3f} USD, surcoût {tr:.3f} USD, "
               f"solde {tu - tr:.3f} USD.")
    out.append("\n## 3. Appels de recherche sans apport à la réponse : leurs outils\n")
    for ty in sorted(sans_apport):
        out.append(f"{ty} : " + ", ".join(f"{k} {v}" for k, v in sans_apport[ty].most_common(8)))
    out += variantes()
    open(os.path.join(ICI, "besoins_cible.txt"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


def variantes() -> list[str]:
    """4. Bloc de 10 lignes rendu pour les k premiers résultats de TOUTE recherche de formations : lectures évitées
    contre surcoût d'entrée. 5. Bloc sur les 3 premières lignes de `trouver_formation` seule."""
    rech = {"trouver_formation", "chercher_formations", "chercher_masters"}
    tok_ligne = 10 * CAR_LIGNE_BLOC * JETONS_PAR_CAR
    out = ["\n## 4. Bloc rendu pour les k premiers résultats de toute recherche de formations\n"]
    tours = [t for chemin in JEUX.values() for t in tours_banc(chemin) if t["appels"] is not None and t["id"] in TYPES]
    for k in (1, 3, 5):
        n = s = u = sur = 0.0
        for t in tours:
            rs, p, outils = roles(t), provenance(t), t["outils"]
            serv = defaultdict(set)
            for fam, det, i in p["utilise"]:
                if i is not None and fam == "chiffre":
                    serv[i].add(det)
            tete: set[str] = set()
            for kk, (a, r) in enumerate(zip(t["appels"], rs)):
                idx = a.get("indices") or []
                noms = {outils[i]["nom"] for i in idx}
                if (r.startswith("RECHERCHE") and noms and noms <= {"lire_fiche", "mettre_a_jour_profil"}
                        and "lire_fiche" in noms):
                    lus = [x for i in idx for x in ids_lus(outils[i])]
                    if lus and set(lus) <= tete and all(BLOC.match(d) for i in idx for d in serv.get(i, ())):
                        n, s, u = n + 1, s + a["s"], u + cout_appel(a)
                for i in idx:
                    if outils[i]["nom"] in rech and outils[i].get("ids_rendus"):
                        ids = [str(x) for x in outils[i]["ids_rendus"]][:k]
                        tete |= set(ids)
                        sur += len(ids) * tok_ligne * (len(t["appels"]) - kk) * PIN
        out.append(f"k={k} : lectures évitées {int(n)}, {s:.0f} s, {u:.3f} USD ; surcoût {sur:.3f} USD ; "
                   f"solde {u - sur:+.3f} USD")
    lignes, sur = Counter(), 0.0
    for t in tours:
        appel_de = {i: k for k, a in enumerate(t["appels"]) for i in a.get("indices") or []}
        for i, o in enumerate(t["outils"]):
            if o["nom"] == "trouver_formation" and o.get("ids_rendus"):
                lignes[min(len(o["ids_rendus"]), 10)] += 1
                sur += min(len(o["ids_rendus"]), 3) * tok_ligne * (len(t["appels"]) - appel_de.get(i, 0)) * PIN
    out.append("\n## 5. `trouver_formation` : lignes rendues, et bloc sur ses 3 premières lignes\n")
    out.append(f"Lignes rendues (plafonnées à 10) : {sorted(lignes.items())} ; surcoût du bloc : {sur:.3f} USD")
    return out


if __name__ == "__main__":
    main()
