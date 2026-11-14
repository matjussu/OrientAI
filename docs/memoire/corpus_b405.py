#!/usr/bin/env python3
"""B405 (lot M4, option 1 retenue par Jarvis le 14/11) : le calendrier Parcoursup 2027 devient une source officielle du
corpus, et la section Clairière qui le disait « pas encore publié » est retirée.

- Copie : l'extraction du PDF officiel, À L'OCTET, la même que celle du site (`docs/comptes/sources/calendrier-parcoursup-
  2027.txt` du dépôt OrientAI_Platform, `origin/main`, relue le 05/11 ; `pdftotext -raw`). PDF : `docs/couverture/l0/
  sources/calendrier-parcoursup-2027.pdf`, sha 9f7b7878ae35, URL vérifiée par Jarvis le 14/11 (le `_1`, pas `-805.pdf`
  ni `-805_0.pdf`, qui ont d'autres empreintes).
- Sections : découpées par étape, entre des repères pris dans l'extraction (rien n'est retapé, règle 13 iii).
- `clairiere-reperes-01` retirée de `sections.jsonl`, et son paragraphe de la copie `clairiere-reperes.txt` (empreinte
  remise à jour dans `sources.json`).

N'est pas lancé seul : avec la fiche B404, pour un seul changement du corpus et un seul calcul d'embeddings (payant, sur
le go de Jarvis). Usage : python docs/memoire/corpus_b405.py <dossier du corpus> [--extraction <fichier>]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

SITE = Path.home() / "projets/OrientAI_Platform"
EXTRACTION = "docs/comptes/sources/calendrier-parcoursup-2027.txt"
PDF_SHA = "9f7b7878ae357d899151b25925dc77527314b94fb22336067ca9a74d67c593a7"
URL = "https://www.parcoursup.gouv.fr/sites/default/files/database/documents/2026-10/calendrier-parcoursup-2027-805_1.pdf"
ID = "psup-calendrier-2027"
# (titre indexé, premier repère inclus, dernier repère inclus), tous lus dans l'extraction.
DECOUPE = [
    ("Calendrier Parcoursup 2027 : s'informer et découvrir les formations, ouverture de la carte (décembre 2026)",
     "Octobre 2026 > janvier 2027", "des formations 2027 sur parcoursup.gouv.fr"),
    ("Calendrier Parcoursup 2027 : inscription, vœux et confirmation (18 janvier au 1er avril 2027)",
     "18 janvier > 11 mars > 1er", "avril 2027."),
    ("Calendrier Parcoursup 2027 : phase d'admission, réponses et phase complémentaire (juin à septembre 2027)",
     "Mardi 1er", "JEUDI 9 SEPTEMBRE 2027 - Fin de la phase complémentaire"),
]
REPERES_RETIRE = "clairiere-reperes-01"


def lire_extraction(chemin: str | None) -> bytes:
    if chemin:
        return Path(chemin).read_bytes()
    return subprocess.run(["git", "-C", str(SITE), "show", f"origin/main:{EXTRACTION}"], check=True, capture_output=True).stdout


def decouper(texte: str) -> list[tuple[str, str]]:
    sections, depuis = [], 0
    for titre, debut, fin in DECOUPE:
        i = texte.index(debut, depuis)
        j = texte.index(fin, i) + len(fin)
        sections.append((titre, texte[i:j]))
        depuis = j
    return sections


def appliquer(dossier: Path, extraction: bytes) -> dict:
    texte = extraction.decode("utf-8")
    if PDF_SHA not in texte:
        raise SystemExit("l'extraction ne nomme pas le PDF attendu (sha 9f7b7878ae35)")
    (dossier / "copies" / f"{ID}.txt").write_bytes(extraction)
    sources = json.loads((dossier / "sources.json").read_text(encoding="utf-8"))
    if any(s["source_id"] == ID for s in sources):
        raise SystemExit(f"{ID} existe déjà : rien n'est appliqué deux fois")
    sources.append({
        "source_id": ID, "organisme": "Parcoursup", "titre_page": "Calendrier Parcoursup 2026-2027", "url": URL,
        "date_publication": None, "date_publication_note": "non affichée dans le PDF ; dossier du site « 2026-10 »",
        "date_mise_a_jour": None, "date_releve": "2026-10-27", "releve_par": "Claudette",
        "licence": ("Licence Ouverte Etalab 2.0 (pied de page : « Sauf mention contraire, tous les contenus de ce site sont "
                    "sous licence etalab-2.0 »), https://www.parcoursup.gouv.fr/ ; le PDF ne porte pas de mention propre "
                    "(supposé couvert par le pied de page)"),
        "copie": f"data/procedures/copies/{ID}.txt", "sha256_copie": hashlib.sha256(extraction).hexdigest()})
    lignes = [json.loads(x) for x in (dossier / "sections.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    retiree = next(s for s in lignes if s["id"] == REPERES_RETIRE)
    lignes = [s for s in lignes if s["id"] != REPERES_RETIRE]
    for k, (titre, morceau) in enumerate(decouper(texte), start=1):
        lignes.append({"id": f"{ID}-{k:02d}", "source_id": ID, "theme": "T1", "titre": titre, "texte": morceau,
                       "campagne": "Parcoursup 2027", "statut": "en_vigueur", "texte_reglementaire": None,
                       "date_reverification": "2027-09-10"})
    (dossier / "sections.jsonl").write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in lignes), encoding="utf-8")
    # Le paragraphe faux sort aussi de la copie du document Clairière (son titre, son texte, la ligne vide qui suit).
    copie = dossier / "copies" / "clairiere-reperes.txt"
    c = copie.read_text(encoding="utf-8")
    bloc = f"{retiree['titre']}\n{retiree['texte']}\n\n"
    if c.count(bloc) != 1:
        raise SystemExit("paragraphe de clairiere-reperes-01 introuvable tel quel dans sa copie")
    copie.write_text(c.replace(bloc, ""), encoding="utf-8")
    for s in sources:
        if s["source_id"] == "clairiere-reperes":
            s["sha256_copie"] = hashlib.sha256(copie.read_bytes()).hexdigest()
    (dossier / "sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {"sections_ajoutees": len(DECOUPE), "section_retiree": REPERES_RETIRE}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dossier")
    ap.add_argument("--extraction")
    a = ap.parse_args()
    print(appliquer(Path(a.dossier), lire_extraction(a.extraction)))


if __name__ == "__main__":
    sys.exit(main())
