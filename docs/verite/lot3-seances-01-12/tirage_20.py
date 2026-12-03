"""Tirage des 20 chiffres contrôlés, selon REGLE-20-chiffres.md (même dossier). Lit les 9 journaux des séances du
01/12 ; n'appelle aucun réseau. Usage : python3 tirage_20.py [--tous] > tirage.json"""
import json, re, sys
from pathlib import Path

SORTIE = Path.home() / "projets/clairiere/ref/seance-simulee-2026-12-01/sortie"
ELEVES = ["emma", "hugo", "ines", "karim", "lea", "manon", "sarah", "theo", "yanis"]
UNITES = r"places|candidats|candidatures|admis|dipl[ôo]m[ée]s|[ée]coles|formations|v[œo]eux|fiches|km"
NB = r"\d{1,3}(?:[   ]\d{3})+|\d+(?:,\d+)?"
RE_POURCENT = re.compile(rf"({NB})\s?%")
RE_EURO = re.compile(rf"({NB})\s?(?:€|euros)")
RE_COMPTE = re.compile(rf"({NB})\s+(?:{UNITES})\b", re.I)
RE_ATTENTE = re.compile(r"Tu as attendu \d+ secondes?")
RE_DATE = re.compile(r"\b\d{1,2}(?:er)?\s+(?:janv|févr|mars|avril|mai|juin|juil|août|sept|oct|nov|déc)\w*\.?", re.I)


def norm(n: str) -> str:
    return re.sub(r"[   ]", "", n)


def nombres_eleve(texte: str) -> list[tuple[str, str]]:
    """(forme, valeur normalisée) des chiffres candidats du message de l'élève, dans l'ordre du texte."""
    vus = []
    for forme, rx in (("pourcentage", RE_POURCENT), ("euros", RE_EURO), ("compte", RE_COMPTE)):
        for m in rx.finditer(texte):
            vus.append((m.start(), forme, norm(m.group(1)), m.group(0)))
    vus.sort()
    return [(f, v, brut) for _, f, v, brut in vus]


def nombres_bruts(texte: str) -> set[str]:
    texte = RE_DATE.sub(" ", texte)
    return {norm(m.group(0)) for m in re.finditer(NB, texte)}


def candidats(eleve: str) -> list[dict]:
    lignes = [json.loads(l) for l in (SORTIE / eleve / "journal.jsonl").open(encoding="utf-8")]
    prenom = next(d["persona"]["prenom"] for d in lignes if d.get("qui") == "seance" and "persona" in d)
    deja_ecrits: set[str] = set()
    derniere_question = ""
    lu = ""
    sortie = []
    for d in lignes:
        if d.get("qui") == "animateur":
            lu = RE_ATTENTE.sub(" ", d.get("texte", ""))
            continue
        if d.get("qui") == "pont" and d.get("geste") == "question":
            derniere_question = d.get("arg") or ""
            continue
        if d.get("qui") != prenom:
            continue
        texte = d.get("texte", "")
        if d.get("phase") in ("decouverte", "questions") and lu:
            nb_lu = nombres_bruts(lu)
            nb_question = nombres_bruts(derniere_question)
            for forme, valeur, brut in nombres_eleve(texte):
                if valeur in deja_ecrits or valeur in nb_question or valeur not in nb_lu:
                    continue
                if forme == "compte" and re.fullmatch(r"20[2-3]\d", valeur):
                    continue
                sortie.append({"eleve": eleve, "t": d["t"], "forme": forme, "valeur": valeur, "repris": brut,
                               "phrase_eleve": texte[max(0, texte.find(brut) - 160): texte.find(brut) + 80]})
        deja_ecrits |= nombres_bruts(texte)
        lu = ""
    vu, uniques = set(), []
    for c in sortie:
        if (c["eleve"], c["valeur"]) in vu:
            continue
        vu.add((c["eleve"], c["valeur"]))
        uniques.append(c)
    return uniques


def tirer(n: int = 20) -> tuple[list[dict], dict]:
    file = {e: candidats(e) for e in ELEVES}
    comptes = {e: len(v) for e, v in file.items()}
    tires, i = [], 0
    while len(tires) < n and any(i < len(v) for v in file.values()):
        for e in ELEVES:
            if i < len(file[e]) and len(tires) < n:
                tires.append(file[e][i])
        i += 1
    return tires, comptes


if __name__ == "__main__":
    if "--tous" in sys.argv:
        print(json.dumps({e: candidats(e) for e in ELEVES}, ensure_ascii=False, indent=1))
    else:
        tires, comptes = tirer()
        print(json.dumps({"candidats_par_eleve": comptes, "tires": tires}, ensure_ascii=False, indent=1))
