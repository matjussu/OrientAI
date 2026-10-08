"""B23, question QB (go de Matteo 11869 : mesure gratuite, aucun code) : la ligne T2 des ex æquo coupés de
`trouver_formation` (« E candidats ont le même score que le 10e, dont C non montrés ») est-elle reprise dans les
réponses archivées, et quand le 10e n'a qu'une correspondance partielle ? Lecture seule, aucun modèle, aucun rejeu.

Seules les archives qui gardent la sortie des outils (`outils[].texte`) sont lisibles : la ligne T2 n'est pas dans les
flux d'événements. Un tour compte une fois (clé : texte de la réponse).

    python3 docs/couverture/b23/mesure_qb.py > docs/couverture/b23/mesure_qb.json
"""
import glob
import hashlib
import json
import re
import sys

T2 = re.compile(r"(\d+) candidats ont le même score que le 10e, dont (\d+) non montrés")
SCORE = re.compile(r"\(score ([\d.]+)\)")
SEP = "[   ]?"


def motif(n: int) -> re.Pattern:
    s, g = str(n), []
    while s:
        g.insert(0, s[-3:])
        s = s[:-3]
    # Ni collé à un autre chiffre, ni début d'un nombre à milliers (« 5 019 »), ni un pourcentage.
    return re.compile(r"(?<![\d,.])(?<!\d[ \u00a0\u202f])" + SEP.join(g) + r"(?![\d,]|[ \u00a0\u202f]\d{3}|\s?%)")


def phrases(t: str) -> list[str]:
    return [p.strip() for p in re.split(r"(?<=[.!?:])\s+|\n+", t) if p.strip()]


def tours(x, parent=None):
    if isinstance(x, dict):
        if isinstance(x.get("outils"), list) and any(isinstance(o, dict) for o in x["outils"]):
            rep = x.get("reponse_rendue") or x.get("reponse") or x.get("answer")
            if rep is None and parent:
                rep = parent.get("reponse_rendue") or parent.get("reponse") or parent.get("answer")
            yield rep, [o for o in x["outils"] if isinstance(o, dict)]
            return
        for v in x.values():
            yield from tours(v, x)
    elif isinstance(x, list):
        for v in x:
            yield from tours(v, parent)


vus, fichiers = {}, sorted(f for f in glob.glob("results/**/*.json*", recursive=True)
                           if f.endswith((".json", ".jsonl")) and "même score que le 10e" in open(f, errors="ignore").read())
for f in fichiers:
    objs = ([json.loads(ligne) for ligne in open(f, encoding="utf-8") if ligne.strip()] if f.endswith(".jsonl")
            else [json.load(open(f, encoding="utf-8"))])
    for obj in objs:
        for rep, outils in tours(obj):
            lignes_t2 = []
            for o in outils:
                if o.get("nom") != "trouver_formation" or not o.get("texte"):
                    continue
                m = T2.search(o["texte"])
                if m:
                    scores = SCORE.findall(o["texte"])
                    lignes_t2.append({"arguments": o.get("arguments"), "egaux": int(m.group(1)),
                                      "caches": int(m.group(2)), "score_du_10e": float(scores[9]) if len(scores) >= 10
                                      else None})
            if not lignes_t2 or not rep:
                continue
            cle = hashlib.sha256(rep.strip().encode()).hexdigest()[:16]
            if cle in vus:
                vus[cle]["fichiers"].append(f)
                continue
            autres = " ".join(str(o.get("texte") or "") for o in outils if o.get("nom") != "trouver_formation")
            repris = []
            for t in lignes_t2:
                for quoi in ("egaux", "caches"):
                    if t[quoi] <= 3:
                        continue        # 1 à 3 : trop courants pour être attribués à la ligne T2 sans relecture
                    mo = motif(t[quoi])
                    # Le même nombre rendu par un autre outil du tour (« 9 sortants », « 13 formation(s) trouvée(s) ») :
                    # la reprise peut venir de lui, elle est marquée et non comptée comme reprise de T2.
                    repris += [{"nombre": quoi, "valeur": t[quoi], "score_du_10e": t["score_du_10e"], "phrase": p,
                                "aussi_rendu_par_un_autre_outil": bool(mo.search(autres))}
                               for p in phrases(rep) if mo.search(p)]
            vus[cle] = {"fichiers": [f], "lignes_t2": lignes_t2, "repris": repris}

tous = list(vus.values())
resume = {
    "fichiers_lus": len(fichiers),
    "tours_uniques_avec_ligne_t2": len(tous),
    "dont_10e_partiel": sum(1 for t in tous if any((x["score_du_10e"] or 1) < 1 for x in t["lignes_t2"])),
    "dont_nombre_t2_repris": sum(1 for t in tous if t["repris"]),
    "dont_repris_hors_coincidence": sum(1 for t in tous if any(not r["aussi_rendu_par_un_autre_outil"]
                                                               for r in t["repris"])),
    "dont_repris_hors_coincidence_10e_partiel": sum(1 for t in tous if any(
        not r["aussi_rendu_par_un_autre_outil"] and (r["score_du_10e"] or 1) < 1 for r in t["repris"])),
}
json.dump({"resume": resume, "tours_repris": [t for t in tous if t["repris"]]}, sys.stdout, ensure_ascii=False, indent=1)
print(json.dumps(resume, ensure_ascii=False), file=sys.stderr)
