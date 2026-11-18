"""V3b couche 1 : lignes de places 2026 par programme et par école, tirées du PDF du ministère (contrôle T-V3B-PLACES).

Source : « Nombre de places offertes au titre de la session de concours 2026, par les établissements d'enseignement
supérieur techniques privés et consulaires » (PDF statique du ministère, février 2026), copie dans
`_orientai-ref/v3b-mesures-2026-11-17/textes/annexes/places_concours_2026.pdf`. Lecture seule, gratuit.

Méthode : `pdftotext -bbox-layout` (poppler) donne chaque ligne de texte avec ses coordonnées ; `pdftoppm` rend chaque
page à 72 points par pouce (un pixel = un point du PDF) et les filets du tableau se lisent dans l'image : une rangée de
pixels sombres sur plus de la moitié de la largeur est un filet horizontal (bord de ligne), une colonne de pixels
sombres sur plus de 60 % de la hauteur du tableau est un filet vertical (bord de colonne). Chaque ligne de texte va à
la cellule qui la contient. Une ligne du tableau dont la première cellule est vide ou commence par une minuscule ou une
parenthèse, en haut de page, est la suite de la ligne de la page précédente. Premier essai (écart vertical entre
cellules) écarté le 18/11 : il fusionnait des lignes serrées (ESCE, ESSEC et GEM, page 9).

Sortie : `places_2026_lignes.json` (une entrée par programme et par école : annexe, pages, texte de chaque colonne,
couples (libellé, nombre) lus dans chaque cellule). La lecture des nombres est une PROPOSITION : la relecture compare
chaque entrée à la page du PDF (`RELECTURE-places-lignes.md`). Un compte nul fait échouer le script.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
PDF = Path.home() / "projets/_orientai-ref/v3b-mesures-2026-11-17/textes/annexes/places_concours_2026.pdf"
SORTIE = ICI / "places_2026_lignes.json"

# Noms des colonnes par annexe (en-têtes du PDF, lus page 2, 3, 8, 41, 50).
COLONNES = {
    2: ["ecole_programme", "prepa_banque", "prepa_places", "ast1_banque", "ast1_places", "ast2_banque", "ast2_places"],
    3: ["ecole_programme", "principale_banque", "principale_places", "ast_1re_annee", "ast_2e_annee", "ast_3e_annee",
        "ast_4e_annee"],
    4: ["ecole_programme", "principale_banque", "principale_places", "ast_1re_annee", "ast_2e_annee", "ast_3e_annee",
        "ast_4e_annee"],
    5: ["ecole_programme", "principale_banque", "principale_places", "ast_1re_annee", "ast_2e_annee", "ast_3e_annee",
        "ast_4e_annee"],
}
ENTETE = re.compile(r"^(ÉCOLES|PROGRAMMES|BANQUE|Banque|NB DE|Nb de|PLACES|CONCOURS (CLASSES|ET ADMISSIONS)|"
                    r"PRÉPARATOIRES|GRANDES ÉCOLES|TITRES|ADMISSIONS (PRINCIPALES|SUR TITRES)|PRINCIPALES|propre|"
                    r"Concour$|s propre$|/$|Admissio$|n sur$|dossier$|année$|en 1ère|en 2ème|en 3ème|en 4ème)")


def lignes_pdf() -> list[dict]:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "p.html"
        subprocess.run(["pdftotext", "-bbox-layout", str(PDF), str(out)], check=True)
        t = out.read_text(encoding="utf-8")
    res = []
    for num, corps in enumerate(re.findall(r'<page width="[\d.]+" height="[\d.]+">(.*?)</page>', t, re.S), 1):
        for x0, y0, x1, y1, inner in re.findall(
                r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>', corps, re.S):
            mots = [html.unescape(m) for m in re.findall(r">([^<]+)</word>", inner)]
            res.append({"page": num, "x": float(x0), "y": float(y0), "h": float(y1) - float(y0), "t": " ".join(mots)})
    return res


def filets(page: int, dossier: Path, y_min: float = 0, y_max: float = 10_000) -> tuple[list[int], list[int]]:
    """(y des filets horizontaux, x des filets verticaux) de la page, en points, d'après son rendu à 72 dpi, dans la
    bande [y_min, y_max] : une page peut porter la fin d'une annexe et le début de la suivante (pages 2 et 7)."""
    import numpy as np
    f = next(dossier.glob(f"p-{page:02d}.pgm"))
    brut = f.read_bytes()
    tete = brut.split(b"\n", 3)
    w, h = map(int, tete[1].split())
    img = np.frombuffer(tete[3], dtype=np.uint8)[: w * h].reshape(h, w) < 128
    ys = [y for y in range(max(int(y_min), 0), min(int(y_max), h)) if img[y].sum() > 0.5 * w]
    hs = []
    for y in ys:                      # un filet épais compte une fois
        if not hs or y - hs[-1] > 2:
            hs.append(y)
    if len(hs) < 2:
        return hs, []
    zone = img[hs[0]: hs[-1] + 1]
    xs = [x for x in range(w) if zone[:, x].sum() > 0.6 * zone.shape[0]]
    vs = []
    for x in xs:
        if not vs or x - vs[-1] > 2:
            vs.append(x)
    # Un bord de ligne traverse la première colonne : les filets qui ne coupent que les autres colonnes séparent des
    # sous-lignes d'une même école (« BCE (campus Clermont) » / « BCE (campus Marrakech) ») et ne comptent pas.
    if len(vs) >= 2:
        x0, x1 = vs[0] + 3, vs[1] - 3
        hs = [y for y in hs if img[max(y - 1, 0): y + 2, x0:x1].any(axis=0).mean() > 0.8]
    return hs, vs


def couples(cellule: str) -> list[list]:
    """(libellé, nombre) lus dans une cellule : « Internationaux : 25 », « BCE 445 », « 1 100 », « AST : 10 »."""
    out, report = [], ""
    for m in re.finditer(r"([^\d:]*?)\s*:?\s*(\d+(?: \d{3})*)(?=\D|$)", cellule):
        lib, n = (report + m.group(1)).strip(" ,;-–()"), int(m.group(2).replace(" ", ""))
        if re.search(r"(Bac|bac|AST|année|ans?)\s*\+?$", lib) and n < 10:
            report = f"{lib} {n} "        # « Bac+3 », « AST 4 », « 2 ans » : pas un nombre de places, garde le libellé
            continue
        report = ""
        out.append([lib, n])
    return out


PAIRES = {2: [(1, 2, "prepa"), (3, 4, "ast_1re_annee"), (5, 6, "ast_2e_annee")], 3: [(1, 2, "principale")],
          4: [(1, 2, "principale")], 5: [(1, 2, "principale")]}


def portes(r: dict) -> list[dict]:
    """Une entrée par porte d'entrée : (colonne, libellé, texte des places, nombre lu). Banque et places sont appariées
    par la hauteur de leur ligne (même page, à 2 points près) ; une ligne de banque sans ligne de places à sa hauteur
    continue le libellé précédent (« BCE (campus » + « Clermont) »). Les colonnes d'admission sur titres des annexes 3
    à 5 portent « libellé : nombre » ou un nombre seul."""
    out, a = [], r["annexe"]
    for ib, ip, nom in PAIRES[a]:
        bl, pl = r["lignes"][ib], list(r["lignes"][ip])
        entrees = []
        for (pg, y, t) in bl:
            if entrees and not any(pg == q and abs(y - yy) <= 2 for q, yy, _ in pl):
                entrees[-1]["libelle"] += " " + t
            else:
                entrees.append({"page": pg, "y": y, "libelle": t, "places": ""})
        for (pg, y, t) in pl:
            cand = [e for e in entrees if (e["page"], e["y"]) <= (pg, y + 2)]
            (cand[-1] if cand else entrees.append({"page": pg, "y": y, "libelle": "", "places": ""}) or entrees[-1]
             )["places"] += (" " + t)
        for e in entrees:
            n = re.match(r"\s*(\d+(?: \d{3})*)", e["places"])
            out.append({"colonne": nom, "libelle": e["libelle"].strip(), "places_texte": e["places"].strip(),
                        "nombre": int(n.group(1).replace(" ", "")) if n else None, "page": e["page"]})
    if a in (3, 4, 5):
        for j, nom in ((3, "ast_1re_annee"), (4, "ast_2e_annee"), (5, "ast_3e_annee"), (6, "ast_4e_annee")):
            if j < len(r["cellules"]) and r["cellules"][j]:
                for lib, n in couples(r["cellules"][j]):
                    out.append({"colonne": nom, "libelle": lib, "places_texte": "", "nombre": n,
                                "page": r["lignes"][j][0][0]})
    return out


def main() -> None:
    lignes = lignes_pdf()
    # Annexe de chaque ligne : la dernière mention « Annexe N » lue avant elle.
    annexe, courant = [], 1
    for l in lignes:
        m = re.fullmatch(r"Annexe (\d)", l["t"].strip())
        if m:
            courant = int(m.group(1))
        annexe.append(courant)
    for l, a in zip(lignes, annexe):
        l["annexe"] = a
    data = [l for l in lignes if l["annexe"] >= 2 and not re.fullmatch(r"Annexe \d", l["t"].strip())]
    rows, prec, geo = [], None, {}
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-r", "72", "-gray", str(PDF), str(Path(tmp) / "p")], check=True)
        for page, ann in sorted({(l["page"], l["annexe"]) for l in data}):
            # Bande de l'annexe sur la page : du titre « Annexe N » (ou du haut de page) au titre suivant (ou au bas).
            titres = sorted((l["y"], int(l["t"].strip()[-1])) for l in lignes
                            if l["page"] == page and re.fullmatch(r"Annexe [2-5]", l["t"].strip()))
            haut = max([y for y, n in titres if n == ann] or [0])
            bas = min([y for y, n in titres if n > ann] or [10_000])
            geo[(page, ann)] = filets(page, Path(tmp), y_min=haut, y_max=bas)
    rubrique, rubrique_annexe = "", None
    for page, a in sorted({(l["page"], l["annexe"]) for l in data}):
        pl = [l for l in data if l["page"] == page and l["annexe"] == a]
        if a != rubrique_annexe:
            rubrique, rubrique_annexe = "", a
        hs, vs = geo[(page, a)]
        if len(hs) < 2 or len(vs) < 3:
            continue                      # page sans tableau (texte d'annexe, adresses des banques)
        cases = {}
        for l in pl:
            yc = l["y"] + l["h"] / 2
            r = [i for i in range(len(hs) - 1) if hs[i] <= yc < hs[i + 1]]
            c = [j for j in range(len(vs) - 1) if vs[j] <= l["x"] + 1 < vs[j + 1]]
            if r and c:
                cases.setdefault(r[0], {}).setdefault(c[0], []).append(l)
        ncol = len(vs) - 1
        premiere = True
        for r in sorted(cases):
            brutes = [[(page, round(x["y"], 1), x["t"]) for x in sorted(cases[r].get(j, []), key=lambda x: (x["y"], x["x"]))]
                      for j in range(ncol)]
            cells = [" ".join(t for _, _, t in c) for c in brutes]
            if re.match(r"^\s*(ÉCOLES|ECOLES)\b", cells[0]) or (not cells[0] and any(ENTETE.match(c) for c in cells if c)):
                continue                  # ligne d'en-tête
            if cells[0] and not any(cells[1:]) and re.fullmatch(r"[A-ZÉÈ' ]{3,}", cells[0]):
                rubrique = cells[0]       # rubrique de l'annexe (« SESAME », « CONCOURS EGC », « CONCOURS PROPRES »)
                premiere = False
                continue
            # Annexe 2 : chaque première cellule finit par « école) » ; une ligne coupée en bas de page ne finit pas.
            coupee = (a == 2 and prec is not None and prec["annexe"] == 2
                      and not prec["cellules"][0].rstrip().endswith(")"))
            # Annexes 3 à 5 : nom d'école en bas de page, programme en haut de la suivante (« Rennes School of
            # Business » / « Diplôme de gestion ... (Bac+3) », pages 7 et 8).
            coupee = coupee or (a >= 3 and prec is not None and prec["annexe"] == a
                                and "(Bac" not in prec["cellules"][0]
                                and re.match(r"^(Diplôme|Bachelor|Programme|Master|MSc)", cells[0]))
            suite = premiere and (not cells[0] or re.match(r"^[a-zéèàâ(/]", cells[0]) or not any(cells[1:]) or coupee)
            premiere = False
            if suite and prec is not None and prec["annexe"] == a and len(prec["cellules"]) == ncol:
                for i, c in enumerate(cells):
                    if c:
                        prec["cellules"][i] = (prec["cellules"][i] + " " + c).strip()
                        prec["lignes"][i] += brutes[i]
                if page not in prec["pages"]:
                    prec["pages"].append(page)
                continue
            prec = {"annexe": a, "pages": [page], "cellules": cells, "lignes": brutes,
                    "rubrique": rubrique if rubrique_annexe == a else ""}
            rows.append(prec)
    if not rows:
        raise SystemExit("compte nul : lignes du tableau")
    sortie = []
    for i, r in enumerate(rows, 1):
        noms = COLONNES[r["annexe"]] if len(r["cellules"]) == len(COLONNES[r["annexe"]]) else \
            [f"colonne_{j}" for j in range(len(r["cellules"]))]
        sortie.append({"n": i, "annexe": r["annexe"], "pages": r["pages"], "rubrique": r["rubrique"],
                       "ecole_programme": r["cellules"][0],
                       "colonnes": {noms[j]: c for j, c in enumerate(r["cellules"]) if j and c},
                       "nombres_lus": {noms[j]: couples(c) for j, c in enumerate(r["cellules"]) if j and c},
                       "portes": portes(r)})
    bilan = {"pdf_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest()[:12], "lignes_pdf": len(lignes),
             "lignes_tableau": len(sortie), "par_annexe": dict(Counter(r["annexe"] for r in sortie)),
             "colonnes_hors_modele": sum(1 for r in sortie if "colonne_1" in r["colonnes"] or "colonne_1" in
                                         r["nombres_lus"])}
    SORTIE.write_text(json.dumps({"bilan": bilan, "lignes": sortie}, ensure_ascii=False, indent=1) + "\n",
                      encoding="utf-8")
    print(json.dumps(bilan, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
