"""V3b couche 1, B528 : dossier FERMÉ du relecteur indépendant de la table des places (demande de Jarvis du 18/11).

Échantillon, graine 20261123 (écrite avant le tirage) :
- les 20 lignes du document qui changent entre la table relue du 18/11 (commit 4190f7ec) et la table refaite, au-delà du
  seul recollage « Concour s propre » -> « Concours propre » : 17 où un nombre ou un campus change, 3 où le libellé change
  autrement (emlyon x2, Kedge) ; Jarvis en attendait 19 (59 moins 40), le compte exact est rendu ici ;
- 40 lignes tirées au hasard parmi les 232 autres.
Pour chaque ligne : le nom de l'école et du programme (première colonne du document, pour la repérer), l'annexe, et
l'IMAGE de chaque page entière où elle se trouve. RIEN de la table : ni nombre, ni libellé, ni campus. Les en-têtes de
colonnes : image de la première page de chaque annexe. Ordre mélangé avec la même graine.

Le générateur échoue si un fichier manque, si une ligne de l'échantillon n'est pas écrite, si une image manque, ou si un
libellé de porte de la table figure dans un fichier du relecteur (aucune liste coupée, aucune fuite). Les valeurs de
Claudette 2 sont écrites hors du dossier. Ne réécrit jamais un dossier existant. Lecture seule de la table.
"""
from __future__ import annotations

import csv
import io
import json
import random
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
PDF = Path.home() / "projets/_orientai-ref/v3b-mesures-2026-11-17/textes/annexes/places_concours_2026.pdf"
SORTIE = Path.home() / "projets/_orientai-ref/v3b-relecture-places-2026-11-18"
VALEURS = Path.home() / "projets/_orientai-ref/v3b-relecture-places-2026-11-18-valeurs-claudette2"
GRAINE = 20261123
AVANT = "4190f7ec"
N_HASARD = 40


def lire(texte: str) -> list[dict]:
    return list(csv.DictReader(io.StringIO(texte), delimiter=";"))


def main() -> None:
    if SORTIE.exists() and any(SORTIE.iterdir()):
        raise SystemExit(f"{SORTIE} existe déjà et n'est pas vide : rien n'est écrasé")
    avant = lire(subprocess.run(["git", "show", f"{AVANT}:data/reference/v3b_places_2026.csv"], cwd=DEPOT,
                                capture_output=True, text=True, check=True).stdout)
    apres = lire((DEPOT / "data/reference/v3b_places_2026.csv").read_text(encoding="utf-8"))

    def portes(rows):
        d = defaultdict(Counter)
        for r in rows:
            d[int(r["n"])][(r["porte_colonne"], r["nombre"], r.get("campus", ""),
                            r["porte_libelle"].replace("Concour s propre", "Concours propre"))] += 1
        return d
    a, b = portes(avant), portes(apres)
    changees = sorted(n for n in b if a[n] != b[n])
    if len(changees) != 20:
        raise SystemExit(f"lignes changées au-delà du recollage : {len(changees)}, attendu 20 (mesure du 18/11)")
    rng = random.Random(GRAINE)
    autres = sorted(set(b) - set(changees))
    ech = changees + rng.sample(autres, N_HASARD)
    rng.shuffle(ech)
    par_n = defaultdict(list)
    for r in apres:
        par_n[int(r["n"])].append(r)
    # Page de l'EN-TÊTE de chaque annexe : celle qui porte le titre « Annexe N » (défaut du 18/11 : la première page
    # portant une ligne de l'annexe donnait 41 et 50, alors que les en-têtes des annexes 4 et 5 sont en bas des pages 40
    # et 49).
    annexe_premiere_page = {}
    texte_pdf = subprocess.run(["pdftotext", "-layout", str(PDF), "-"], capture_output=True, text=True,
                               check=True).stdout.split("\f")
    for i, page_txt in enumerate(texte_pdf, 1):
        for m in re.finditer(r"^Annexe ([2-5])\s*$", page_txt, re.M):
            annexe_premiere_page.setdefault(m.group(1), i)
    if sorted(annexe_premiere_page) != ["2", "3", "4", "5"]:
        raise SystemExit(f"en-têtes d'annexes introuvables : {annexe_premiere_page}")
    pages = sorted({int(p) for n in ech for p in par_n[n][0]["pages"].split()} | set(annexe_premiere_page.values()))
    SORTIE.mkdir(parents=True, exist_ok=True)
    (SORTIE / "pages").mkdir()
    VALEURS.mkdir(parents=True, exist_ok=True)
    for p in pages:
        subprocess.run(["pdftoppm", "-r", "110", "-f", str(p), "-l", str(p), "-png", "-singlefile", str(PDF),
                        str(SORTIE / "pages" / f"p-{p:02d}")], check=True)
    index = ["# Relecture indépendante : places offertes aux concours 2026 (V3b couche 1, 18/11/2026)", "",
             "Source : « Places offertes, session de concours 2026, établissements d'enseignement supérieur techniques "
             "privés et consulaires » (ministère, février 2026), annexes 2 à 5. Les pages sont fournies en image, "
             "entières, dans `pages/`.", "",
             "Chaque fichier `P-*.md` nomme UNE ligne du tableau (école et programme, comme dans la première colonne) et "
             "les pages où elle se trouve. Pour cette ligne, recopie toi-même, porte par porte (une porte = un nombre de "
             "places dans une case) :", "",
             "1. la colonne, avec l'en-tête du document (images des en-têtes ci-dessous) ;",
             "2. le libellé tel qu'il est écrit dans la case (ou « aucun ») ;",
             "3. le nombre de places ; ou « NC » si le document écrit NC (non communiqué) ;",
             "4. le campus, si la case nomme une ville ou un campus (sinon « aucun ») ;",
             "5. tout chiffre de la case qui n'est PAS un nombre de places : ordinal (« 1ère », « 2ème »), année "
             "(« 25/26 »), niveau (« Bac+3 », « niveau 6 »), durée, chiffre d'un libellé (« AST 2 », « D1 ») ; dis-le "
             "et ne le compte pas ;",
             "6. un nombre « dont » compris dans un autre : dis-le.", "",
             "Ne devine pas : une case illisible ou ambiguë se dit « illisible » ou « ambigu ». Tu n'as accès ni au dépôt "
             "OrientIA ni à une table déjà écrite.", "",
             "Réponds dans `REPONSES.md`, un bloc par fichier :", "",
             "```", "## P-01", "- <colonne> | <libellé> | <nombre ou NC> | <campus> | <remarque>", "- ...", "```", "",
             "## En-têtes de colonnes (première page de chaque annexe)", ""]
    index += [f"- annexe {a_} : `pages/p-{p:02d}.png`" for a_, p in sorted(annexe_premiere_page.items())]
    index += ["", "## Fichiers", ""]
    valeurs = ["# Valeurs de Claudette 2 (à NE PAS donner au relecteur)", "",
               f"Graine {GRAINE}. Lignes changées au-delà du recollage (20) : {changees}.", ""]
    libelles = {r["porte_libelle"] for r in apres if len(r["porte_libelle"]) >= 6}
    for i, n in enumerate(ech, 1):
        r0 = par_n[n][0]
        pg = [int(p) for p in r0["pages"].split()]
        texte = [f"# P-{i:02d}", "", f"- ligne du tableau (première colonne) : « {r0['ecole_programme']} »",
                 f"- annexe {r0['annexe']} ; page(s) {', '.join(map(str, pg))} : "
                 + ", ".join(f"`pages/p-{p:02d}.png`" for p in pg),
                 "", "Recopie chaque porte de cette ligne (voir INDEX.md)."]
        corps = "\n".join(texte) + "\n"
        fuite = [l for l in libelles if l in corps and l not in r0["ecole_programme"]]
        if fuite:
            raise SystemExit(f"P-{i:02d} : libellé de la table dans le fichier du relecteur : {fuite[:3]}")
        (SORTIE / f"P-{i:02d}.md").write_text(corps, encoding="utf-8")
        index.append(f"- `P-{i:02d}.md`")
        valeurs.append(f"## P-{i:02d} = ligne {n}{' (CHANGÉE)' if n in changees else ''} : {r0['ecole_programme'][:80]}")
        valeurs += [f"- {r['porte_colonne']} | {r['porte_libelle'] or 'aucun'} | {r['nombre'] or ('NC' if r['porte_libelle'].startswith('non communiqué') else '')} | "
                    f"{r.get('campus') or 'aucun'}" for r in par_n[n]]
    (SORTIE / "INDEX.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    (VALEURS / "VALEURS-claudette2.md").write_text("\n".join(valeurs) + "\n", encoding="utf-8")
    ecrits = sorted(SORTIE.glob("P-*.md"))
    images = {p.name for p in (SORTIE / "pages").glob("*.png")}
    if len(ecrits) != len(ech) or any(f"p-{p:02d}.png" not in images for p in pages):
        raise SystemExit(f"dossier incomplet : {len(ecrits)} fichiers sur {len(ech)}, images {len(images)} sur {len(pages)}")
    print(json.dumps({"fichiers": len(ecrits), "changees": len(changees), "hasard": N_HASARD, "pages": len(pages),
                      "dossier": str(SORTIE), "valeurs": str(VALEURS)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
