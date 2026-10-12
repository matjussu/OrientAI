"""Classe chaque sortie d'outil changée au rejeu (rejeu_lot.py comparer) par le motif du lot insertion qui la change.

    python3 -I classer_rejeu.py <comparaison.json> <base_lot.sqlite> <base_prod.sqlite> <rejeu_avant.json> > classement.json

Une fiche « du lot » : son état d'insertion change (taux propre gagné) ou elle reçoit le chiffre national (lu sur les deux
bases). Un changement est ATTENDU si l'appel lit au moins une fiche du lot ET si chaque ligne ajoutée ou retirée est une
ligne d'insertion (chiffre national, ligne InserJeunes, raison du manque) ou le compte des autres chiffres de la fiche.
Tout le reste est INATTENDU et se lit un par un avant l'éclaireur. Témoin : les appels de lire_fiche qui ne lisent aucune
fiche du lot, et qui ne doivent pas changer.
Les numéros de source (S1, S2...) sont neutralisés avant la comparaison : une fiche qui gagne une source d'insertion voit
ses sources renumérotées (mesuré le 12/10 sur psup_app:40651 : « Places ... S1 » devient « S2 », valeur inchangée). La
ligne « Sources : » est contrôlée à part : seules des sources d'insertion (InserJeunes, InserSup) peuvent s'y ajouter, aucune
ne peut en sortir.
"""
import difflib, json, re, sqlite3, sys
from collections import Counter

d = json.load(open(sys.argv[1], encoding="utf-8"))


def etats(p):
    c = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    cols = [x[0] for x in c.execute("select * from insertion_lue limit 1").description]
    taux = {}
    for r in c.execute("select * from insertion_lue"):
        x = dict(zip(cols, r))
        taux[x["id"]] = taux.get(x["id"], False) or any(x[k] is not None for k in x if k.startswith("taux_"))
    nat = {r[0] for r in c.execute("select distinct id from valeur_lue where champ like 'insertion_nationale_%'")}
    raisons = {r[0]: r[1] for r in c.execute("select id, raison from valeur_lue where champ = 'insertion'")}
    return taux, nat, raisons


tl, nl, rl = etats(sys.argv[2]); tp, np_, rp = etats(sys.argv[3])
lot = nl | {i for i in set(tl) | set(tp) if tl.get(i, False) != tp.get(i, False)} | {i for i in rl if rl.get(i) != rp.get(i)}
INSERTION = re.compile(r"national|insertion|InserJeunes|InserSup|apprenti|prédécesseur|emploi|poursui|sortants|"
                       r"diplômés|autres chiffres sur cette fiche", re.I)


NUM = re.compile(r"\bS\d+\b")
SOURCE_INSERTION = re.compile(r"InserJeunes|inserjeunes|InserSup|insersup", re.I)


def sources(t):
    l = [x for x in (t or "").splitlines() if x.startswith("Sources : ")]
    return {NUM.sub("", s).strip() for x in l for s in x[len("Sources : "):].split(" ; ")}


def diff(av, ap):
    a = [NUM.sub("S", x) for x in (av or "").splitlines() if not x.startswith("Sources : ")]
    b = [NUM.sub("S", x) for x in (ap or "").splitlines() if not x.startswith("Sources : ")]
    l = list(difflib.unified_diff(a, b, lineterm="", n=0))
    hors = [x[1:] for x in l if x[:1] in "+-" and not x.startswith(("+++", "---"))]
    sa, sb = sources(av), sources(ap)
    hors += [f"source retirée : {x}" for x in sa - sb] + [f"source ajoutée : {x}" for x in sb - sa
                                                          if not SOURCE_INSERTION.search(x)]
    return hors


def ids(a):
    v = a.get("id") or a.get("ids") or []
    return set([v] if isinstance(v, str) else v)


res = {"fiches_du_lot": len(lot), "par_outil": {}, "inattendus": []}
for outil, x in d["par_outil"].items():
    c = Counter()
    for ch in x["liste"]:
        lignes = diff(ch["avant"], ch["apres"])
        hors = [l for l in lignes if l.strip() and not INSERTION.search(l)]
        if ids(ch["arguments"]) & lot and not hors:
            c["ATTENDU"] += 1
        else:
            c["INATTENDU"] += 1
            res["inattendus"].append({"outil": outil, "arguments": ch["arguments"], "lignes_hors_insertion": hors[:6]})
    res["par_outil"][outil] = {"appels": x["appels"], "changes": x["changes"], **c}
temoin = [a for a in json.load(open(sys.argv[4], encoding="utf-8"))
          ["sorties"]["lire_fiche"] if not ids(a["arguments"]) & lot]
change = {json.dumps(ch["arguments"], sort_keys=True) for ch in d["par_outil"]["lire_fiche"]["liste"]}
res["temoin_lire_fiche_hors_lot"] = {"appels": len(temoin),
                                      "changes": sum(json.dumps(a["arguments"], sort_keys=True) in change for a in temoin)}
json.dump(res, sys.stdout, ensure_ascii=False, indent=1)
