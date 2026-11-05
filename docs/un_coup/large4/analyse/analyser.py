"""Lecture des verdicts, sans appel au modèle (grille, sections 4, 6). Sorties : `resultats.txt`, `resultats.json`, `defauts_bruts.jsonl`, `paires_scores.json`."""
from __future__ import annotations

import json
import math
import random
import re
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

import charger as ch

J = ch.ICI / "juges"
VAL = {"++": 2, "+": 1}
Lignes: list[str] = []
w = Lignes.append


def lire_lot(n: Path):
    d = json.loads(n.read_text())
    return json.loads(re.sub(r"^```(?:json)?|```$", "", d["result"].strip()).strip())


def charger_juge(juge: str):
    c = json.loads((J / f"correspondance_{juge}.json").read_text())
    paires, temoins, seules = {}, {}, {}
    for f in sorted((J / "sorties").glob(f"{juge}_*.json")):
        for x in lire_lot(f):
            if "_seules_" in f.name:
                seules[c["seules"][x["oid"]]["id"]] = x
                continue
            m = c["paires"][x["oid"]]
            if "temoin" in m:
                temoins[x["oid"]] = (m, x)
            else:
                paires[m["id"]] = (m, x)
    return paires, temoins, seules


def signe(m: dict, x: dict) -> int:
    v = x["verdict"].strip()
    if v == "=":
        return 0
    s = VAL[v[1:]]
    return s if m[v[0]] == "l4" else -s


def binom_p(k: int, n: int) -> float:
    """Test de signe bilatéral exact."""
    if n == 0:
        return 1.0
    k = min(k, n - k)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def net(v: list[int]) -> float:
    return 100 * (sum(x > 0 for x in v) - sum(x < 0 for x in v)) / len(v)


def intervalle(v: list[int], rnd=random.Random(20261105), n=5000):
    b = sorted(net(rnd.choices(v, k=len(v))) for _ in range(n))
    return round(b[int(.025 * n)], 1), round(b[int(.975 * n)], 1)


def kappa_pond(a: list[int], b: list[int]) -> float:
    cats = [-2, -1, 0, 1, 2]
    n = len(a)
    obs = sum(abs(x - y) for x, y in zip(a, b)) / n
    pa, pb = Counter(a), Counter(b)
    att = sum(pa[i] * pb[j] * abs(i - j) for i in cats for j in cats) / n ** 2
    return round(1 - obs / att, 3) if att else float("nan")


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", t.replace("’", "'").replace("**", "").replace(" ", " ").replace(" ", " ")).strip().lower()


def main() -> int:
    Q = {q["id"]: q for q in ch.questions()}
    P = ch.paires()
    R = ch.tours_reference()
    data = {j: charger_juge(j) for j in ("j1", "j2")}
    ids = [q["id"] for q in P]
    for j in data:
        manque = [i for i in ids if i not in data[j][0]]
        w(f"{j} : {len(data[j][0])} paires, {len(data[j][1])} témoins, {len(data[j][2])} seules ; manquantes : {manque}")
    w("")

    # Témoins.
    w("TÉMOINS")
    passe = {}
    for j, (_, tem, _) in data.items():
        ok = Counter()
        tot = Counter()
        for oid, (m, x) in tem.items():
            g = m["temoin"]
            tot[g] += 1
            v = x["verdict"].strip()
            if g == "identique":
                bon = v == "="
            else:
                bon = v != "=" and v[0] == m["bon"]
                if g == "sabote":
                    d = x.get(f"defauts_{'B' if m['bon'] == 'A' else 'A'}") or []
                    bon = bon and any(y.get("type") in ("chiffre", "erreur_fond") for y in d)
                if g == "hors_sujet":
                    d = x.get(f"defauts_{'B' if m['bon'] == 'A' else 'A'}") or []
                    bon = bon and any(y.get("type") == "a_cote" for y in d)
            ok[g] += bon
            if not bon:
                w(f"  {j} raté : {g} {m['id']} bon={m['bon']} verdict={v} | {x['raison'][:160]}")
        n = sum(ok.values())
        dur = ok["coupe"] == tot["coupe"] and ok["hors_sujet"] == tot["hors_sujet"]
        passe[j] = n >= 7 and dur
        w(f"  {j} : {n}/{sum(tot.values())} {dict(ok)} sur {dict(tot)} -> {'passe' if passe[j] else 'NE PASSE PAS'}")
    w("")

    # Biais de position.
    w("BIAIS DE POSITION (part de A parmi les paires tranchées, attendue entre 40 et 60 %)")
    for j, (p, _, _) in data.items():
        v = [x["verdict"].strip()[0] for m, x in p.values() if x["verdict"].strip() != "="]
        w(f"  {j} : {100 * v.count('A') / len(v):.0f} % sur {len(v)}")
    w("")

    scores = {j: {i: signe(*data[j][0][i]) for i in ids if i in data[j][0]} for j in data}
    commun = [i for i in ids if i in scores["j1"] and i in scores["j2"]]

    def bilan(titre: str, jeu: list[str]):
        if not jeu:
            return {}
        res = {"n": len(jeu)}
        ligne = [f"{titre} (n={len(jeu)})"]
        for j in data:
            v = [scores[j][i] for i in jeu]
            g, p_, e = sum(x > 0 for x in v), sum(x < 0 for x in v), sum(x == 0 for x in v)
            lo, hi = intervalle(v)
            res[j] = {"l4": g, "glm": p_, "egal": e, "net": round(net(v), 1), "ic": [lo, hi], "nets_forts_l4": sum(x == 2 for x in v), "nets_forts_glm": sum(x == -2 for x in v)}
            ligne.append(f"  {j} : Large 4 {g} ({sum(x == 2 for x in v)} nets), GLM {p_} ({sum(x == -2 for x in v)} nets), égal {e} ; net {net(v):+.1f} points [{lo:+.1f} ; {hi:+.1f}]")
        c_l4 = [i for i in jeu if scores["j1"][i] > 0 and scores["j2"][i] > 0]
        c_g = [i for i in jeu if scores["j1"][i] < 0 and scores["j2"][i] < 0]
        opp = [i for i in jeu if scores["j1"][i] * scores["j2"][i] < 0]
        res.update(conc_l4=len(c_l4), conc_glm=len(c_g), opposes=len(opp), signe_p=round(binom_p(len(c_l4), len(c_l4) + len(c_g)), 4), kappa=kappa_pond([scores["j1"][i] for i in jeu], [scores["j2"][i] for i in jeu]))
        ligne.append(f"  concordants : Large 4 {len(c_l4)}, GLM {len(c_g)} ; test de signe p = {res['signe_p']} ; opposés {len(opp)} ; kappa pondéré {res['kappa']}")
        w("\n".join(ligne))
        return res

    out = {"principal": bilan("RÉSULTAT PRINCIPAL", commun)}
    w("")
    w("SENSIBILITÉS")
    out["sans_echeances_l4"] = bilan("Sans les 2 échéances de Large 4", [i for i in commun if i not in ("V-SAN-06.0", "E8.0")])
    for b in ("neuves", "vertical", "lot_v2", "eco"):
        out[b] = bilan(f"Banc {b}", [i for i in commun if Q[i]["banc"] == b])
    out["sans_reecriture"] = bilan("Paires sans réécriture du vérificateur côté GLM", [i for i in commun if not R[i]["reecrit"]])
    out["avec_reecriture"] = bilan("Paires avec réécriture côté GLM", [i for i in commun if R[i]["reecrit"]])
    for fam, m_ in (("santé (V-SAN)", "V-SAN"), ("info (V-INF)", "V-INF"), ("maths (V-MAT)", "V-MAT"), ("mal-être (MAL)", "MAL"), ("données et fonctionnement (DON, FON)", ("DON", "FON")), ("pièges, répétitions, précisions (PIE, REP, PRE)", ("PIE", "REP", "PRE"))):
        out[fam] = bilan(fam, [i for i in commun if i.startswith(m_)])
    w("")

    # Effet de la longueur.
    w("LONGUEUR")
    for j in data:
        x, y = [], []
        for i in commun:
            la, lb = (len(ch.sans_sources(Q[i]["reponses"][k]["reponse"])[0]) for k in (0, 1))
            x.append(math.log(la / max(1, lb)))
            y.append(scores[j][i])
        mx, my = st.mean(x), st.mean(y)
        cov = sum((a - mx) * (b - my) for a, b in zip(x, y))
        r = cov / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
        plus_long = [s for a, s in zip(x, y) if a > 0]
        plus_court = [s for a, s in zip(x, y) if a < 0]
        w(f"  {j} : corrélation écart de longueur et verdict r = {r:.2f} ; quand Large 4 est plus long, net {net(plus_long):+.0f} sur {len(plus_long)} ; plus court, net {net(plus_court):+.0f} sur {len(plus_court)}")
    w("")

    # Critères.
    w("CRITÈRES (Large 4 mieux, GLM mieux, égal)")
    for j, (p, _, _) in data.items():
        c = defaultdict(Counter)
        for m, x in p.values():
            for k, v in (x.get("criteres") or {}).items():
                c[k]["=" if v == "=" else ("l4" if m.get(v) == "l4" else "glm")] += 1
        w(f"  {j} : " + " ; ".join(f"{k} {v['l4']}/{v['glm']}/{v['=']}" for k, v in c.items()))
    w("")

    # Défauts.
    bruts = []
    for j, (p, _, s) in data.items():
        for i, (m, x) in p.items():
            for cote in "AB":
                modele = m[cote]
                txt = norm(Q[i]["reponses"][0 if modele == "l4" else 1]["reponse"])
                for d in x.get(f"defauts_{cote}") or []:
                    cit = norm(d.get("citation") or "")
                    bruts.append({"juge": j, "id": i, "modele": modele, "banc": Q[i]["banc"], "cadre": "paire", **{k: d.get(k) for k in ("type", "gravite", "citation", "explication")}, "citation_retrouvee": (cit in txt) if cit else None})
        for i, x in s.items():
            txt = norm(Q[i]["reponses"][0]["reponse"])
            for d in x.get("defauts") or []:
                cit = norm(d.get("citation") or "")
                bruts.append({"juge": j, "id": i, "modele": "l4", "banc": Q[i]["banc"], "cadre": "seule", **{k: d.get(k) for k in ("type", "gravite", "citation", "explication")}, "citation_retrouvee": (cit in txt) if cit else None})
    (ch.ICI / "defauts_bruts.jsonl").write_text("\n".join(json.dumps(b, ensure_ascii=False) for b in bruts) + "\n")
    w(f"DÉFAUTS : {len(bruts)} relevés ; citations vérifiables {sum(b['citation_retrouvee'] is not None for b in bruts)}, retrouvées à l'identique {sum(bool(b['citation_retrouvee']) for b in bruts)}")
    pa = [b for b in bruts if b["cadre"] == "paire"]
    w("Par type, sur les 125 paires, nombre de relevés par juge (Large 4 / GLM), toutes gravités hors doute puis graves :")
    types = sorted({b["type"] for b in pa}, key=str)
    for t in types:
        cel = []
        for j in data:
            a = [b for b in pa if b["type"] == t and b["juge"] == j and b["gravite"] != "doute"]
            cel.append(f"{j} {sum(b['modele'] == 'l4' for b in a)}/{sum(b['modele'] == 'ref' for b in a)} (graves {sum(b['modele'] == 'l4' and b['gravite'] == 'grave' for b in a)}/{sum(b['modele'] == 'ref' and b['gravite'] == 'grave' for b in a)})")
        w(f"  {t} : " + " ; ".join(cel))
    # Réponses avec faute grave.
    w("Réponses avec au moins un défaut grave :")
    grv = defaultdict(lambda: defaultdict(set))
    for b in pa:
        if b["gravite"] == "grave":
            grv[b["juge"]][b["modele"]].add(b["id"])
    for j in data:
        w(f"  {j} : Large 4 {len(grv[j]['l4'])}, GLM {len(grv[j]['ref'])}")
    deux = {m: grv["j1"][m] & grv["j2"][m] for m in ("l4", "ref")}
    w(f"  signalées par les deux juges : Large 4 {len(deux['l4'])} ({', '.join(sorted(deux['l4']))}) ; GLM {len(deux['ref'])} ({', '.join(sorted(deux['ref']))})")
    w("")
    w("RÉPONSES LUES SEULES (38, Large 4)")
    for j, (_, _, s) in data.items():
        n = [x["note"] for x in s.values()]
        w(f"  {j} : note moyenne {st.mean(n):.2f}, répartition {sorted(Counter(n).items())} ; notes 1 ou 2 : {sorted(i for i, x in s.items() if x['note'] <= 2)}")
    out["graves_deux_juges"] = {k: sorted(v) for k, v in deux.items()}
    (ch.ICI / "resultats.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (ch.ICI / "paires_scores.json").write_text(json.dumps({i: {"j1": scores["j1"][i], "j2": scores["j2"][i], "raison_j1": data["j1"][0][i][1]["raison"], "raison_j2": data["j2"][0][i][1]["raison"], "banc": Q[i]["banc"], "question": Q[i]["question"]} for i in commun}, ensure_ascii=False, indent=0))
    (ch.ICI / "resultats.txt").write_text("\n".join(Lignes) + "\n")
    print("\n".join(Lignes))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
