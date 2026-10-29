"""B277 (train P2, décision de Jarvis du 29/10, option a de K-P2f) : les règles des chaînes du lot L4 entrent dans le
corpus de `chercher_connaissance`, là où le modèle cherche déjà (éclaireur P2 du 29/10 : les 5 tours sans chaîne, S1, S3,
S4, S5 et S7, appelaient tous `chercher_connaissance`, aucun `suites` sur une fiche ; `results/demo/2026-10-29-p2-eclaireur/`).

Rejouable et idempotent : les sources et sections de ce script sont retirées puis réécrites. Rien n'est tapé : chaque
copie est le texte d'articles ou d'une page tiré de son brut par `docs/couverture/l4/chaines/construire_chaines.py`
(brut vérifié par son sha256, `data/raw/couverture_l4/`, relevé du 27/10/2026) ; chaque section est une citation déjà
validée d'une chaîne (`src/v2/*_chaine.json`), titrée par la phrase de sa règle.

Licences du corpus (`src/v2/connaissance.py`, LICENCES) : Code de l'éducation et CASF (texte officiel) ; page du ministère
de la Justice (Etalab). Les pages du CNB et de l'ENM (« citation courte, lien ») n'entrent pas : la condition de bac + 4 et
le premier concours de l'ENM sont pris sur la page du ministère de la Justice, qui les porte aussi.

    python3 -I docs/couverture/p2/b277_chaines_corpus.py
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
D = RACINE / "data/procedures"
_s = importlib.util.spec_from_file_location("chaines_l4_constr", RACINE / "docs/couverture/l4/chaines/construire_chaines.py")
CC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CC)

RELEVE = "2026-10-27T12:00Z"
REVERIF = "2027-10-27"
CODES = {
    "legi-code-education-chaines": ("code_education", "Code de l'éducation (extraits : diplômes du travail social, écoles "
                                    "d'art et de design, instituts d'études politiques) - Légifrance",
                                    "https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006071191"),
    "legi-casf-travail-social": ("casf", "Code de l'action sociale et des familles (extraits : formations et diplômes du "
                                 "travail social) - Légifrance",
                                 "https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006074069"),
}
JUSTICE = "justice-concours-enm-2026"
# Passages de la page du ministère de la Justice, chacun entre un début et une fin, extraits par `_passage`.
PASSAGES_JUSTICE = [
    ("Magistrat : qui peut s'inscrire aux concours de l'ENM (étudiants à bac + 4, diplôme de niveau bac + 4 minimum)",
     "Qui peut s’inscrire ?", "au 1er janvier 2026."),
    ("Magistrat : l'étudiant ou le nouveau diplômé s'inscrit au premier concours de l'ENM",
     "Vous êtes étudiant ou nouvellement diplômé", "premier concours"),
]


def _chaines() -> dict:
    return {c: json.loads((RACINE / f"src/v2/{c}_chaine.json").read_text(encoding="utf-8"))
            for c in ("travail_social", "ecoles_art", "iep", "droit")}


def construire() -> tuple[list[dict], list[dict], dict[str, str]]:
    chaines = _chaines()
    sources, sections, copies = [], [], {}
    for sid, (cle, titre_page, url) in CODES.items():
        regles = [r for c in chaines.values() for r in c["regles"] if r["source"] == cle and r.get("article")]
        articles = sorted({r["article"] for r in regles}, key=lambda a: (a[0], [int(x) for x in a[1:].split("-")]))
        blocs = {a: CC._article(cle, a) for a in articles}
        copie = "\n\n".join(f"Article {a}\n{blocs[a]}" for a in articles) + "\n"
        for k, r in enumerate(regles, 1):
            if r["citation"] not in blocs[r["article"]]:
                raise SystemExit(f"{sid} : citation de {r['cle']} absente de l'article {r['article']} du brut")
            sections.append({"id": f"{sid}-{k:02d}", "source_id": sid, "theme": "T5", "titre": r["phrase"],
                             "texte": r["citation"], "campagne": "permanent", "statut": "en_vigueur",
                             "texte_reglementaire": f"{titre_page.split(' (')[0]}, art. {r['article']}",
                             "date_reverification": REVERIF})
        copies[sid] = copie
        sources.append({"source_id": sid, "organisme": "Légifrance", "titre_page": titre_page, "url": url,
                        "date_publication": None, "date_mise_a_jour": None, "date_releve": RELEVE,
                        "releve_par": "Claudette 1 (lot L4, brut " + CC.BRUTS[cle][0] + ")",
                        "licence": "texte officiel (Légifrance)", "copie": f"data/procedures/copies/{sid}.txt"})
    page = CC._page("justice_enm")
    regle_31 = next(r for r in chaines["droit"]["regles"] if r["source"] == "justice_enm")
    morceaux = [(t, CC._passage(page, debut, fin, JUSTICE)) for t, debut, fin in PASSAGES_JUSTICE]
    morceaux.append((regle_31["phrase"], regle_31["citation"]))
    for k, (titre, texte) in enumerate(morceaux, 1):
        if texte not in page:
            raise SystemExit(f"{JUSTICE} : passage absent de la page : {texte[:60]}")
        sections.append({"id": f"{JUSTICE}-{k:02d}", "source_id": JUSTICE, "theme": "T5", "titre": titre, "texte": texte,
                         "campagne": "concours 2026", "statut": "en_vigueur", "texte_reglementaire": None,
                         "date_reverification": "2026-12-31"})
    copies[JUSTICE] = page + "\n"
    src = chaines["droit"]["sources"]["justice_enm"]
    sources.append({"source_id": JUSTICE, "organisme": "Ministère de la Justice",
                    "titre_page": "Magistrat : inscriptions au concours d'accès à l'École nationale de la magistrature",
                    "url": src["url"], "date_publication": None, "date_mise_a_jour": None, "date_releve": RELEVE,
                    "releve_par": "Claudette 1 (lot L4, brut " + CC.BRUTS["justice_enm"][0] + ")",
                    "licence": "Licence Ouverte Etalab 2.0 (site du ministère de la Justice)",
                    "copie": f"data/procedures/copies/{JUSTICE}.txt"})
    return sources, sections, copies


def main() -> int:
    sources, sections, copies = construire()
    mes = {s["source_id"] for s in sources}
    for sid, texte in copies.items():
        (D / "copies" / f"{sid}.txt").write_text(texte, encoding="utf-8")
    for s in sources:
        s["sha256_copie"] = hashlib.sha256((D / "copies" / f"{s['source_id']}.txt").read_bytes()).hexdigest()
    tout = [s for s in json.loads((D / "sources.json").read_text(encoding="utf-8")) if s["source_id"] not in mes]
    (D / "sources.json").write_text(json.dumps(tout + sources, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    lignes = [x for x in (D / "sections.jsonl").read_text(encoding="utf-8").splitlines()
              if x.strip() and json.loads(x)["source_id"] not in mes]
    lignes += [json.dumps(x, ensure_ascii=False) for x in sections]
    (D / "sections.jsonl").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(json.dumps({"sources": len(sources), "sections": len(sections)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
