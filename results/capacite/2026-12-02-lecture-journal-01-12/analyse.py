"""Lecture gratuite du journal Railway du 01/12/2026 (ordre 2026-12-02-2013) : coût, temps, bascules, simultanéité.

Lit seulement deux fichiers de ce dossier, aucun appel réseau, aucun appel payant :
- `journal-moteur-railway-2026-12-01.txt` : copie du journal de la séance simulée
  (`~/projets/clairiere/ref/seance-simulee-2026-12-01/sortie/`, sha256 f424977a...dfb) ;
- `questions-reliees.json` : pour chaque tour du journal (rang `n`, `request_id`), la question de l'élève relevée par le
  pont du site, rapprochée par l'heure de fin (journal du pont en heure de Paris, journal Railway en UTC ; écart
  accepté de -2 à +10 s, écart réel 0,3 à 8,3 s). Les tours sans question relevée y ont `persona` nul.

Usage : python3 -I analyse.py > sortie.txt
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import re
import statistics as st
from math import comb
from pathlib import Path

ICI = Path(__file__).resolve().parent
JOURNAL = ICI / "journal-moteur-railway-2026-12-01.txt"

# Tarifs de src/eval/battery/config.py à b0f867ba (USD par million de jetons, entrée puis sortie) ; cache Mistral 0,14.
PRIX = {"zai-glm-5-3": (1.4, 4.4), "glm-5.3": (round(1.80 * 1.1225, 4), round(5.50 * 1.1225, 4)),
        "mistral-small-2603": (0.15, 0.6), "mistral-embed-2312": (0.1, 0.0)}
PRIX_CACHE = {"zai-glm-5-3": 0.14}

# Familles de questions, par le BESOIN de l'élève (pas par les mots). Choix de Claudette 1 le 02/12, relisible : la
# sortie imprime chaque question sous sa famille. Clé : rang du tour dans le journal (champ `n` de questions-reliees.json).
FAMILLES = {
    "Définition courte (c'est quoi X)": [72, 73, 75, 76, 77],
    "Une formation ou un concours précis (programme, débouchés, admission, chances)":
        [11, 15, 16, 17, 18, 32, 35, 37, 49, 56, 63, 65, 67],
    "Chercher ou lister des formations": [5, 6, 19, 25, 27, 33, 38, 40, 41, 43, 51, 53, 57, 61, 66, 68, 80, 81],
    "Comparer ou choisir entre deux voies": [4, 21, 22, 24, 29, 42, 44, 54, 79, 82],
    "Vie pratique (argent, logement, alternance, salaire)": [8, 26, 28, 31, 34, 45, 46, 47, 48, 58, 71],
    "Démarches et stratégie (vœux, dossier, calendrier, plan B)": [7, 10, 13, 30, 52, 69],
    "Reprise de la conversation (récapitulatif)": [23, 36, 39, 55, 60, 70, 74],
    "Question large à plusieurs volets": [12, 14, 20, 59, 62, 64],
    "Refusée par la limite gratuite (aucun appel au cerveau)": [78],
    "Non reliée (témoins du matin, tour sans question relevée)": [0, 1, 2, 3, 9, 50],
}
# Rejeu de Jarvis (`rejeu.sh`, 20h39-20h47 UTC, un élève à la fois) : sarah, emma, yanis, ines, dans cet ordre.
REJEU = {79: "rejeu sarah : licence éco-gestion, BUT TC ou école de commerce ?",
         80: "rejeu emma : autres idées de formations avec l'anglais",
         81: "rejeu yanis : BTS en alternance près de Villepinte, salaire",
         82: "rejeu ines : licence ou BUT en informatique ?"}
# Mur de l'offre gratuite (`mur.sh`) : questions 1 à 6, rapprochées par la durée (pont 16,2 19,3 29,7 7,4 15,9 2,0 s).
MUR = {72: "C'est quoi un BUT ?", 73: "Et un BTS, c'est quoi la différence ?",
       75: "C'est quoi le taux d'accès sur Parcoursup ?", 76: "Combien de voeux je peux faire sur Parcoursup ?",
       77: "C'est quoi la phase complémentaire ?", 78: "Et la CVEC, c'est quoi ? (6e question : mur)"}


def q(v, p):
    v = sorted(v)
    if not v:
        return None
    k = (len(v) - 1) * p
    f = int(k)
    c = min(f + 1, len(v) - 1)
    return round(v[f] + (v[c] - v[f]) * (k - f), 4)


def resume(v, nd=3):
    if not v:
        return "n=0"
    return (f"n={len(v)} min={min(v):.{nd}f} med={q(v, .5):.{nd}f} moy={st.mean(v):.{nd}f} p90={q(v, .9):.{nd}f} "
            f"max={max(v):.{nd}f} somme={sum(v):.{nd}f}")


def fisher(a, n1, b, n2):
    """p bilatéral du test exact de Fisher, a pannes sur n1 contre b sur n2."""
    k, n = a + b, n1 + n2
    def p(x):
        return comb(n1, x) * comb(n2, k - x) / comb(n, k)
    p0 = p(a)
    return sum(p(x) for x in range(max(0, k - n2), min(k, n1) + 1) if p(x) <= p0 + 1e-12)


def lire():
    tours, courts, lignes_mistral = [], [], collections.Counter()
    for ligne in JOURNAL.open(encoding="utf-8"):
        m = re.match(r"(\S+ \S+) \[INFO\] (\{.*\})\s*$", ligne)
        if m:
            d = json.loads(m.group(2))
            if d.get("route") == "/v2/answer/stream":
                d["_fin"] = dt.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S,%f")
                d["_debut"] = d["_fin"] - dt.timedelta(seconds=d["latence_s"])
                tours.append(d)
            elif d.get("route") == "/v2/court":
                courts.append(d)
        m2 = re.search(r'HTTP Request: (\w+) (\S+) "HTTP/1.1 (\d+)', ligne)
        if m2:
            lignes_mistral[(m2.group(2).split("/v1/")[0].split("/api/")[0], m2.group(3))] += 1
    rel = json.loads((ICI / "questions-reliees.json").read_text(encoding="utf-8"))
    assert len(rel) == len(tours), (len(rel), len(tours))
    for t, r in zip(tours, rel):
        assert t["request_id"] == r["request_id"], r["n"]
        t.update(n=r["n"], persona=r["persona"], question=REJEU.get(r["n"]) or MUR.get(r["n"]) or r["question"])
    return tours, courts, lignes_mistral


def bascule(t):
    return any(a["fournisseur"] == "scaleway" for a in t["appels"])


def coupe(t):
    return t["secours"] != "aucun"


def cout_modeles(t):
    """Coût facturé par modèle : entrée en cache au tarif cache (Mistral seulement), le reste au tarif plein."""
    cache = sum(a.get("cache") or 0 for a in t["appels"] if a["fournisseur"] == "mistral")
    out = {}
    for mod, u in t["usage"].items():
        pin, pout = PRIX[mod]
        c = min(cache, u["entree"]) if mod in PRIX_CACHE else 0
        out[mod] = ((u["entree"] - c) * pin + c * PRIX_CACHE.get(mod, pin) + u["sortie"] * pout) / 1e6
    return out


def main():
    T, courts, http = lire()
    fam_de = {n: f for f, ns in FAMILLES.items() for n in ns}
    manque = [t["n"] for t in T if t["n"] not in fam_de]
    assert not manque, f"tours sans famille : {manque}"
    assert sum(map(len, FAMILLES.values())) == len(T), "un tour classé deux fois"
    print("# Lecture du journal Railway du 01/12/2026\n")
    print(f"Tours /v2/answer/stream : {len(T)} ; reliés à une question du pont : {sum(1 for t in T if t['persona'])} ; "
          f"rejeu : {len(REJEU)} ; mur : {len(MUR)}")
    print(f"Statuts HTTP sortants : {dict(sorted(http.items()))}")
    print(f"Version servie : {collections.Counter(t['version'] for t in T)} ; "
          f"échéance : {collections.Counter(t['echeance_s'] for t in T)}")

    print("\n## 1. Coût d'une question (USD)\n")
    print("Facturé (cache au tarif cache) :", resume([t["cout_facture_usd"] for t in T], 4))
    print("Tarif plein (cache compté plein) :", resume([t["cout_usd"] for t in T], 4))
    C = [t for t in T if t["n"] != 78]
    print("Hors refus du mur (n=78) :", resume([t["cout_facture_usd"] for t in C], 4))
    par_mod = collections.defaultdict(float)
    for t in T:
        for m, v in cout_modeles(t).items():
            par_mod[m] += v
    print("Recalcul par modèle (somme, contrôle) :", {m: round(v, 4) for m, v in par_mod.items()},
          "total", round(sum(par_mod.values()), 4), "contre journal", round(sum(t["cout_facture_usd"] for t in T), 4))
    print(f"Appels courts /v2/court (titre, mémoire) : {len(courts)}, somme {sum(c['cout_usd'] for c in courts):.4f} USD "
          f"({collections.Counter(c['usage'] for c in courts)})")
    ent = sum(a.get("entree") or 0 for t in T for a in t["appels"] if a["fournisseur"] == "mistral" and not a.get("echec"))
    cac = sum(a.get("cache") or 0 for t in T for a in t["appels"] if a["fournisseur"] == "mistral" and not a.get("echec"))
    print(f"Part de l'entrée du cerveau servie en cache chez Mistral : {cac}/{ent} = {cac / ent:.3f}")
    print("Avec bascule :", resume([t["cout_facture_usd"] for t in T if bascule(t)], 4))
    print("Sans bascule :", resume([t["cout_facture_usd"] for t in C if not bascule(t)], 4))
    print("Tours coupés à l'échéance (aucun jeton compté pour les appels interrompus) :",
          resume([t["cout_facture_usd"] for t in T if coupe(t)], 4))
    # Appels interrompus (échec) : aucun jeton relevé. Borne haute de ce qu'ils ont pu écrire : (durée - premier octet)
    # x débit médian des appels aboutis du même fournisseur, au tarif de sortie. Que le fournisseur facture un flux
    # interrompu n'est pas établi (console de Mistral et de Scaleway, non lues).
    deb_med = {}
    for f in ("mistral", "scaleway"):
        o = [a for t in T for a in t["appels"] if a["fournisseur"] == f and not a.get("echec")
             and a.get("premier_octet_s") is not None and a["secondes"] - a["premier_octet_s"] > 1 and a["sortie"]]
        deb_med[f] = q([a["sortie"] / (a["secondes"] - a["premier_octet_s"]) for a in o], .5)
    borne = collections.Counter()
    for t in T:
        for a in t["appels"]:
            if a.get("echec") and a.get("premier_octet_s") is not None:
                jetons = (a["secondes"] - a["premier_octet_s"]) * deb_med[a["fournisseur"]]
                borne[a["fournisseur"]] += jetons * PRIX["zai-glm-5-3" if a["fournisseur"] == "mistral" else "glm-5.3"][1] / 1e6
    print("Borne haute du coût de sortie NON compté des appels interrompus (USD) :",
          {f: round(v, 3) for f, v in borne.items()}, "total", round(sum(borne.values()), 3),
          "; débit médian retenu (jetons/s) :", {f: round(v) for f, v in deb_med.items()})
    print("Part Mistral du coût compté (cerveau, filtre, embedding, titres et mémoire) :",
          round(par_mod["zai-glm-5-3"] + par_mod["mistral-small-2603"] + par_mod["mistral-embed-2312"]
                + sum(c["cout_usd"] for c in courts), 4), "USD ; part Scaleway :", round(par_mod["glm-5.3"], 4), "USD")
    print("\nPar famille (coût facturé, latence, bascules, coupés) :")
    for f, ns in FAMILLES.items():
        G = [t for t in T if t["n"] in ns]
        cs = [t["cout_facture_usd"] for t in G]
        print(f"\n### {f} : {len(G)} tours")
        print(f"  coût  {resume(cs, 4)}")
        print(f"  latence {resume([t['latence_s'] for t in G], 1)}")
        print(f"  appels au cerveau med={q([len(t['appels']) for t in G], .5)} ; outils med={q([t['outils'] for t in G], .5)} ;"
              f" basculés={sum(bascule(t) for t in G)} ; coupés={sum(coupe(t) for t in G)}")
        for t in G:
            print(f"   - n={t['n']:2} {t['persona'] or '-':6} {t['cout_facture_usd']:.4f} USD {t['latence_s']:6.1f} s "
                  f"{'B' if bascule(t) else ' '}{'C' if coupe(t) else ' '} | {(t['question'] or '')[:150]}")

    print("\n## 2. Où part le temps d'un tour\n")
    print("Latence, tous :", resume([t["latence_s"] for t in T], 1))
    print("Latence sans bascule :", resume([t["latence_s"] for t in T if not bascule(t)], 1))
    print("Latence avec bascule :", resume([t["latence_s"] for t in T if bascule(t)], 1))
    L = [t for t in T if t["latences_pipeline"]]
    print("Filtre (mistral-small) :", resume([t["latences_pipeline"]["filtre"] for t in L], 2))
    print("Reste (outils, vérificateur, divers = cerveau_et_verification - somme des appels) :",
          resume([t["latences_pipeline"]["cerveau_et_verification"] - sum(a["secondes"] for a in t["appels"]) for t in L], 2))
    print("Appels au cerveau par tour :", resume([len(t["appels"]) for t in T], 0))

    def deco(t):
        d = {"filtre": (t["latences_pipeline"] or {}).get("filtre", 0.0), "mistral_abouti": 0.0, "mistral_perdu": 0.0,
             "scaleway_abouti": 0.0, "scaleway_perdu": 0.0}
        for a in t["appels"]:
            k = ("mistral" if a["fournisseur"] == "mistral" else "scaleway") + ("_perdu" if a.get("echec") else "_abouti")
            d[k] += a["secondes"]
        d["reste"] = t["latence_s"] - sum(d.values())
        return d
    for nom, G in (("sans bascule", [t for t in T if not bascule(t)]), ("avec bascule", [t for t in T if bascule(t)])):
        D = [deco(t) for t in G]
        tot = sum(t["latence_s"] for t in G)
        print(f"\nDécomposition {nom} ({len(G)} tours, {tot:.0f} s au total) :")
        for k in D[0]:
            s = sum(d[k] for d in D)
            print(f"  {k:16} {s:7.0f} s  {100 * s / tot:5.1f} %  médiane par tour {q([d[k] for d in D], .5)} s")
    ok = [a for t in T for a in t["appels"] if not a.get("echec")]
    for f in ("mistral", "scaleway"):
        o = [a for a in ok if a["fournisseur"] == f]
        deb = [a["sortie"] / (a["secondes"] - a["premier_octet_s"]) for a in o
               if a.get("premier_octet_s") is not None and a["secondes"] - a["premier_octet_s"] > 1 and a["sortie"]]
        print(f"\nAppels aboutis chez {f} : {len(o)}")
        print("  premier octet (s)", resume([a["premier_octet_s"] for a in o if a.get("premier_octet_s") is not None], 2))
        print("  dont premier octet > 10 s :", sum(1 for a in o if (a.get("premier_octet_s") or 0) > 10))
        print("  débit après le premier octet (jetons/s)", resume(deb, 0))
        print("  jetons de sortie", resume([a["sortie"] for a in o], 0))
        print(f"  part de réflexion dans la sortie : {sum(a['raisonnement'] or 0 for a in o) / sum(a['sortie'] for a in o):.3f}")
        print("  durée appel de recherche (fin tool_calls)", resume([a["secondes"] for a in o if a["fin"] == "tool_calls"], 1))
        print("  durée appel de rédaction (fin stop)", resume([a["secondes"] for a in o if a["fin"] == "stop"], 1))

    print("\n## 3. Bascules vers le secours\n")
    print(f"Tours basculés : {sum(bascule(t) for t in T)} sur {len(T)}")
    pannes = [(t, a) for t in T for a in t["appels"] if a["fournisseur"] == "mistral" and a.get("echec")]
    print("Échecs d'appel chez Mistral :", collections.Counter(a["echec"] for _, a in pannes))
    mu = [a for _, a in pannes if a["echec"] == "FournisseurMuet"]
    print(f"  muet sans aucun octet : {sum(1 for a in mu if a.get('premier_octet_s') is None)} "
          f"(durée {resume([a['secondes'] for a in mu if a.get('premier_octet_s') is None], 2)})")
    print(f"  muet après des octets (arrêt du flux 15 s) : {sum(1 for a in mu if a.get('premier_octet_s') is not None)} "
          f"(durée {resume([a['secondes'] for a in mu if a.get('premier_octet_s') is not None], 1)})")
    print("  lent (débit sous le minimum) : durée", resume([a["secondes"] for _, a in pannes if a["echec"] == "FournisseurLent"], 1))
    print("Échecs chez Scaleway (secours) :",
          collections.Counter(a["echec"] for t in T for a in t["appels"] if a["fournisseur"] == "scaleway" and a.get("echec")))
    print("Motif des appels servis par Scaleway :",
          collections.Counter(a.get("motif") for t in T for a in t["appels"] if a["fournisseur"] == "scaleway" and not a.get("echec")))
    print("Erreurs HTTP du fournisseur (429, 5xx) dans les appels :",
          sum(1 for t in T for a in t["appels"] if str(a.get("echec") or "").startswith("HTTP")))
    print("\nTours coupés à l'échéance de 210 s :")
    for t in T:
        if coupe(t):
            seq = " > ".join(f"{a['fournisseur'][0].upper()}{a['secondes']:.0f}{'!' + a['echec'] if a.get('echec') else ''}"
                             for a in t["appels"])
            print(f"  n={t['n']:2} {t['_debut']:%H:%M:%S} {t['secours']:6} {t['persona'] or '-':6} {seq}")

    print("\n## 4. Élèves en même temps\n")
    def actifs(x, excl=None):
        return sum(1 for t in T if t is not excl and t["_debut"] <= x < t["_fin"])
    C2 = []
    for t in T:
        x = t["_debut"] + dt.timedelta(seconds=(t["latences_pipeline"] or {}).get("filtre", 0))
        for a in t["appels"]:
            C2.append({"t": t, "a": a, "d": x, "f": x + dt.timedelta(seconds=a["secondes"])})
            x += dt.timedelta(seconds=a["secondes"])
    M = [c for c in C2 if c["a"]["fournisseur"] == "mistral"]
    for c in M:
        c["autres"] = actifs(c["d"], c["t"])
    print("Fenêtre d'un appel : début du tour + filtre + appels précédents (le reste, 1,0 s de médiane, est ignoré).")
    print("Autres tours en cours au départ d'un appel au cerveau chez Mistral :")
    for k in sorted({c["autres"] for c in M}):
        G = [c for c in M if c["autres"] == k]
        ko = [c for c in G if c["a"].get("echec") in ("FournisseurMuet", "FournisseurLent")]
        o = [c["a"] for c in G if not c["a"].get("echec")]
        deb = [a["sortie"] / (a["secondes"] - a["premier_octet_s"]) for a in o if a["secondes"] - a["premier_octet_s"] > 1]
        print(f"  {k} autre(s) : {len(G):3} appels, {len(ko):2} muets ou lents ({len(ko) / len(G):.1%}) ; aboutis : durée "
              f"med {q([a['secondes'] for a in o], .5)} s, 1er octet med {q([a['premier_octet_s'] for a in o], .5)} s, "
              f"débit med {q(deb, .5) and round(q(deb, .5))} jetons/s")
    seul = [c for c in M if c["autres"] == 0]
    acc = [c for c in M if c["autres"] > 0]
    ks = sum(1 for c in seul if c["a"].get("echec") in ("FournisseurMuet", "FournisseurLent"))
    ka = sum(1 for c in acc if c["a"].get("echec") in ("FournisseurMuet", "FournisseurLent"))
    print(f"Test exact de Fisher, seul {ks}/{len(seul)} contre accompagné {ka}/{len(acc)} : p = {fisher(ks, len(seul), ka, len(acc)):.3f}")
    for t in T:
        pts = [t["_debut"]] + [o["_debut"] for o in T if t["_debut"] < o["_debut"] < t["_fin"]]
        t["cmax"] = max(actifs(p) for p in pts)
    print("\nTours par nombre maximal de tours simultanés pendant le tour (lui compris) :")
    for k in sorted({t["cmax"] for t in T}):
        G = [t for t in T if t["cmax"] == k]
        print(f"  {k} : {len(G):2} tours, {sum(bascule(t) for t in G):2} basculés, {sum(coupe(t) for t in G)} coupés, "
              f"latence med {q([t['latence_s'] for t in G], .5):.0f} s")
    print("  (biais : un tour qui bascule dure plus longtemps, donc chevauche plus ; ce tableau ne dit pas le sens de la cause)")
    print("\nChronologie (tranches de 10 min, UTC ; Paris = UTC+1) :")
    print("  tranche | tours lancés | élèves en moyenne en même temps | appels Mistral | muets ou lents | basculés | coupés")
    tr = collections.defaultdict(lambda: {"tours": 0, "occ": 0.0, "appels": 0, "pannes": 0, "bas": 0, "coupes": 0})
    def tranche(x):
        return x.replace(minute=x.minute // 10 * 10, second=0, microsecond=0)
    for t in T:
        k = tranche(t["_debut"])
        tr[k]["tours"] += 1
        tr[k]["bas"] += bascule(t)
        tr[k]["coupes"] += coupe(t)
        x = t["_debut"]
        while x < t["_fin"]:
            k2 = tranche(x)
            fin = min(t["_fin"], k2 + dt.timedelta(minutes=10))
            tr[k2]["occ"] += (fin - x).total_seconds() / 600
            x = fin
    for c in M:
        k = tranche(c["d"])
        tr[k]["appels"] += 1
        tr[k]["pannes"] += c["a"].get("echec") in ("FournisseurMuet", "FournisseurLent")
    for k in sorted(tr):
        v = tr[k]
        print(f"  {k:%H:%M} | {v['tours']:2} | {v['occ']:.1f} | {v['appels']:2} | {v['pannes']:2} | {v['bas']:2} | {v['coupes']}")
    print(f"\nMaximum de tours simultanés : {max(t['cmax'] for t in T)}")
    pm, tok = collections.Counter(), collections.Counter()
    for c in M:
        m = c["f"].replace(second=0, microsecond=0)
        pm[m] += 1
        tok[m] += (c["a"].get("entree") or 0) + (c["a"].get("sortie") or 0)
    print(f"Charge envoyée à Mistral (cerveau, par minute de fin d'appel) : au plus {max(pm.values())} appels et "
          f"{max(tok.values())} jetons (entrée + sortie) dans une minute")
    r1, r60 = collections.Counter(), collections.Counter()
    for ligne in JOURNAL.open(encoding="utf-8"):
        m = re.match(r"(\S+ \d\d:\d\d:\d\d),\d+ \[INFO\] HTTP Request: POST https://api.eu.mistral.ai", ligne)
        if m:
            r1[m.group(1)] += 1
            r60[m.group(1)[:16]] += 1
    print(f"Réponses de Mistral journalisées (toutes routes, appels aboutis seulement) : au plus {max(r1.values())} dans une "
          f"seconde, {max(r60.values())} dans une minute")
    print("Tours joués sans autre tour en cours :",
          [(t["n"], round(t["latence_s"]), "B" if bascule(t) else "-") for t in T if t["cmax"] == 1])


# Lu par Jarvis dans la console Mistral (session de Matteo, 02/12 vers 20h30 heure du poste ; ordre 2026-12-02-2013,
# complément). Usage : admin.mistral.ai/organization/usage, fenêtre du 01/12 de 18h20 à 21h30 heure de Paris (la page est
# en UTC+1), jetons arrondis par la console. Limites : admin.mistral.ai/plateforme/limits, région Global.
CONSOLE = {
    "zai-glm-5-3": {"requetes": 216, "entree_hors_cache": 1_400_000, "cache": 1_580_000, "sortie": 643_270},
    "mistral-small-2603": {"requetes": 208, "entree_hors_cache": 284_170, "cache": 55_210, "sortie": 4_970},
    "mistral-embed-2312": {"requetes": 94, "jetons": 3_270},
}
LIMITES = {"zai-glm-5-3": (32_000_000, 66.67), "mistral-small-2603": (2_000_000, 33.33),
           "mistral-embed-2312": (20_000_000, 24.0)}
FENETRE = (dt.datetime(2026, 12, 1, 17, 20), dt.datetime(2026, 12, 1, 20, 30))   # UTC


def console():
    T, _, _ = lire()
    w0, w1 = FENETRE
    print("\n## 5. Rapprochement avec la console Mistral (fenêtre 17h20-20h30 UTC, lue par Jarvis le 02/12)\n")
    ok = ko = ko_oct = e = c = s = 0
    est_e = est_s = 0.0
    sources = collections.Counter()
    deb = q([a["sortie"] / (a["secondes"] - a["premier_octet_s"]) for t in T for a in t["appels"]
             if a["fournisseur"] == "mistral" and not a.get("echec") and a.get("premier_octet_s") is not None
             and a["secondes"] - a["premier_octet_s"] > 1 and a["sortie"]], .5)
    for t in T:
        x = t["_debut"] + dt.timedelta(seconds=(t["latences_pipeline"] or {}).get("filtre", 0))
        ap = t["appels"]
        for i, a in enumerate(ap):
            d = x
            x += dt.timedelta(seconds=a["secondes"])
            if a["fournisseur"] != "mistral" or not (w0 <= d < w1):
                continue
            if not a.get("echec"):
                ok += 1
                e += a["entree"]
                c += a["cache"] or 0
                s += a["sortie"]
                continue
            ko += 1
            # Entrée d'un appel interrompu : la même demande rejouée chez Scaleway juste après, sinon l'appel abouti
            # précédent du tour plus sa sortie (estimation).
            if i + 1 < len(ap) and ap[i + 1]["fournisseur"] == "scaleway" and ap[i + 1].get("entree"):
                est_e += ap[i + 1]["entree"]
                sources["secours suivant"] += 1
            else:
                prec = [p for p in ap[:i] if p.get("entree")]
                if prec:
                    est_e += prec[-1]["entree"] + prec[-1]["sortie"]
                    sources["précédent + sa sortie"] += 1
                else:
                    sources["inconnue"] += 1
            if a.get("premier_octet_s") is not None:
                ko_oct += 1
                est_s += (a["secondes"] - a["premier_octet_s"]) * deb
    k = CONSOLE["zai-glm-5-3"]
    print("zai-glm-5-3 | console | journal, appels aboutis | écart | estimation des appels interrompus")
    print(f"  requêtes | {k['requetes']} | {ok} (+ {ko} interrompus = {ok + ko}) | {k['requetes'] - ok} | {ko}")
    print(f"  entrée en cache | {k['cache']} | {c} | {k['cache'] - c} | (non estimée)")
    print(f"  entrée hors cache | {k['entree_hors_cache']} | {e - c} | {k['entree_hors_cache'] - (e - c)} | {est_e:.0f} "
          f"(sources : {dict(sources)})")
    print(f"  sortie | {k['sortie']} | {s} | {k['sortie'] - s} | au plus {est_s:.0f} ({ko_oct} appels interrompus après "
          f"des octets, au débit médian de {deb:.0f} jetons/s)")
    ecart_usd = (k["entree_hors_cache"] - (e - c)) * PRIX["zai-glm-5-3"][0] / 1e6 + (k["sortie"] - s) * PRIX["zai-glm-5-3"][1] / 1e6
    vu_usd = ((e - c) * PRIX["zai-glm-5-3"][0] + c * PRIX_CACHE["zai-glm-5-3"] + s * PRIX["zai-glm-5-3"][1]) / 1e6
    print(f"  écart aux tarifs USD de config.py : {ecart_usd:.3f} USD, contre {vu_usd:.3f} USD comptés au journal "
          f"(+{100 * ecart_usd / vu_usd:.0f} %)")
    n200 = 0
    for ligne in JOURNAL.open(encoding="utf-8"):
        m = re.match(r"(\S+ \S+),\d+ \[INFO\] HTTP Request: POST https://api.eu.mistral.ai/v1/chat/completions", ligne)
        if m and w0 <= dt.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S") < w1:
            n200 += 1
    print(f"mistral-small-2603 : console {CONSOLE['mistral-small-2603']['requetes']} requêtes ; journal : {n200} réponses "
          f"chat aboutis de Mistral moins {ok} appels du cerveau = {n200 - ok}")
    emb = [t["usage"]["mistral-embed-2312"] for t in T if "mistral-embed-2312" in t["usage"] and w0 <= t["_debut"] < w1]
    print(f"mistral-embed-2312 : console {CONSOLE['mistral-embed-2312']['requetes']} requêtes, "
          f"{CONSOLE['mistral-embed-2312']['jetons']} jetons ; journal {sum(u['appels'] for u in emb)} appels, "
          f"{sum(u['entree'] for u in emb)} jetons")
    print("\nLimites du compte (console, région Global) contre le pic du 01/12 :")
    print(f"  zai-glm-5-3 : {LIMITES['zai-glm-5-3'][0]} jetons par minute et {LIMITES['zai-glm-5-3'][1]} requêtes par "
          f"seconde ; pic : 162 788 jetons dans une minute (section 4), soit {100 * 162_788 / LIMITES['zai-glm-5-3'][0]:.2f} % ;"
          f" au plus 4 réponses de Mistral par seconde, toutes routes")


if __name__ == "__main__":
    main()
    console()
