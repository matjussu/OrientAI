"""Comparateur de la sonde du chercheur (REGLE.md, sections 4 et 5). Gratuit, hors ligne.

    python3 -I comparer.py --temoins     # témoins du comparateur (section 6), joués avant la sonde
    python3 -I comparer.py               # lit sonde.jsonl, écrit le verdict sur la sortie standard
"""
from __future__ import annotations

import json
import re
import statistics
import sys
import unicodedata
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(ICI.parent / "mesures"))
import phrase_ancienne as pa  # noqa: E402

LOT_A = [4, 12, 20, 29, 32, 43, 46, 59, 68, 71]
RECHERCHES = {"chercher_formations", "chercher_masters", "chercher_connaissance", "suites", "metiers", "trouver_formation"}


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", str(t).lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def mots(t: str) -> set[str]:
    return {m for m in re.findall(r"[a-z0-9]+", norm(t)) if len(m) >= 3}


def proches(a: str, b: str) -> bool:
    x, y = mots(a), mots(b)
    if not x and not y:
        return True
    return bool(x | y) and len(x & y) / len(x | y) >= 0.5


TYPES = sorted({norm(v) for v in pa.TYPES_PHRASE.values()}, key=len, reverse=True)
THEMES = {norm(v): k for k, v in pa.THEMES_PHRASE.items()}
DOMAINES = sorted({norm(v) for v in pa.DOMAINES_PHRASE.values()}, key=len, reverse=True)


def _lieu(r: str) -> tuple[str, str]:
    """(reste, premier mot du lieu) ; le lieu est en fin de phrase (`phrase_ancienne._phrase`)."""
    for marque in (" pres de ", " dans le departement "):
        i = r.find(marque)
        if i >= 0:
            return r[:i], (r[i + len(marque):].split() or [""])[0].strip(",(")
    i = r.rfind(" a ")
    if i >= 0:
        return r[:i], (r[i + 3:].split() or [""])[0].strip(",")
    return r, ""


def lire(phrase: str) -> tuple[str, dict | None]:
    """Phrase d'attente -> (outil, clé). Clé None : pas une recherche."""
    p = norm(phrase).strip()
    p = re.sub(r"^je (\S+) encore ", r"je \1 ", p)
    if p.startswith("recherche refusee"):
        return "refus", None
    m = re.match(r"^je cherche les formations ?(.*)$", p)
    if m:
        reste, lieu = _lieu(" " + m.group(1))
        types = set()
        for t in TYPES:
            if re.search(r"(^|[ ,])" + re.escape(t) + r"($|[ ,])", reste):
                types.add(t)
                reste = re.sub(r"(^|[ ,])" + re.escape(t) + r"($|[ ,])", " ", reste)
        for d in DOMAINES:
            reste = reste.replace(" en " + d, " ")
        return "chercher_formations", {"types": types, "lieu": lieu, "reste": reste.strip(" ,")}
    m = re.match(r"^je cherche les masters ?(.*)$", p)
    if m:
        reste, lieu = _lieu(" " + m.group(1))
        for d in DOMAINES:
            reste = reste.replace(" en " + d, " ")
        return "chercher_masters", {"lieu": lieu, "reste": reste.strip(" ,")}
    m = re.match(r"^je cherche dans les procedures officielles : (.*)$", p)
    if m:
        return "chercher_connaissance", {"theme": THEMES.get(m.group(1).strip(), "libre")}
    if p.startswith("je cherche les suites officielles de cette licence"):
        return "suites", {"texte": "cette"}
    m = re.match(r"^je cherche les suites officielles de la licence (.*)$", p)
    if m:
        return "suites", {"texte": m.group(1)}
    m = re.match(r"^je cherche le chemin vers le metier (.*)$", p)
    if m:
        return "metiers", {"genre": "metier", "texte": m.group(1)}
    if p.startswith("je cherche les metiers de cette formation"):
        return "metiers", {"genre": "cette", "texte": "cette"}
    m = re.match(r"^je cherche les metiers du (.*)$", p)
    if m:
        return "metiers", {"genre": "mention", "texte": m.group(1)}
    m = re.match(r"^je retrouve « (.*) »$", p)
    if m:
        return "trouver_formation", {"texte": m.group(1)}
    for debut, nom in (("je lis", "lire_fiche"), ("je compare", "comparer"), ("je note", "mettre_a_jour_profil"),
                       ("je regarde", "lister_valeurs"), ("je cherche la commune", "trouver_commune"),
                       ("j'utilise", "autre")):
        if p.startswith(debut):
            return nom, None
    raise ValueError(f"phrase non lue : {phrase!r}")


def meme(a: tuple, b: tuple) -> bool:
    (oa, ka), (ob, kb) = a, b
    if oa != ob or ka is None or kb is None:
        return False
    if oa == "chercher_formations":
        if ka["lieu"] != kb["lieu"]:
            return False
        if ka["types"] or kb["types"]:
            return bool(ka["types"] & kb["types"])
        return proches(ka["reste"], kb["reste"])
    if oa == "chercher_masters":
        return ka["lieu"] == kb["lieu"] and proches(ka["reste"], kb["reste"])
    if oa == "chercher_connaissance":
        return ka["theme"] == kb["theme"]
    if oa in ("suites", "metiers"):
        return ka.get("genre") == kb.get("genre") and proches(ka["texte"], kb["texte"])
    return proches(ka["texte"], kb["texte"])


def dedoublonner(rs: list[tuple]) -> list[tuple]:
    out = []
    for r in rs:
        if not any(meme(r, x) and r[1] == x[1] for x in out):
            out.append(r)
    return out


def apparier(reference: list[tuple], chercheur: list[tuple]) -> int:
    libres = list(chercheur)
    n = 0
    for r in reference:
        for i, c in enumerate(libres):
            if meme(r, c):
                n += 1
                del libres[i]
                break
    return n


def en_trop(tour: list[tuple], chercheur: list[tuple]) -> int:
    return sum(1 for c in chercheur if not any(meme(c, r) for r in tour))


# ---------------------------------------------------------------- références

def reference_a() -> dict:
    """Lot A : R1 (première décision de recherche) et tour entier, lus dans les phrases du pont (REGLE.md, section 2)."""
    import ventilation as v
    T = v.lire()
    refs = {}
    for n in LOT_A:
        t = T[n]
        fins, c = [], t["latences_pipeline"]["filtre"]
        for a in t["appels"]:
            c += a["secondes"]
            fins.append(c)
        par_appel: dict[int, list] = {}
        tour = []
        for e in t["attente"]:
            if not v.DEBUT.match(e["texte"]):
                continue
            o, k = lire(e["texte"])
            if k is None:
                continue
            tour.append((o, k))
            appel = max((i for i, f in enumerate(fins) if f <= e["s"] - v.DECALAGE_S), default=None)
            if appel is not None:
                par_appel.setdefault(appel, []).append((o, k))
        premier = min(par_appel) if par_appel else None
        refs[f"n={n}"] = {"question": t["question"], "appel_r1": premier,
                          "r1": dedoublonner(par_appel.get(premier, [])), "tour": tour}
    return refs


def reference_b() -> dict:
    d = json.loads((ICI / "lot_b_reference.json").read_text(encoding="utf-8"))
    refs = {}
    for t in d["tours"]:
        tour = [lire(pa.phrase_etape(o["nom"], o["arguments"])) for o in t["outils"]]
        tour = [x for x in tour if x[1] is not None]
        refs[t["id"]] = {"question": t["question"], "r1": dedoublonner(tour), "tour": tour}
    return refs


def cle_des_arguments(nom: str, a: dict) -> dict | None:
    """Clé tirée directement des arguments, pour le témoin (3) du lecteur."""
    if nom == "chercher_formations":
        return {"types": {norm(pa.TYPES_PHRASE.get(str(x), str(x))) for x in a.get("types") or []}}
    if nom == "chercher_connaissance":
        return {"theme": a.get("theme") if a.get("theme") in pa.THEMES_PHRASE else "libre"}
    if nom == "trouver_formation":
        return {"texte": norm(pa._court(a.get("texte", "")))}
    return None


# ---------------------------------------------------------------- témoins

def temoins() -> bool:
    ok = True
    A = reference_a()
    total = sum(len(r["r1"]) for r in A.values())
    soi = sum(apparier(r["r1"], r["r1"]) for r in A.values())
    trop = sum(en_trop(r["tour"], r["r1"]) for r in A.values())
    print(f"(1) R1 du lot A contre elle-même : {soi}/{total} retrouvées, {trop} en trop")
    ok &= total > 0 and soi == total and trop == 0
    cles = list(A)
    perm = sum(apparier(A[cles[i]]["r1"], A[cles[(i + 1) % len(cles)]]["r1"]) for i in range(len(cles)))
    print(f"(2) R1 du lot A contre la question suivante (permutation circulaire) : {perm}/{total} retrouvées")
    ok &= perm <= total / 2
    d = json.loads((ICI / "lot_b_reference.json").read_text(encoding="utf-8"))
    ecarts = vus = 0
    for t in d["tours"]:
        for o in t["outils"]:
            attendu = cle_des_arguments(o["nom"], o["arguments"])
            if attendu is None:
                continue
            vus += 1
            nom, k = lire(pa.phrase_etape(o["nom"], o["arguments"]))
            if nom != o["nom"] or any(k.get(c) != v for c, v in attendu.items()):
                ecarts += 1
                print(f"    écart : {o['nom']} {o['arguments']} -> {nom} {k}")
    print(f"(3) Lecteur contre les arguments du lot B : {vus - ecarts}/{vus} clés identiques")
    ok &= vus > 0 and ecarts == 0
    B = reference_b()
    print(f"    références : lot A, {total} recherches dans R1 sur {len(A)} questions "
          f"({sum(len(r['tour']) for r in A.values())} au tour) ; lot B, {sum(len(r['r1']) for r in B.values())} "
          f"recherches distinctes au tour sur {len(B)} questions")
    for k, r in A.items():
        print(f"    {k} (appel {r['appel_r1']}) : " + " | ".join(f"{o} {fmt(c)}" for o, c in r["r1"]))
    print("TÉMOINS " + ("VERTS" if ok else "ROUGES : pas de sonde"))
    return ok


def fmt(k: dict) -> str:
    return json.dumps({c: sorted(v) if isinstance(v, set) else v for c, v in k.items()}, ensure_ascii=False)


# ---------------------------------------------------------------- verdict

def verdict() -> None:
    lignes = [json.loads(x) for x in (ICI / "sonde.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    appels = [x for x in lignes if x.get("type") == "appel"]
    A, B = reference_a(), reference_b()
    print(f"# Sonde du chercheur : résultats ({len(appels)} appels)\n")
    for lot, refs in (("A", A), ("B", B)):
        print(f"## Lot {lot}\n")
        r1_tot = r1_ok = tour_tot = tour_ok = trop = tirages = fini_tot = fini_tot_base = profil_seul = fini_avec = 0
        meme_outil_ok = 0
        for qid, ref in refs.items():
            for x in [a for a in appels if a["id"] == qid and a.get("ok")]:
                tirages += 1
                ch = [lire(pa.phrase_etape(o["nom"], o["arguments"])) for o in x["outils"] if o["nom"] != "fini"]
                rech = [c for c in ch if c[1] is not None]
                a_fini = any(o["nom"] == "fini" for o in x["outils"])
                n1 = apparier(ref["r1"], rech)
                nt = apparier(ref["tour"], rech)
                no = sum(1 for o in {o for o, _ in ref["r1"]} if o in {c[0] for c in rech})
                r1_tot += len(ref["r1"]); r1_ok += n1; tour_tot += len(dedoublonner(ref["tour"]))
                tour_ok += apparier(dedoublonner(ref["tour"]), rech); meme_outil_ok += no
                t = en_trop(ref["tour"], rech); trop += t
                base = bool(ref["r1"])
                fini_tot_base += base
                ft = a_fini and not rech and base
                fini_tot += ft
                profil_seul += (not rech and not a_fini)
                fini_avec += (a_fini and bool(rech))
                print(f"- {qid} tirage {x['tirage']} : R1 {n1}/{len(ref['r1'])}, tour {nt}, en trop {t}"
                      f"{', FINI TROP TÔT' if ft else ''}{', fini avec recherches' if a_fini and rech else ''} ; "
                      f"{x['duree_s']:.2f} s ; " + " | ".join(pa.phrase_etape(o['nom'], o['arguments'])
                                                         if o['nom'] != 'fini' else 'fini' for o in x['outils']))
        if not tirages:
            print("(aucun tirage)\n")
            continue
        print(f"\nRecherches de R1 retrouvées : {r1_ok}/{r1_tot} ({100 * r1_ok / max(1, r1_tot):.0f} %)")
        print(f"Recherches distinctes du tour retrouvées : {tour_ok}/{tour_tot} ({100 * tour_ok / max(1, tour_tot):.0f} %)")
        print(f"Même outil (outils distincts de R1 présents) : {meme_outil_ok}")
        print(f"Recherches en trop : {trop} sur {tirages} tirages")
        print(f"Fini trop tôt : {fini_tot}/{fini_tot_base} tirages où la référence cherche ; profil seul sans fini : "
              f"{profil_seul} ; fini avec recherches : {fini_avec}\n")
        if lot == "A":
            taux = r1_ok / max(1, r1_tot)
            ft = fini_tot / max(1, fini_tot_base)
            if r1_tot < 10:
                s1 = "NON CONCLUANT (moins de 10 recherches dans R1)"
            elif taux >= 0.70 and ft <= 0.10:
                s1 = "TENU"
            elif taux < 0.50 or ft > 0.25:
                s1 = "ÉCHEC"
            else:
                s1 = "NON CONCLUANT"
            print(f"**S1 : {s1}** (taux {100 * taux:.0f} %, fini trop tôt {100 * ft:.0f} %)\n")
    ok = [a for a in appels if a.get("ok")]
    durees = [a["duree_s"] for a in ok]
    raisonne = [a for a in ok if (a["usage"].get("reasoning_tokens") or 0) > 0 or a.get("thinking")]
    print("## S2\n")
    print(f"Appels aboutis : {len(ok)} ; en échec : {len(appels) - len(ok)}")
    if durees:
        print(f"Durée : médiane {statistics.median(durees):.2f} s, min {min(durees):.2f}, max {max(durees):.2f}")
        print(f"Jetons de sortie : médiane {statistics.median(a['usage'].get('completion_tokens', 0) for a in ok)}")
        print(f"Appels avec réflexion (reasoning_tokens > 0 ou bloc thinking) : {len(raisonne)}")
        s2 = "TENU" if not raisonne and statistics.median(durees) <= 3 and max(durees) <= 10 else "ÉCHEC"
        print(f"\n**S2 : {s2}**\n")
    print(f"Coût total, lu sur l'usage : {sum(a['cout_usd'] for a in appels):.4f} USD")


def lectures() -> None:
    """Lecture après coup (RAPPORT.md, section 2), sans effet sur le verdict : le même appariement, critère relâché."""
    L = [json.loads(x) for x in (ICI / "sonde.jsonl").read_text(encoding="utf-8").splitlines() if '"appel"' in x]

    def sans_lieu(a, b):
        if a[0] == b[0] == "chercher_formations":
            ka, kb = a[1], b[1]
            return bool(ka["types"] & kb["types"]) if (ka["types"] or kb["types"]) else proches(ka["reste"], kb["reste"])
        return meme(a, b)

    def compte(refs, crit):
        ok = tot = 0
        for qid, ref in refs.items():
            for x in [a for a in L if a["id"] == qid and a.get("ok")]:
                rech = [lire(pa.phrase_etape(o["nom"], o["arguments"])) for o in x["outils"] if o["nom"] != "fini"]
                libres = [r for r in rech if r[1] is not None]
                tot += len(ref["r1"])
                for r in ref["r1"]:
                    for i, q in enumerate(libres):
                        if crit(r, q):
                            ok += 1
                            del libres[i]
                            break
        return f"{ok}/{tot}"
    for nom, refs in (("A", reference_a()), ("B", reference_b())):
        print(f"Lot {nom} : règle {compte(refs, meme)}, sans le lieu {compte(refs, sans_lieu)}, "
              f"même outil {compte(refs, lambda a, b: a[0] == b[0])}")
    import ventilation as v
    T = v.lire()
    d = [T[n]["appels"][0]["secondes"] for n in LOT_A if T[n]["appels"][0].get("fin") == "tool_calls"]
    print(f"GLM, premier appel abouti en tool_calls à l'appel 0 (lot A, journal du 01/12) : {len(d)} tours, médiane "
          f"{statistics.median(d):.1f} s, min {min(d):.1f}, max {max(d):.1f}")


if __name__ == "__main__":
    if "--lectures" in sys.argv:
        sys.exit(lectures())
    if "--temoins" in sys.argv:
        sys.exit(0 if temoins() else 1)
    verdict()
