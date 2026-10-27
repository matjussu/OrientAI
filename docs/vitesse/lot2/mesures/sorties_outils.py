"""Livrable 4 : sorties d'outils. Par outil et par champ, taille en jetons et part réellement utilisée dans les réponses ;
champs jamais utilisés ; redondances de forme. AUCUNE modification du code : lecture des traces seulement.

Usage : TRACES_V2N=<dossier> python docs/vitesse/lot2/mesures/sorties_outils.py > sorties_outils.txt
Taille : caractères du texte rendu au modèle (`trace.outils[].texte`) x 0,31 jeton par caractère (`commun.py`).

« Utilisé » se mesure ainsi, sur la réponse FINALE du tour :
- lire_fiche, comparer : un chiffre est repris si le vérificateur l'a adossé à cette fiche et à cette clé
  (`trace.verification_finale.adosses[].porteurs`, clé ramenée à son libellé par `trace.outils[].valeurs`). Un champ sans
  valeur numérique (statut, « sélective », alternance oui/non) n'est pas vu par le vérificateur : usage NON MESURÉ.
  Les parties « Définition » et « Ne dit pas » cadrent la lecture du chiffre : elles ne se citent pas, leur usage n'est
  pas mesurable ainsi ; on mesure seulement leur taille et leurs répétitions.
- chercher_connaissance, metiers : une section ou un métier [[id]] est utilisé s'il est cité (`trace.citations`).
- chercher_formations, chercher_masters, trouver_formation : une formation [id] est « reprise » si la réponse la désigne
  ou adosse un de ses chiffres (`trace.designees`, porteurs), « lue » si un outil suivant du tour la lit.
- suites : une mention de master est reprise si la réponse la nomme (`trace.suites_nommees`, ou texte de la réponse).
Redondances : lignes identiques rendues deux fois dans un même tour (deux outils, ou deux appels du même outil) ;
provenance « (session ..., page relevée le ..., Sx) » répétée à chaque ligne ; définitions identiques répétées dans une
même sortie sous deux libellés.
"""
from __future__ import annotations

import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import BANCS, JETONS_PAR_CARACTERE, tours_banc  # noqa: E402

J = JETONS_PAR_CARACTERE
RE_FICHE = re.compile(r"^\[fiche ([^\]]+)\]")
RE_ID_LISTE = re.compile(r"^- \[([^\]]+)\]")
RE_SECTION = re.compile(r"^\[\[([^\]]+)\]\]")
RE_METIER = re.compile(r"\[\[(m-[0-9a-f]+)\]\]")
RE_PROV = re.compile(r"\((?:session|20\d\d)[^()]*?S\d+\)")


def decouper_ligne(l: str) -> dict:
    """Ligne « - Libellé : valeur (provenance) . Définition : ... Ne dit pas : ... »."""
    corps = l[2:]
    lib, _, reste = corps.partition(" : ")
    val, _, defi = reste.partition(" Définition : ")
    defi, _, ndp = defi.partition(" Ne dit pas : ")
    prov = sum(len(m) for m in RE_PROV.findall(val))
    return {"libelle": lib.strip(), "valeur": len(lib) + 5 + len(val) - prov, "provenance": prov,
            "definition": len(defi) + (14 if defi else 0), "ne_dit_pas": len(ndp) + (14 if ndp else 0),
            "texte_definition": defi.strip()}


def main() -> None:
    par_outil = collections.defaultdict(lambda: {"n": 0, "car": 0})
    champs = collections.defaultdict(lambda: collections.Counter())
    entete = collections.Counter()
    listes = collections.defaultdict(collections.Counter)
    sections = collections.Counter()
    suites = collections.Counter()
    redond = collections.Counter()
    tot_car = 0
    n_tours = 0
    induit = collections.Counter()      # jetons x appels suivants du tour (tours au rattachement sûr)
    entree_sure = [0]                   # entrée totale du cerveau sur ces mêmes tours (relevé du client)
    for nom, chemin in BANCS.items():
        if not os.path.exists(chemin):
            continue
        for t in tours_banc(chemin):
            tr = t["trace"]
            if not t["outils"]:
                continue
            n_tours += 1
            vf = tr.get("verification_finale") or {}
            porteurs = {(p["id"], p["cle"]) for a in vf.get("adosses") or [] for p in a.get("porteurs") or []}
            cites = set(tr.get("citations") or [])
            designees = set(tr.get("designees") or []) | {i for i, _ in porteurs}
            reponse = (t["answer"] or "").lower()
            nommees = {m.lower() for m in tr.get("suites_nommees") or []}
            vues_tour = collections.Counter()
            # Appels suivants de chaque outil : une sortie est relue à chaque appel qui la suit dans le tour.
            suivants = {}
            if t["appels"] and t["sur"]:
                entree_sure[0] += sum(a["entree"] for a in t["appels"])
                for ka, a in enumerate(t["appels"]):
                    for i in a.get("indices") or []:
                        suivants[i] = len(t["appels"]) - 1 - ka
            deja = set()
            for k, o in enumerate(t["outils"]):
                texte = o.get("texte") or ""
                if not o.get("execute", True) or o.get("erreur"):
                    continue
                n = o["nom"]
                par_outil[n]["n"] += 1
                par_outil[n]["car"] += len(texte)
                tot_car += len(texte)
                lignes = texte.splitlines()
                for l in lignes:
                    if len(l) > 40:
                        vues_tour[l] += 1
                if k in suivants:
                    induit[n] += len(texte) * suivants[k]
                    induit["(total sûr)"] += len(texte) * suivants[k]
                    induit["(lignes déjà rendues plus tôt dans le tour)"] += sum(
                        (len(l) + 1) * suivants[k] for l in lignes if len(l) > 40 and l in deja)
                    deja |= {l for l in lignes if len(l) > 40}
                lus_ensuite = {i for o2 in t["outils"][k + 1:] for i in
                               (lambda a: (a.get("ids") or ([a["id"]] if a.get("id") else [])) if isinstance(a, dict)
                                else [])(o2.get("arguments"))}
                if n in ("lire_fiche", "comparer"):
                    lib_par_cle = {(v["id"], v["cle"]): v.get("libelle") for v in o.get("valeurs") or []}
                    utilises = {(i, lib_par_cle.get((i, c))) for i, c in porteurs if (i, c) in lib_par_cle}
                    numeriques = {(v["id"], v.get("libelle")) for v in o.get("valeurs") or []}
                    fiche = None
                    defs_vues = collections.Counter()
                    for l in lignes:
                        m = RE_FICHE.match(l)
                        if m:
                            fiche = m.group(1)
                            url = l.find("fiche officielle : ")
                            entete["en-tête de fiche, hors lien"] += len(l) - (len(l) - url if url >= 0 else 0)
                            entete["lien « fiche officielle »"] += (len(l) - url) if url >= 0 else 0
                            continue
                        if l.startswith("Sources : "):
                            entete["ligne « Sources »"] += len(l)
                            continue
                        if l.startswith("Définitions données"):
                            entete["phrase d'en-tête"] += len(l)
                            continue
                        if not l.startswith("- ") or n == "comparer":
                            entete["autres lignes" + (" (comparer)" if n == "comparer" else "")] += len(l)
                            continue
                        d = decouper_ligne(l)
                        c = champs[d["libelle"]]
                        c["lignes"] += 1
                        for part in ("valeur", "provenance", "definition", "ne_dit_pas"):
                            c[part] += d[part]
                        if (fiche, d["libelle"]) in numeriques:
                            c["numerique"] += 1
                            c["repris"] += (fiche, d["libelle"]) in utilises
                        if d["texte_definition"]:
                            defs_vues[d["texte_definition"]] += 1
                    for dtexte, k2 in defs_vues.items():
                        if k2 > 1:
                            redond["définition identique répétée dans une même sortie"] += (k2 - 1) * len(dtexte)
                elif n in ("chercher_connaissance",):
                    courant = None
                    for l in lignes:
                        m = RE_SECTION.match(l)
                        if m:
                            courant = m.group(1)
                            sections["sections"] += 1
                            sections["sections citées"] += courant in cites
                        if courant:
                            sections["car"] += len(l) + 1
                            sections["car cités"] += (len(l) + 1) if courant in cites else 0
                        else:
                            sections["car en-tête"] += len(l) + 1
                elif n == "metiers":
                    for l in lignes:
                        m = RE_METIER.search(l)
                        if m:
                            sections["métiers"] += 1
                            sections["métiers cités"] += m.group(1) in cites
                            sections["car métiers"] += len(l) + 1
                            sections["car métiers cités"] += (len(l) + 1) if m.group(1) in cites else 0
                        else:
                            sections["car métiers hors liste"] += len(l) + 1
                elif n in ("chercher_formations", "chercher_masters", "trouver_formation"):
                    for l in lignes:
                        m = RE_ID_LISTE.match(l)
                        if m:
                            i = m.group(1)
                            s = listes[n]
                            s["formations"] += 1
                            s["car formations"] += len(l) + 1
                            s["reprises"] += i in designees
                            s["lues ensuite"] += i in lus_ensuite
                            s["ni l'un ni l'autre"] += (i not in designees and i not in lus_ensuite)
                            s["car ni l'un ni l'autre"] += (len(l) + 1) if (i not in designees and i not in lus_ensuite) else 0
                            s["car provenance"] += sum(len(x) for x in RE_PROV.findall(l))
                        else:
                            listes[n]["car hors liste"] += len(l) + 1
                elif n == "suites":
                    for l in lignes:
                        if l.startswith("- ") and " : " in l:
                            mention = l[2:].split(" : ")[0].strip().lower()
                            suites["mentions"] += 1
                            suites["car mentions"] += len(l) + 1
                            ok = mention in nommees or mention in reponse
                            suites["reprises"] += ok
                            vide = "aucun master" in l
                            suites["mentions sans master dans la base"] += vide
                            suites["car mentions sans master"] += (len(l) + 1) if vide else 0
                            suites["sans master, reprises"] += vide and ok
                        else:
                            suites["car hors liste"] += len(l) + 1
            for l, k in vues_tour.items():
                if k > 1:
                    redond["ligne identique rendue plusieurs fois dans un tour"] += (k - 1) * len(l)

    print(f"Sorties d'outils, {n_tours} tours avec outils, bancs Mistral (commun.BANCS) ; jetons = caractères x {J}.")
    print(f"\n1. Par outil (sorties sans erreur) : total {tot_car * J / 1e3:.0f} k jetons")
    for n, v in sorted(par_outil.items(), key=lambda kv: -kv[1]["car"]):
        print(f"  {n:24} {v['n']:5} sorties  {v['car'] * J / 1e3:8.0f} k jetons  {v['car'] / tot_car:5.0%}  "
              f"moyenne {v['car'] * J / v['n']:6.0f} jetons")
    print(f"\n1 bis. Entrée induite (tours au rattachement sûr) : chaque sortie compte autant de fois qu'il reste d'appels "
          f"dans le tour ; total {induit['(total sûr)'] * J / 1e6:.2f} M jetons, soit "
          f"{induit['(total sûr)'] * J / entree_sure[0]:.0%} de l'entrée du cerveau sur ces tours ({entree_sure[0] / 1e6:.2f} M)")
    for n, v in induit.most_common():
        if not n.startswith("(total"):
            print(f"  {n:46} {v * J / 1e6:6.2f} M jetons  {v / induit['(total sûr)']:5.0%}")
    tf = sum(sum(c[p] for p in ("valeur", "provenance", "definition", "ne_dit_pas")) for c in champs.values())
    te = sum(entete.values())
    print(f"\n2. lire_fiche (et comparer) : lignes de champ {tf * J / 1e3:.0f} k jetons, reste {te * J / 1e3:.0f} k")
    tot_parts = {p: sum(c[p] for c in champs.values()) for p in ("valeur", "provenance", "definition", "ne_dit_pas")}
    print("  part de chaque morceau des lignes de champ : " + ", ".join(
        f"{p} {v * J / 1e3:.0f} k ({v / tf:.0%})" for p, v in tot_parts.items()))
    for k, v in entete.most_common():
        print(f"  {k:36} {v * J / 1e3:6.0f} k jetons")
    print(f"\n  {'champ (libellé)':62} {'lignes':>6} {'k jetons':>8} {'dont déf.+ne dit pas':>20} {'chiffré':>7} "
          f"{'repris':>6} {'taux':>6}")
    for lib, c in sorted(champs.items(), key=lambda kv: -sum(kv[1][p] for p in tot_parts)):
        taille = sum(c[p] for p in tot_parts)
        if taille * J < 1000:
            continue
        taux = f"{c['repris'] / c['numerique']:.1%}" if c["numerique"] else "n. m."
        print(f"  {lib[:62]:62} {c['lignes']:6} {taille * J / 1e3:8.1f} {(c['definition'] + c['ne_dit_pas']) * J / 1e3:20.1f} "
              f"{c['numerique']:7} {c['repris']:6} {taux:>6}")
    jamais = [(lib, c) for lib, c in champs.items() if c["numerique"] >= 20 and c["repris"] == 0]
    print(f"\n  Champs chiffrés jamais repris (au moins 20 lignes chiffrées) : {len(jamais)}, "
          f"{sum(sum(c[p] for p in tot_parts) for _, c in jamais) * J / 1e3:.1f} k jetons")
    for lib, c in sorted(jamais, key=lambda kv: -sum(kv[1][p] for p in tot_parts)):
        print(f"   - {lib} ({c['numerique']} lignes, {sum(c[p] for p in tot_parts) * J / 1e3:.1f} k jetons)")
    nm = [(lib, c) for lib, c in champs.items() if not c["numerique"] and sum(c[p] for p in tot_parts) * J >= 1000]
    print(f"  Champs sans valeur chiffrée (usage non mesuré par le vérificateur) : {len(nm)}, "
          f"{sum(sum(c[p] for p in tot_parts) for _, c in nm) * J / 1e3:.1f} k jetons")

    print("\n3. chercher_connaissance et metiers")
    s = sections
    if s["sections"]:
        print(f"  sections rendues {s['sections']}, citées {s['sections citées']} ({s['sections citées'] / s['sections']:.0%}) ; "
              f"jetons des sections {s['car'] * J / 1e3:.0f} k, dont citées {s['car cités'] * J / 1e3:.0f} k "
              f"({s['car cités'] / max(1, s['car']):.0%}) ; en-têtes {s['car en-tête'] * J / 1e3:.0f} k")
    if s["métiers"]:
        print(f"  métiers rendus {s['métiers']}, cités {s['métiers cités']} ({s['métiers cités'] / s['métiers']:.0%}) ; "
              f"jetons des lignes de métier {s['car métiers'] * J / 1e3:.0f} k ; hors liste "
              f"{s['car métiers hors liste'] * J / 1e3:.0f} k")
    print("\n4. Listes de formations")
    for n, v in listes.items():
        print(f"  {n:20} formations listées {v['formations']}, reprises {v['reprises']} ({v['reprises'] / max(1, v['formations']):.0%}), "
              f"lues ensuite {v['lues ensuite']}, ni l'un ni l'autre {v['ni l\'un ni l\'autre']} ; jetons des lignes "
              f"{v['car formations'] * J / 1e3:.0f} k (dont ni l'un ni l'autre {v['car ni l\'un ni l\'autre'] * J / 1e3:.0f} k, "
              f"provenance {v['car provenance'] * J / 1e3:.0f} k), hors liste {v['car hors liste'] * J / 1e3:.0f} k")
    print("\n5. suites")
    v = suites
    if v["mentions"]:
        print(f"  mentions listées {v['mentions']}, reprises {v['reprises']} ({v['reprises'] / v['mentions']:.0%}) ; "
              f"sans master dans la base {v['mentions sans master dans la base']} "
              f"({v['car mentions sans master'] * J / 1e3:.0f} k jetons), dont reprises {v['sans master, reprises']} ; "
              f"jetons des mentions {v['car mentions'] * J / 1e3:.0f} k, hors liste {v['car hors liste'] * J / 1e3:.0f} k")
    print("\n6. Redondances de forme")
    for k, v in redond.items():
        print(f"  {k} : {v * J / 1e3:.0f} k jetons ({v / tot_car:.1%} des sorties)")
    prov = tot_parts["provenance"] + sum(x["car provenance"] for x in listes.values())
    print(f"  provenance « (session ..., Sx) » écrite à chaque ligne (fiches et listes) : {prov * J / 1e3:.0f} k jetons "
          f"({prov / tot_car:.1%} des sorties)")


if __name__ == "__main__":
    main()
