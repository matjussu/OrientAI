"""B23 : fréquence, sur les archives des bancs, des réponses qui disent comme un compte de formations le nombre de
candidats d'un `trouver_formation` tronqué (« 985 candidat(s), les 10 plus proches »). Lecture seule, aucun modèle.

Deux formes d'archive :
- celles qui gardent la sortie des outils (`outils[].texte`) : le nombre de candidats y est lu tel que le modèle l'a vu ;
- celles qui ne gardent que les événements du flux (`evenements`) : l'appel est rejoué sur la base passée en argument,
  le nombre obtenu est marqué « rejoué » (la base de l'époque pouvait différer).

Un tour est compté une fois (clé : texte de la réponse). Sortie : un JSON par tour concerné, puis un résumé.

    PYTHONPATH=. python3 docs/couverture/b23/mesure_b23.py <base.sqlite> > docs/couverture/b23/mesure_b23.json
"""
import glob
import hashlib
import json
import re
import sys

from src.v2.outils import Outils

RE_CAND = re.compile(r"^(\d+) candidat\(s\)(, les (\d+) plus proches)?")
SEP = "[   ]?"
VERBES = re.compile(r"recens|compt|répertori|référenc|il y a|il existe|existe|en tout|au total|trouvé|liste", re.I)
NOMS = re.compile(r"\b(BTS|BUT|CPGE|MPSI|MP2I|PASS|LAS|formations?|licences?|masters?|écoles?|lycées?|établissements?)\b")

o = Outils(chemin_base=sys.argv[1])


def motif_nombre(n):
    s = str(n)
    groupes = []
    while s:
        groupes.insert(0, s[-3:])
        s = s[:-3]
    return re.compile(r"(?<![\d,.])" + SEP.join(groupes) + r"(?![\d,]|\s?%)")


def phrases(texte):
    return [p.strip() for p in re.split(r"(?<=[.!?:])\s+|\n+", texte) if p.strip()]


def rejouer(arguments):
    a = arguments if isinstance(arguments, str) else json.dumps(arguments, ensure_ascii=False)
    try:
        r = o.executer("trouver_formation", a)
    except Exception as e:  # noqa: BLE001 - un appel archivé invalide est dit, pas compté
        return None, None, f"rejeu impossible : {e}"
    m = r.meta or {}
    return m.get("nb_candidats"), m.get("montres"), m.get("groupe_meilleur_score")


def autres_sorties(d):
    return [x.get("texte") or "" for x in d.get("outils") or [] if isinstance(x, dict) and x.get("nom") != "trouver_formation"]


def appels_de(d):
    """(N, montres, origine) pour chaque trouver_formation du tour."""
    out = []
    for x in d.get("outils") or []:
        if x.get("nom") != "trouver_formation":
            continue
        m = RE_CAND.match(x.get("texte") or "")
        if m:
            n = int(m.group(1))
            n_r, _, groupe = rejouer(x.get("arguments"))
            out.append({"arguments": x.get("arguments"), "nb_candidats": n,
                        "montres": int(m.group(3)) if m.group(3) else n, "origine": "archive",
                        # le groupe vient de la base actuelle : il ne vaut pour l'archive que si N y est le même
                        "nb_candidats_rejoue": n_r,
                        "groupe_meilleur_score_rejoue": groupe if isinstance(groupe, int) else None})
        elif x.get("execute") is not False and x.get("texte") and not x.get("erreur"):
            out.append({"arguments": x.get("arguments"), "nb_candidats": None, "montres": None,
                        "origine": "archive, texte sans compte : " + x["texte"][:60]})
    return out


def appels_evenements(evs):
    out = []
    for e in evs:
        if e.get("type") != "done":
            continue
        fil = e.get("fil")
        if isinstance(fil, dict):
            for a in fil.get("appels") or []:
                if a.get("nom") == "trouver_formation" and not a.get("erreur"):
                    n, montres, groupe = rejouer(a.get("arguments"))
                    out.append({"arguments": a.get("arguments"), "nb_candidats": n, "montres": montres,
                                "groupe_meilleur_score_rejoue": groupe if isinstance(groupe, int) else None,
                                "origine": groupe if isinstance(groupe, str) else "rejoué sur la base passée en argument"})
    if not out and any(e.get("outil") == "trouver_formation" for e in evs):
        out.append({"arguments": None, "nb_candidats": None, "montres": None,
                    "origine": "appel sans arguments archivés"})
    return out


def tours(x, chemin, parent=None):
    if isinstance(x, dict):
        if isinstance(x.get("outils"), list) and any(isinstance(o_, dict) for o_ in x["outils"]):
            rep = x.get("reponse_rendue") or x.get("reponse") or x.get("answer")
            if rep is None and parent:
                rep = parent.get("reponse_rendue") or parent.get("reponse") or parent.get("answer")
            q = x.get("question") or (parent or {}).get("question")
            yield chemin, q, rep, appels_de(x), autres_sorties(x)
            return
        if isinstance(x.get("evenements"), list):
            rep = "".join(e.get("content", "") for e in x["evenements"] if e.get("type") == "token")
            yield chemin, x.get("question"), rep, appels_evenements(x["evenements"]), []
            return
        for v in x.values():
            yield from tours(v, chemin, x)
    elif isinstance(x, list):
        for v in x:
            yield from tours(v, chemin, parent)


def charger(f):
    if f.endswith(".jsonl"):
        for ligne in open(f, encoding="utf-8"):
            if ligne.strip():
                yield json.loads(ligne)
    else:
        yield json.load(open(f, encoding="utf-8"))


vus = {}
fichiers = sorted(f for f in glob.glob("results/**/*.json*", recursive=True)
                  if f.endswith((".json", ".jsonl")) and "trouver_formation" in open(f, errors="ignore").read())
for f in fichiers:
    for obj in charger(f):
        for chemin, q, rep, appels, autres in tours(obj, f):
            if not appels or not rep:
                continue
            cle = hashlib.sha256(rep.strip().encode()).hexdigest()[:16]
            if cle in vus:
                vus[cle]["fichiers"].append(chemin)
                continue
            tronques = [a for a in appels if a["nb_candidats"] and a["montres"] and a["nb_candidats"] > a["montres"]]
            dits = []
            for a in tronques:
                mo = motif_nombre(a["nb_candidats"])
                g = a.get("groupe_meilleur_score_rejoue")
                if a.get("nb_candidats_rejoue") not in (None, a["nb_candidats"]):
                    g = None  # base différente : le groupe rejoué ne vaut pas pour l'archive
                # le même nombre rendu comme un compte par un autre outil (« 20 formation(s) trouvée(s) ») : coïncidence
                autre = any(re.search(r"(?m)^" + mo.pattern + r" (formation|résultat|master)", t) for t in autres)
                dits += [{"nb_candidats": a["nb_candidats"], "groupe_meilleur_score_rejoue": g,
                          # N au-delà du groupe au meilleur score : des correspondances partielles comptées (B23) ;
                          # N égal au groupe : toutes les fiches correspondent à la requête entière, le compte est juste
                          "partielles_comptees": None if g is None else a["nb_candidats"] > g,
                          "meme_nombre_rendu_par_un_autre_outil": autre,
                          "faute_b23": None if g is None else (a["nb_candidats"] > g and not autre),
                          "phrase": p} for p in phrases(rep) if mo.search(p)]
            comptes = [p for p in phrases(rep)
                       if VERBES.search(p) and NOMS.search(p)
                       and any(int(re.sub(r"\D", "", n)) > 10 for n in re.findall(r"\d[\d   ]*\d|\d", p)
                               if re.sub(r"\D", "", n) and len(re.sub(r"\D", "", n)) < 6)]
            expo = [a for a in tronques if a.get("groupe_meilleur_score_rejoue") is not None
                    and a.get("nb_candidats_rejoue") in (None, a["nb_candidats"])
                    and a["nb_candidats"] > a["groupe_meilleur_score_rejoue"]]
            vus[cle] = {"fichiers": [chemin], "expose_b23": bool(expo), "question": (q or "")[:200], "appels": appels,
                        "tronques": len(tronques), "nombre_de_candidats_dit": dits, "phrases_de_compte": comptes}

tous = list(vus.values())
avec = [t for t in tous if t["appels"]]
tronq = [t for t in avec if t["tronques"]]
dits = [t for t in tronq if t["nombre_de_candidats_dit"]]
resume = {
    "fichiers_lus": len(fichiers),
    "tours_uniques_avec_trouver_formation": len(avec),
    "dont_au_moins_un_appel_tronque": len(tronq),
    "dont_nombre_de_candidats_repris_dans_la_reponse": len(dits),
    "dont_partielles_comptees": sum(1 for t in dits if any(x["partielles_comptees"] for x in t["nombre_de_candidats_dit"])),
    "dont_faute_b23": sum(1 for t in dits if any(x["faute_b23"] for x in t["nombre_de_candidats_dit"])),
    "tours_exposes_appel_tronque_avec_correspondances_partielles": sum(1 for t in tronq if t["expose_b23"]),
    "appels_sans_compte_lisible": sum(1 for t in avec for a in t["appels"] if a["nb_candidats"] is None),
}
json.dump({"resume": resume, "tours_nombre_dit": dits,
           "tours_tronques_phrases_de_compte": [t for t in tronq if t["phrases_de_compte"] and t not in dits]},
          sys.stdout, ensure_ascii=False, indent=1)
print(json.dumps(resume, ensure_ascii=False), file=sys.stderr)
