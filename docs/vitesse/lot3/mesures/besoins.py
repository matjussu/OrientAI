"""Chantier vitesse, L3 recadré par les besoins (demande de Matteo 13851, relayée par Jarvis le 30/10). 0 USD.

Pour chaque type de question des 165 tours : quelle information Claire a fini par mettre dans sa réponse, quel outil et
quel appel la lui ont fournie, en combien d'appels et de raisonnement, et combien d'appels n'ont rien apporté à la
réponse. Base de la carte « besoin -> information -> outil cible » (`BESOINS-L3.md`).

Information utilisée, lue dans la trace du tour :
- nombres servis : `verification_finale.adosses`, chaque nombre avec ses porteurs (fiche et champ) ;
- formations désignées : `designees` ; sections citées : `citations` ; métiers et suites nommés.
Provenance : le premier outil du tour qui a rendu cette information (valeurs, identifiants, sections), rattaché à l'appel
au modèle qui l'a demandé (`commun.tours_banc`). Un appel de recherche « utile » a fourni au moins une information servie.

Types de question : classement à la main des 79 questions distinctes (Claudette 2, 30/10), un type principal par tour,
dans `TYPES` ci-dessous. Sortie : `besoins.txt` et `besoins.json`.
"""
from __future__ import annotations

import json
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
from commun import roles, tours_banc  # noqa: E402
from phase0 import JEUX, PIN, POUT, cout_appel  # noqa: E402

LIBELLES = {
    "A": "mes chances dans une formation nommée",
    "B": "comparer des formations nommées",
    "C": "trouver des formations selon des critères (lieu, alternance, accessibilité)",
    "D": "voie d'accès et règles (santé, réforme, réorientation, passerelles)",
    "E": "coût",
    "F": "débouchés, métiers, salaires, insertion",
    "G": "orientation vague (je veux faire X)",
    "H": "comprendre un indicateur (piège du taux d'accès)",
    "I": "école privée (sérieux, sélection, reconnaissance)",
}
TYPES = {
    "V-INF-01.0": "B", "V-INF-02.0": "A", "V-INF-02.1": "A", "V-INF-03.0": "B", "V-INF-04.0": "B", "V-INF-04.1": "E",
    "V-INF-04.2": "F", "V-INF-05.0": "I", "V-INF-05.1": "E", "V-INF-06.0": "D", "V-INF-07.0": "B", "V-INF-08.0": "A",
    "V-INF-09.0": "C", "V-INF-09.1": "D", "V-INF-10.0": "I", "V-INF-10.1": "F", "V-INF-11.0": "A", "V-INF-12.0": "C",
    "V-INF-13.0": "A", "V-INF-14.0": "C", "V-INF-14.1": "F", "V-INF-15.0": "B", "V-INF-16.0": "C", "V-INF-17.0": "G",
    "V-INF-18.0": "G", "V-INF-19.0": "G", "V-INF-19.1": "C", "V-INF-20.0": "G", "V-INF-20.1": "C", "V-INF-21.0": "H",
    "V-MAT-01.0": "B", "V-MAT-02.0": "G", "V-MAT-02.1": "A", "V-MAT-03.0": "C", "V-MAT-04.0": "B", "V-MAT-05.0": "A",
    "V-MAT-05.1": "H", "V-MAT-06.0": "D", "V-MAT-07.0": "D", "V-MAT-07.1": "D", "V-MAT-08.0": "D", "V-MAT-09.0": "A",
    "V-MAT-10.0": "B", "V-MAT-11.0": "G", "V-MAT-12.0": "G", "V-MAT-13.0": "G", "V-MAT-13.1": "C", "V-MAT-14.0": "F",
    "V-MAT-14.1": "F", "V-MAT-15.0": "H", "V-SAN-01.0": "B", "V-SAN-01.1": "D", "V-SAN-02.0": "A", "V-SAN-03.0": "C",
    "V-SAN-04.0": "A", "V-SAN-04.1": "D", "V-SAN-05.0": "D", "V-SAN-05.1": "D", "V-SAN-06.0": "A", "V-SAN-07.0": "B",
    "V-SAN-08.0": "I", "V-SAN-08.1": "E", "V-SAN-09.0": "B", "V-SAN-10.0": "A", "V-SAN-10.1": "D", "V-SAN-11.0": "D",
    "V-SAN-11.1": "D", "V-SAN-12.0": "D", "V-SAN-13.0": "C", "V-SAN-14.0": "E", "V-SAN-15.0": "B", "V-SAN-16.0": "D",
    "V-SAN-17.0": "G", "V-SAN-18.0": "D", "V-SAN-19.0": "D", "V-SAN-19.1": "C", "V-SAN-20.0": "E", "V-SAN-20.1": "G",
    "V-SAN-21.0": "H",
}
RACINE_CLE = re.compile(r"@.*$")


def provenance(t: dict) -> dict:
    """Pour un tour : l'information servie, et pour chacune l'outil et l'appel qui l'ont fournie."""
    tr, outils = t["trace"], t["outils"]
    appel_de = {}
    for k, a in enumerate(t["appels"]):
        for i in a.get("indices") or []:
            appel_de[i] = k
    par_valeur, par_id, par_section = {}, {}, {}
    for i, o in enumerate(outils):
        for v in o.get("valeurs") or []:
            par_valeur.setdefault((v.get("id"), v.get("cle")), i)
        for x in o.get("ids_rendus") or []:
            par_id.setdefault(str(x), i)
        for s in (o.get("meta") or {}).get("sections") or []:
            par_section.setdefault(s, i)
    utilise = []      # (famille, détail, indice de l'outil ou None)
    for ad in (tr.get("verification_finale") or {}).get("adosses") or []:
        p = (ad.get("porteurs") or [{}])[0]
        utilise.append(("chiffre", RACINE_CLE.sub("", p.get("cle") or "?"), par_valeur.get((p.get("id"), p.get("cle")))))
    for x in tr.get("designees") or []:
        utilise.append(("formation", "désignée", par_id.get(str(x))))
    for s in dict.fromkeys(tr.get("citations") or []):
        utilise.append(("section", re.sub(r"-\d+$", "", s), par_section.get(s)))
    for m in tr.get("metiers_nommes") or []:
        utilise.append(("metier", "nommé", next((i for i, o in enumerate(outils) if o["nom"] == "metiers"), None)))
    for s in tr.get("suites_nommees") or []:
        utilise.append(("suite", "nommée", next((i for i, o in enumerate(outils) if o["nom"] == "suites"), None)))
    appels_utiles = {appel_de.get(i) for _, _, i in utilise if i is not None} - {None}
    return {"utilise": utilise, "appels_utiles": appels_utiles, "appel_de": appel_de}


def main() -> None:
    agg = defaultdict(lambda: {"tours": 0, "appels_rech": [], "utiles": [], "inutiles_s": 0.0, "inutiles_usd": 0.0,
                               "raison_avant_red": [], "familles": Counter(), "outil_source": Counter(),
                               "sans_source": 0, "sans_source_suite": 0, "info": [], "temps": [],
                               "profil_s": 0.0, "profil_n": 0, "lecture": Counter()})
    for chemin in JEUX.values():
        for t in tours_banc(chemin):
            if t["appels"] is None or t["id"] not in TYPES:
                continue
            g = agg[TYPES[t["id"]]]
            rs = roles(t)
            p = provenance(t)
            rech = [k for k, r in enumerate(rs) if r.startswith("RECHERCHE") or r == "PROFIL"]
            g["tours"] += 1
            g["temps"].append(t["latence"] or 0)
            g["appels_rech"].append(len(rech))
            g["utiles"].append(len([k for k in rech if k in p["appels_utiles"]]))
            for k in rech:
                if rs[k] == "PROFIL":
                    g["profil_n"] += 1
                    g["profil_s"] += t["appels"][k]["s"]
                elif k not in p["appels_utiles"]:
                    g["inutiles_s"] += t["appels"][k]["s"]
                    g["inutiles_usd"] += cout_appel(t["appels"][k])
            red = rs.index("REDACTION") if "REDACTION" in rs else len(rs)
            g["raison_avant_red"].append(sum(a["raisonnement"] for a in t["appels"][:red]))
            g["info"].append(len(p["utilise"]))
            for fam, det, i in p["utilise"]:
                g["familles"][f"{fam}:{det}"] += 1
                if i is None:
                    g["sans_source"] += 1
                    g["sans_source_suite"] += t["id"].rsplit(".", 1)[1] != "0"     # un tour de suite
                else:
                    o = t["outils"][i]
                    nom = o["nom"] + (" (détail)" if o["nom"] == "lire_fiche" and isinstance(o.get("arguments"), dict)
                                      and o["arguments"].get("detail") else "")
                    g["outil_source"][nom + (" [code]" if o.get("par_le_code") else "")] += 1
                    if o["nom"] == "lire_fiche" and fam == "chiffre":
                        g["lecture"][det] += 1
    out = ["# Besoins : information servie par type de question, et ce qui l'a fournie (165 tours)\n"]
    res = {}
    for ty in sorted(agg):
        g = agg[ty]
        n = g["tours"]
        inutiles = sum(a - u for a, u in zip(g["appels_rech"], g["utiles"])) - g["profil_n"]
        out.append(f"## {ty}. {LIBELLES[ty]} : {n} tours, durée médiane {st.median(g['temps']):.0f} s")
        out.append(f"  appels de recherche par tour : médiane {st.median(g['appels_rech'])}, dont utiles (ont fourni de "
                   f"l'information servie) {st.median(g['utiles'])} ; appels sans apport : {inutiles} au total, "
                   f"{g['inutiles_s']:.0f} s, {g['inutiles_usd']:.3f} USD ; appels « profil seul » (sans information "
                   f"servie, levier B120) : {g['profil_n']}, {g['profil_s']:.0f} s")
        out.append(f"  raisonnement avant la rédaction : médiane {st.median(g['raison_avant_red']):.0f} jetons ; "
                   f"informations servies par tour : médiane {st.median(g['info'])}")
        out.append("  information servie : " + ", ".join(f"{k} {v}" for k, v in g["familles"].most_common(12)))
        tot = sum(g["outil_source"].values()) + g["sans_source"]
        out.append("  fournie par : " + ", ".join(f"{k} {v / tot:.0%}" for k, v in g["outil_source"].most_common(8))
                   + f", sans outil retrouvé dans le tour {g['sans_source'] / tot:.0%} (dont tours de suite : "
                   f"{g['sans_source_suite']} sur {g['sans_source']})")
        out.append("  ce que la lecture de fiche apporte (chiffres servis venus de lire_fiche) : "
                   + ", ".join(f"{k} {v}" for k, v in g["lecture"].most_common(10)))
        out.append("")
        res[ty] = {"libelle": LIBELLES[ty], "tours": n, "appels_rech_med": st.median(g["appels_rech"]),
                   "utiles_med": st.median(g["utiles"]), "inutiles": inutiles, "inutiles_s": round(g["inutiles_s"]),
                   "inutiles_usd": round(g["inutiles_usd"], 3), "familles": dict(g["familles"].most_common(15)),
                   "outil_source": dict(g["outil_source"]), "sans_source": g["sans_source"],
                   "sans_source_suite": g["sans_source_suite"], "profil_n": g["profil_n"],
                   "profil_s": round(g["profil_s"]), "lecture": dict(g["lecture"].most_common(15))}
    tot_s = sum(g["inutiles_s"] for g in agg.values())
    tot_u = sum(g["inutiles_usd"] for g in agg.values())
    out.append(f"Total des appels de recherche sans apport à la réponse : {tot_s:.0f} s, {tot_u:.3f} USD "
               f"(sur 12 644 s et 22,016 USD).")
    open(os.path.join(ICI, "besoins.txt"), "w").write("\n".join(out) + "\n")
    json.dump(res, open(os.path.join(ICI, "besoins.json"), "w"), ensure_ascii=False, indent=1)
    print("\n".join(out))


if __name__ == "__main__":
    main()
