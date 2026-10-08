"""Lot 4 (ordre 2026-10-08-0820, Q3) : liste de relecture des liens option ou parcours vers métier, générée (rien tapé).

Pour chaque FOR d'option ou de parcours (mesure `etat_lot4_fd46fb1a0ff4.json`) : la citation du programme national et
du RNCP, recopiée du RAPPORT de Jarvis par le début de sa ligne ; pour chaque métier, l'extrait Onisep (formation
minimale requise, niveau d'accès, phrases de la voie d'accès qui nomment un BTS ou un BUT, brut du 15/09/2026).

    PYTHONPATH=. python3 docs/couverture/lot4/relecture_liens_lot4.py <RAPPORT.md> <etat.json> <sortie.md>
"""
import json
import re
import sys

from src.collect.graphe_metiers import fiches_brutes, sans_html

rapport, etat, sortie = sys.argv[1:4]
lignes = open(rapport, encoding="utf-8").read().splitlines()
d = json.load(open(etat, encoding="utf-8"))
# Début de ligne du RAPPORT qui porte la citation de chaque FOR (programme national, RNCP).
CITATIONS = {
    "FOR.7999": ["- **Parcours A** :", "- **RNCP41588**"], "FOR.7997": ["- **Parcours B** :", "- **RNCP41586**"],
    "FOR.7996": ["- **Parcours C** :", "- **RNCP41585**"], "FOR.7998": ["- **Parcours D** :", "- **RNCP41587**"],
    "FOR.8538": ["  - **Exploration et modélisation statistique** :", "  - Les deux fiches portent"],
    "FOR.8540": ["  - **Visualisation, conception d'outils décisionnels** :", "  - Les deux fiches portent"],
    "FOR.8012": ["- **Parcours Cybersécurité. LU**", "  - Le RNCP41611"], "FOR.8013": ["  - **DevCloud** :"],
    "FOR.8014": ["  - **IOM** :"], "FOR.8015": ["  - **PilPro** :"], "FOR.8016": ["  - **ROM** :"],
    "FOR.5987": ["- **Option A** : « * administrateur"], "FOR.5337": ["- **Option B** : « * analyste"],
    "FOR.8472": ["  - **Option A** : « technicien"], "FOR.8473": ["  - **Option B** : « technicien"],
}
# Liens marqués « à regarder » dans CONCEPTION-lot-4.md, 1.2 (aucun appui lu dans le programme national ni le RNCP).
A_REGARDER = {("FOR.5987", "MET.8096"), ("FOR.5337", "MET.8096"), ("FOR.7999", "MET.489"), ("FOR.7996", "MET.489"),
              ("FOR.7998", "MET.489"), ("FOR.7999", "MET.778"), ("FOR.5337", "MET.520"), ("FOR.7996", "MET.520"),
              ("FOR.8472", "MET.520"), ("FOR.7999", "MET.8262"), ("FOR.7996", "MET.8262"), ("FOR.7998", "MET.8262"),
              ("FOR.8472", "MET.795"), ("FOR.8473", "MET.795")}
A_CREER = {m for m, _ in d["metiers_union"]["a_creer"]}
f = fiches_brutes()


def citation(prefixe: str) -> str:
    (l,) = [x for x in lignes if x.startswith(prefixe)]
    return l.strip().lstrip("- ")


def phrases_bts_but(texte: str) -> list[str]:
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+", texte or "") if re.search(r"\b(BTS|BUT|DUT|bac \+ ?2)\b", p)]


out = ["# Lot 4 : liens option ou parcours vers métier, liste de relecture (Q3)", "",
       "Générée par `docs/couverture/lot4/relecture_liens_lot4.py` (rien tapé). Sources : fiches métiers Onisep (brut "
       "Idéo du 15/09/2026, formations minimales requises) ; programme national et RNCP cités par le RAPPORT de Jarvis "
       "du 08/10 (`~/projets/_orientai-ref/sources-lot4-but-bts-info-2026-10-08/RAPPORT.md`, niveau LU). Repères : "
       "**à créer** (nœud métier absent de la base), **à regarder** (aucun appui lu dans le programme national ni le "
       "RNCP, CONCEPTION 1.2), **CIEL B** (option B). Chaque lien entre `propose`.", ""]
n = 0
for fo, x in d["metiers_par_for"].items():
    out += [f"## {fo} : {x['libelle']}", ""]
    for p in CITATIONS[fo]:
        out.append(f"> {citation(p)}")
    out.append("")
    for met in x["metiers"]:
        n += 1
        m = f[met]
        reperes = [r for r, ok in (("à créer", met in A_CREER), ("à regarder", (fo, met) in A_REGARDER),
                                   ("CIEL B", fo == "FOR.8473")) if ok]
        niveau = (m.get("niveau_acces_min") or {}).get("libelle")
        out.append(f"- **L{n:02d}** {met} « {m['nom_metier']} », accès {niveau}"
                   + (f" ; **{', '.join(reperes)}**" if reperes else ""))
        for ph in phrases_bts_but(sans_html(m.get("acces_metier_description")))[:2]:
            out.append(f"  - voie d'accès Onisep : « {ph[:400]} »")
    out.append("")
out.insert(4, f"{n} liens, {len(d['metiers_par_for'])} FOR.")
open(sortie, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(n)
