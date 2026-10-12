"""Classe chaque sortie d'outil changée au rejeu (rejeu_lot.py comparer) par le motif du lot PASS/LAS qui la change.

    python3 -I classer_rejeu.py <rejeu_complet.json> <b31_changements_attendus.json> <base_lot.sqlite> > classement.json

Motifs attendus (CRITERE-pass-las.md, section 4, R-1) : lire_fiche d'un PASS ou d'une LAS (maillons courts, C1,
entrée en 2e année), A3 (voie santé par type, option dans la spécialité), A4 (LAS en domaine secondaire), A5
(trouver_formation santé), B31 (une des 11 fiches retypées, ou un compte de type qui bouge d'autant). Tout autre
changement est classé « INATTENDU » et doit être lu un par un avant l'éclaireur.
"""
import difflib, json, re, sqlite3, sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
b31 = {x["id"] for x in json.load(open(sys.argv[2], encoding="utf-8"))["attendus"]}
con = sqlite3.connect(f"file:{sys.argv[3]}?mode=ro", uri=True)
pass_las = {r[0] for r in con.execute("SELECT id FROM formation WHERE type IN ('pass','las')")}
SANTE = re.compile(r"\b(PASS|LAS|L\.AS|PACES|accès santé|médecine|sage-femme|pharmacie|maïeutique)\b", re.I)


def diff(av, ap):
    lignes = list(difflib.unified_diff((av or "").splitlines(), (ap or "").splitlines(), lineterm="", n=0))
    return ([l[1:] for l in lignes if l.startswith("+") and not l.startswith("+++")],
            [l[1:] for l in lignes if l.startswith("-") and not l.startswith("---")])


def ids(lignes):
    return set(re.findall(r"psup(?:_app)?:\d+", " ".join(lignes)))


def motif(outil, a, av, ap):
    plus, moins = diff(av, ap)
    touches = ids(plus) | ids(moins)
    texte = json.dumps(a, ensure_ascii=False)
    if outil == "lire_fiche":
        demandes = set(re.findall(r"psup(?:_app)?:\d+", texte))
        if demandes & pass_las:
            return "lire_fiche PASS/LAS"
        if demandes & b31:
            return "B31"
    if outil in ("chercher_formations", "trouver_formation") and plus and len(plus) == len(moins) == 1 \
            and plus[0].startswith("Filtres appliqués") and "voie santé lue comme un type" in plus[0]:
        return "A3 : règle d'intitulé seule, fiches rendues identiques"
    if outil in ("chercher_formations", "trouver_formation") and "bts" in (a.get("types") or []) and plus \
            and len(plus) == len(moins) and all(re.sub(r"\d+", "N", x) == re.sub(r"\d+", "N", y) for x, y in zip(plus, moins)):
        return "B31 : comptes BTS (+1 ou +2, vérifiés par verifier_b31_bts.py)"
    if outil in ("chercher_formations", "trouver_formation"):
        if any(l.startswith("Lu comme une demande de") for l in plus) or (
                SANTE.search(str(a.get("intitule_contient") or a.get("texte") or "")) and touches <= pass_las | b31):
            return "A3/A5 voie santé"
        if any(l.startswith("LAS (licences avec accès santé) rangées") for l in plus):
            return "A4 LAS en secondaire"
        if touches and touches <= b31:
            return "B31"
        if not touches and any(re.search(r"\d+ formation\(s\)", l) for l in plus):
            return "compte seul : à relire (B31 ?)"
    if outil == "lister_valeurs":
        return "B31 (comptes de types)"
    return "INATTENDU"


out, compte = [], {}
for outil, x in d["par_outil"].items():
    for c in x["liste"]:
        m = motif(outil, c["arguments"], c["avant"], c["apres"])
        compte[m] = compte.get(m, 0) + 1
        plus, moins = diff(c["avant"], c["apres"])
        out.append({"outil": outil, "motif": m, "arguments": c["arguments"], "plus": plus[:6], "moins": moins[:6]})
json.dump({"comptes": compte, "liste": out}, sys.stdout, ensure_ascii=False, indent=1)
