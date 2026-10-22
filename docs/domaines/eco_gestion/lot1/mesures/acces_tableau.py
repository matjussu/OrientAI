"""Tableau type x outil x formulation du test d'accès du lot 1 éco-gestion (METHODE.md, règle 1), avant et après.

Lit deux sorties de `acces_eco.py` (avant : code de main sur la base de prod ; après : code du lot sur la base du lot)
et écrit le tableau en Markdown. Règles de verdict, écrites avant de lire les sorties :
- recherche ou fiche (un type visé) : VERT si au moins une fiche du type visé est rendue, ROUGE sinon ou sur erreur ;
- metiers et suites : ROUGE sur erreur ou refus (« précise le niveau », « mention ... inconnue ») ; ROUGE si une prépa
  éco reçoit la chaîne des voies scientifiques (témoin B118) ; « pas encore relié » : ACCEPTÉ si le cas est dans
  ACCEPTES (avec sa décision), ROUGE sinon ; VERT sinon ;
- cas du droit (hors périmètre) : VERT si la note de domaine non couvert est rendue (recherches), sinon règle ci-dessus ;
- un ROUGE dont le cas était déjà ROUGE avant (même code de main, base de prod) est marqué PRÉ-EXISTANT : il ne vient pas
  du lot, il est porté au BACKLOG.

    python3 -I acces_tableau.py <avant.json> <apres.json> <sortie.md>
"""
import json
import sys

# Décisions qui acceptent explicitement une case « pas encore relié » (METHODE.md : corrigée ou explicitement acceptée).
ACCEPTES = {
    ("école de commerce", "metiers"): "Matteo 13393 : écoles de commerce sans métiers dans ce lot (école par école, contrat "
                                     "section 3)",
}


def verdict(x: dict) -> str:
    t = x["erreur"] or x["texte"]
    if x["erreur"] or t.startswith("erreur"):
        return "ROUGE (erreur ou refus)"
    if x["vise"]:
        return "VERT" if x["du_type_vise"] else "ROUGE (0 du type visé)"
    if x["dit_voies_scientifiques"]:
        return "ROUGE (chaîne des voies scientifiques)"
    if x["type"].startswith("droit") and x["outil"] != "metiers":
        return "VERT (note du domaine non couvert)" if x["note_domaine_non_couvert"] else "ROUGE (aucune note)"
    if x["pas_encore_relie"]:
        cle = (x["type"], x["outil"])
        return f"ACCEPTÉ ({ACCEPTES[cle]})" if cle in ACCEPTES else "ROUGE (pas encore relié)"
    return "VERT"


def court(x: dict | None) -> str:
    if x is None:
        return "non joué (fiche absente de la base)"
    t = (x["erreur"] or x["texte"]).replace("\n", " ").replace("|", "/")
    n = f"{x['du_type_vise']}/{x['fiches_rendues']} du type visé ; " if x["vise"] else ""
    return n + t[:90]


def main(avant: str, apres: str, sortie: str) -> int:
    a, b = json.load(open(avant, encoding="utf-8")), json.load(open(apres, encoding="utf-8"))
    cle = lambda x: (x["type"], x["formulation"], x["outil"], json.dumps(x["arguments"], sort_keys=True))  # noqa: E731
    par_avant = {cle(x): x for x in a["cas"]}
    lignes = ["| type | outil | formulation | avant | après | verdict après |", "|---|---|---|---|---|---|"]
    comptes: dict[str, int] = {}
    for x in b["cas"]:
        v = verdict(x)
        av = par_avant.get(cle(x))
        if v.startswith("ROUGE") and av is not None and verdict(av).startswith("ROUGE"):
            v = "PRÉ-EXISTANT (" + v + ", déjà rouge avant le lot)"
        comptes[v.split(" ")[0]] = comptes.get(v.split(" ")[0], 0) + 1
        lignes.append(f"| {x['type']} | {x['outil']} | {x['formulation']} | {court(av)} | {court(x)} | {v} |")
    entete = [f"Avant : code `{a['code']}` sur `{a['base']}` ; après : code `{b['code']}` sur `{b['base']}`.",
              f"Cas joués après : {len(b['cas'])} ; verdicts : {json.dumps(comptes, ensure_ascii=False)}.", ""]
    open(sortie, "w", encoding="utf-8").write("\n".join(entete + lignes) + "\n")
    print(json.dumps(comptes, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:4]))
