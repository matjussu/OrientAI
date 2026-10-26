"""Classement des écarts de T-ECO-ANCIENNES (sortie de `anciennes.py comparer`), par des règles écrites avant de les
appliquer. Un écart qu'aucune règle n'explique est « inattendu » ; le contrôle exige 0 inattendu. Témoin : une sortie
altérée d'un caractère sur une fiche hors du lot doit sortir « inattendu » (sinon le classement ne prouve rien).

Règles :
- `phrase_relies_dcg` : `metiers`, texte identique une fois la phrase des diplômes reliés d'avant remplacée par celle
  d'après (le DCG, relu en 13393, s'y ajoute) ;
- `masters_eco_compatibles` : `metiers` d'une licence, seules changent la ligne de compte « Masters compatibles avec
  cette licence » et des lignes ajoutées « - [[c-...]] master « X » : ... » dont X est une mention de master atteinte par
  une fiche du domaine (ses métiers sont relus depuis 13393) ;
- `fiche_decidee_ou_fil_eco` : la sortie porte sur une fiche dont le domaine a changé par décision
  (`eco_changements_domaine.csv`) ou dont un principal s'affiche « Économie et gestion » (elle entre dans le fil de
  l'éco-gestion : liens de mention, chiffre national InserSup) ;
- `recherche_ajouts` : recherche dont chaque fiche ajoutée est une fiche neuve du domaine, et dont toute fiche
  disparue l'est d'une liste tronquée ;
- `perimetre_vide` : texte identique une fois la phrase d'une recherche vide d'avant remplacée par celle d'après ;
- `fiches_lot_decidees` : un lot de la route /v2/fiches dont seules diffèrent des fiches de la règle précédente ;
- `mention_relue_13393_fiche_avant` : `metiers` d'une fiche d'avant qui atteint une mention de licence relue en 13393
  (mesure du 22/10 : une seule, psup:47244, double licence Informatique / Droit, qui voit les métiers de la licence
  Droit ; Matteo a validé la mention « depuis une double droit-éco », l'extension à cette fiche est À CONFIRMER).

    python3 -I anciennes_classer.py <ecarts.json> <base_lot.sqlite> <sortie.json>
"""
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

REF = Path(__file__).resolve().parents[5] / "data/reference/domaines"
RELIES_AVANT = "des certificats de spécialisation et des diplômes de santé"
RELIES_APRES = "des certificats de spécialisation, des diplômes de santé et le DCG"
VIDE_AVANT = "la base couvre en détail l'informatique, le numérique, la santé et les maths,"
VIDE_APRES = "la base couvre en détail l'informatique et le numérique, les maths, la santé, ainsi que l'économie et la gestion,"
ID = re.compile(r"\[((?:psup|psup_app|mm):[0-9A-Z]+)\]")


def texte(v: str) -> str:
    try:
        return json.loads(v)["texte"]
    except (ValueError, KeyError, TypeError):
        return v


def classer(cle: str, avant: str, apres: str, ctx: dict) -> str:
    sorte = cle.split("|")[0]
    ta, tb = texte(avant), texte(apres)
    if sorte == "metiers" and ta.replace(RELIES_AVANT, RELIES_APRES) == tb:
        return "phrase_relies_dcg"
    fiches = {p for p in cle.split("|")[1:] if ":" in p}
    if fiches & ctx["decidees_ou_fil"]:
        return "fiche_decidee_ou_fil_eco"
    if sorte == "metiers":
        la, lb = ta.splitlines(), tb.splitlines()
        retirees = [x for x in la if x not in lb]
        ajoutees = [x for x in lb if x not in la]
        compte = lambda x: x.startswith("Masters compatibles avec cette licence")  # noqa: E731
        masters = [re.match(r"- \[\[c-[0-9a-f]+\]\] master « (.+?) » :", x) for x in ajoutees if not compte(x)]
        if retirees and all(compte(x) for x in retirees) and all(m and m.group(1) in ctx["masters_eco"] for m in masters):
            return "masters_eco_compatibles"
    if sorte == "fiches":
        a, b = json.loads(avant)["fiches"], json.loads(apres)["fiches"]
        diff = {x.get("id") for x, y in zip(a, b) if x != y}
        if len(a) == len(b) and diff and diff <= ctx["decidees_ou_fil"]:
            return "fiches_lot_decidees"
    if sorte == "metiers" and fiches & ctx["fiches_avant_mention_13393"]:
        return "mention_relue_13393_fiche_avant"
    if sorte == "chercher":
        if ta.replace(VIDE_AVANT, VIDE_APRES) == tb:
            return "perimetre_vide"
        ia, ib = ID.findall(ta), ID.findall(tb)
        ajoutes, disparus = set(ib) - set(ia), set(ia) - set(ib)
        if ajoutes and ajoutes <= ctx["neuves_eco"] and (not disparus or "tronquée" in tb):
            return "recherche_ajouts"
    return "inattendu"


def main(ecarts: str, base: str, sortie: str) -> int:
    d = json.load(open(ecarts, encoding="utf-8"))
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    with (REF / "eco_domaines_avant.csv").open(encoding="utf-8") as fh:
        avant = {x["id"] for x in csv.DictReader(fh, delimiter=";")}
    with (REF / "eco_changements_domaine.csv").open(encoding="utf-8") as fh:
        decidees = {x["id"] for x in csv.DictReader(fh, delimiter=";")}
    relues = [r["mention_noeud"] for r in csv.DictReader(
        (REF.parent / "metiers/relecture_mentions.csv").open(encoding="utf-8"), delimiter=";") if r["message"] == "13393"]
    fiches_avant_13393 = {r[0] for m in relues for r in con.execute(
        "SELECT DISTINCT de FROM lien_lu WHERE vers = ? AND nature = 'releve_de'", (m,))} & avant
    fil_eco = {r[0] for r in con.execute("SELECT DISTINCT id FROM rangement_lu WHERE role = 'principal' AND cle = "
                                         "'eco_gestion'")} & avant
    ctx = {"decidees_ou_fil": decidees | fil_eco, "fiches_avant_mention_13393": fiches_avant_13393 - decidees - fil_eco,
           "neuves_eco": {r[0] for r in con.execute("SELECT id FROM formation WHERE domaine = 'eco_gestion'")} - avant,
           "masters_eco": {r[0] for r in con.execute("""SELECT DISTINCT n.libelle FROM noeud n JOIN lien r ON r.vers =
               n.noeud_id JOIN formation f ON f.id = r.de WHERE n.noeud_id LIKE 'dn:master:%' AND r.nature = 'releve_de'
               AND f.domaine = 'eco_gestion'""")}}
    par = {}
    for k, v in d["detail"].items():
        par.setdefault(classer(k, v["avant"], v["apres"], ctx), []).append(k)
    # Témoin : un écart fabriqué sur une fiche hors du lot (un caractère de plus dans une sortie restée identique).
    hors = next(k for k in sorted(d["detail"]) if k.startswith("metiers|"))
    v = d["detail"][hors]
    temoin = classer("v2_lire_fiche|psup:7596|essentiel", v["avant"], v["avant"].replace("Métiers", "Métierz", 1),
                     {**ctx, "decidees_ou_fil": set(), "fiches_avant_mention_13393": set()})
    doc = {"ecarts": d["ecarts"], "sorties_comparees": d["sorties_comparees"],
           "par_regle": {k: len(v) for k, v in sorted(par.items())}, "inattendus": par.get("inattendu", []),
           "fiches_decidees_ou_fil_eco": sorted(ctx["decidees_ou_fil"]),
           "fiches_avant_mention_13393": sorted(ctx["fiches_avant_mention_13393"]), "temoin_inattendu": temoin == "inattendu",
           "exemples": {k: v[:5] for k, v in par.items()}}
    Path(sortie).write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: doc[k] for k in ("sorties_comparees", "ecarts", "par_regle", "temoin_inattendu",
                                         "fiches_decidees_ou_fil_eco")}, ensure_ascii=False))
    return 0 if not doc["inattendus"] and doc["temoin_inattendu"] else 1


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:4]))
