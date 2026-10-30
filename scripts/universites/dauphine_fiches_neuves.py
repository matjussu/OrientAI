"""Lot Dauphine, U2 = C (Matteo 13835) : liste des fiches qui naissent du site, extraite de `rattachement.json`.

Règle 13 (iii) : la liste s'extrait de sa source par script, jamais tapée. Une fiche naît si elle se rattache à une clé
nationale (option C, texte validé par Matteo 13835, lecture arbitrée par Jarvis le 30/10 en (a)) :
- la ligne InserSup de sa mention (`cle_de_diplome_seulement`) ;
- ou, pour un M2, le M1 de sa mention présent dans la base, quand le site relie ce M1 à ce M2 (onglet poursuite) ET que
  les deux ont la même page de mention. Pas d'extension à la L1 pour une L2 (option (b) refusée : règle neuve).
Les autres restent dehors, listées à part (citées par leur nom et leur URL dans les suites).
Usage : python scripts/universites/dauphine_fiches_neuves.py
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

DOSSIER = Path("docs/universites/dauphine")


def main() -> None:
    r = json.loads((DOSSIER / "rattachement.json").read_text(encoding="utf-8"))
    absentes = r["absentes_avec_cles"]
    if any(a["cle_de_fiche"] for a in absentes):
        raise SystemExit("une absente porte une clé de fiche : le rattachement a changé, relire avant d'extraire")
    fiches = {f["url"]: f for f in json.loads((DOSSIER / "inventaire_pages.json").read_text(encoding="utf-8"))["fiches"]}
    presentes = {f["url"]: f for f in r["formations"] if f["statut"] == "presente"}
    m1_vers = defaultdict(list)          # M2 -> M1 présents qui le relient par l'onglet poursuite, même mention
    for u, f in presentes.items():
        if f["annee"] != "M1":
            continue
        for lien in fiches[u]["champs"].get("poursuite_liens_internes", {}).get("valeur") or []:
            m1_vers[lien["vers"].rstrip("/")].append(u)
    neuves, dehors = [], []
    for a in absentes:
        if a["cle_de_diplome_seulement"]:
            neuves.append({**{k: a[k] for k in ("url", "intitule", "annee", "cles")}, "voie": "insersup"})
            continue
        m1 = [u for u in m1_vers.get(a["url"].rstrip("/"), [])
              if a["annee"] == "M2" and fiches[u].get("parent") and fiches[u].get("parent") == fiches[a["url"]].get("parent")]
        if m1:
            neuves.append({"url": a["url"], "intitule": a["intitule"], "annee": a["annee"],
                           "cles": sorted({i for u in m1 for i in presentes[u]["identifiants"]["base"]}),
                           "voie": "m1_de_la_mention", "m1_site": sorted(m1)})
        else:
            dehors.append({k: a[k] for k in ("url", "intitule", "annee")})
    sortie = {"source": {"fichier": "docs/universites/dauphine/rattachement.json",
                         "base": r["reference"]["base"]["sha256"][:12]},
              "neuves": neuves, "sans_cle": dehors,
              "comptes": {"neuves": len(neuves), "sans_cle": len(dehors),
                          "neuves_par_voie": dict(Counter(n["voie"] for n in neuves)),
                          "neuves_par_annee": dict(Counter(n["annee"] for n in neuves))}}
    (DOSSIER / "lot" / "fiches_neuves.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n",
                                                        encoding="utf-8")
    print(json.dumps(sortie["comptes"], ensure_ascii=False))


if __name__ == "__main__":
    main()
