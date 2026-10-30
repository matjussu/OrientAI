"""Chantier vitesse, phase 0 (ordre 2026-10-30-0840) : où part le temps et le coût d'un tour, étape par étape. 0 USD.

Lecture seule des traces des bancs servis par Scaleway (comme la prod depuis le 20/10), bras de référence seulement
(prompt v8, sans voie (b)) : v2p (27/10), v2r (29/10), v2s (29/10, la prod). Les bancs joués chez Mistral (recette v2s,
recette v2r) ne servent pas : le fournisseur change le débit et le prix.

Rôle de chaque appel au cerveau : `docs/vitesse/lot2/mesures/commun.py` (`tours_banc`, `rattacher`, `roles`), repris tel
quel. Coût au prix publié de Scaleway (`src/eval/battery/config.py`, PRICES["glm-5.3"], aucun tarif de cache publié),
le filtre et l'embedding au prix de Mistral. Un appel coupé à l'échéance n'a pas de jetons relevés (B171) : son temps
compte, son coût non.

Sortie : `phase0.txt` et `phase0.json` à côté de ce fichier.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter, defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.abspath(os.path.join(ICI, "../../../.."))
sys.path.insert(0, os.path.join(DEPOT, "docs/vitesse/lot2/mesures"))
sys.path.insert(0, DEPOT)
from commun import med, q, roles, tours_banc  # noqa: E402
from src.eval.battery.config import PRICES  # noqa: E402

R = f"{DEPOT}/results/multiversion"
JEUX = {
    "v2p 27/10 banc v2q": f"{R}/2026-10-27_banc_v2q/v2p__vertical.jsonl",
    "v2p 27/10 éclaireur v2q": f"{R}/2026-10-27_eclaireur_v2q/v2p__vertical.jsonl",
    "v2r 29/10 capture": f"{R}/2026-10-29_capture_reflexion/v2r__vertical.jsonl",
    "v2r 29/10 éclaireur (b)": f"{R}/2026-10-29_eclaireur_voie_b/v2r__vertical.jsonl",
    "v2r 29/10 recette lot chiffres": f"{R}/2026-10-29_recette_lot_chiffres/v2r__vertical.jsonl",
    "v2s 29/10 éclaireur (b) 2": f"{R}/2026-10-29_eclaireur_voie_b_2/v2s__vertical.jsonl",
}
PIN, POUT = (p / 1e6 for p in PRICES["glm-5.3"])
LECTURES = {"lire_fiche", "comparer"}
CHERCHE = {"trouver_formation", "chercher_formations", "chercher_masters", "chercher_connaissance", "suites", "metiers"}
# Outils qui rendent des identifiants de formation : seuls leurs résultats sans identifiant sont des « vides ». `metiers`,
# `suites` et `chercher_connaissance` n'en rendent jamais, même pleins (audit des outils du 30/10, §2.2).
FORMATIONS = {"trouver_formation", "chercher_formations", "chercher_masters"}


def cout_appel(a: dict) -> float:
    return a["entree"] * PIN + a["sortie"] * POUT


def cout_annexe(ligne: dict) -> float:
    """Filtre (mistral-small) et embedding, au prix de Mistral, depuis le relevé du client."""
    c = 0.0
    for a in ligne.get("appels") or []:
        if a["modele"] in ("mistral-small-2603", "mistral-embed-2312"):
            pin, pout = PRICES[a["modele"]]
            c += ((a.get("entree") or 0) * pin + (a.get("sortie") or 0) * pout) / 1e6
    return c


def causes_reecriture(t: dict) -> set[str]:
    """Ce qui a déclenché la réécriture (`pipeline._cerveau`), lu dans la 1re vérification et les drapeaux du tour."""
    v = (t.get("verifications") or [{}])[0]
    c = set()
    if v.get("non_adosses") or v.get("mal_nommes") or v.get("comptes_non_adosses") or v.get("nombres_cites"):
        c.add("chiffres")
    if v.get("absences"):
        c.add("absences")
    if v.get("citations_invalides"):
        c.add("citations")
    if t.get("c4_declenche"):
        c.add("suites (C4)")
    if t.get("f06_declenche"):
        c.add("F06")
    if t.get("lecture_office"):
        c.add("lecture d'office (M5)")
    if t.get("c5_declenche"):
        c.add("métiers (C5)")
    return c or {"inconnue"}


def ids_lus(o: dict) -> list[str]:
    a = o.get("arguments")
    if isinstance(a, str):
        try:
            a = json.loads(a)
        except ValueError:
            return []
    a = a or {}
    ids = a.get("ids") or ([a["id"]] if a.get("id") else [])
    return [str(i) for i in ids]


def main() -> None:
    sortie: list[str] = []
    p = sortie.append
    tous, par_jeu = [], {}
    for nom, chemin in JEUX.items():
        lignes = [json.loads(x) for x in open(chemin)]
        tours = list(tours_banc(chemin))
        for l, tr in zip(lignes, tours):
            tr["jeu"], tr["ligne"] = nom, l
        par_jeu[nom] = tours
        tous += tours

    # ---- 1. Le tour entier
    p("# Phase 0 du chantier vitesse : où part le temps et le coût (0 USD)\n")
    p("## 1. Le tour entier, par jeu (Scaleway, bras de référence)\n")
    p(f"{'jeu':34s} {'tours':>5s} {'méd s':>6s} {'p90 s':>6s} {'échéance':>9s} {'secours':>8s} {'méd USD':>8s} "
      f"{'p90 USD':>8s} {'débit réd.':>10s}")
    for nom, tours in list(par_jeu.items()) + [("TOUS", tous)]:
        lat = [t["latence"] for t in tours if t["latence"] is not None]
        ok = [t for t in tours if t["appels"] is not None]
        couts = [sum(cout_appel(a) for a in t["appels"]) + cout_annexe(t["ligne"]) for t in ok]
        debit = [a["sortie"] / a["s"] for t in ok for a, r in zip(t["appels"], roles(t))
                 if r == "REDACTION" and a["s"] and a["s"] > 3]
        ech = sum(t["echeance"] for t in tours)
        sec = sum(bool(t["secours"]) for t in tours)
        p(f"{nom:34s} {len(tours):5d} {med(lat):6.1f} {q(lat, .9):6.1f} {ech:4d} ({ech / len(tours):3.0%}) {sec:8d} "
          f"{med(couts):8.4f} {q(couts, .9):8.4f} {med(debit):8.0f}/s")
    p("\nDébit réd. : jetons de sortie par seconde des rédactions de plus de 3 s (médiane). Le débit de Scaleway varie "
      "d'un jour à l'autre (banc v2q, avenant section 4) : les secondes se comparent dans un même jeu, les jetons partout.")

    # ---- 2. Décomposition du temps et du coût par étape
    ok = [t for t in tous if t["appels"] is not None]
    p(f"\n## 2. Par étape, sur les {len(ok)} tours dont les appels sont appariés (sur {len(tous)})\n")
    agg = defaultdict(lambda: {"appels": 0, "s": 0.0, "entree": 0, "sortie": 0, "raisonnement": 0, "usd": 0.0,
                               "par_appel_s": [], "par_appel_r": []})
    total_s = total_usd = 0.0
    hors = {"filtre": 0.0, "outils": 0.0, "coupés (échéance)": 0.0, "reste (code, vérification, réseau)": 0.0}
    for t in ok:
        l, tr = t["ligne"], t["trace"]
        for a, r in zip(t["appels"], roles(t)):
            r = r.replace("+profil", "")
            g = agg[r]
            g["appels"] += 1
            g["s"] += a["s"]
            g["entree"] += a["entree"]
            g["sortie"] += a["sortie"]
            g["raisonnement"] += a["raisonnement"]
            g["usd"] += cout_appel(a)
            g["par_appel_s"].append(a["s"])
            g["par_appel_r"].append(a["raisonnement"])
        lat = (tr.get("latence_s") or {})
        filtre = lat.get("filtre") or 0.0
        outils = sum(o.get("secondes") or 0 for o in tr.get("outils") or [])
        coupes = sum(t["coupes"])
        modele = sum(a["s"] for a in t["appels"])
        hors["filtre"] += filtre
        hors["outils"] += outils
        hors["coupés (échéance)"] += coupes
        hors["reste (code, vérification, réseau)"] += max(0.0, (t["latence"] or 0) - filtre - outils - coupes - modele)
        total_s += t["latence"] or 0
        total_usd += sum(cout_appel(a) for a in t["appels"]) + cout_annexe(l)
    p(f"Temps total {total_s:.0f} s, coût total {total_usd:.4f} USD (cerveau au prix Scaleway, coupés non comptés).\n")
    p(f"{'étape':26s} {'appels':>6s} {'temps':>7s} {'part t':>7s} {'méd s':>6s} {'p90 s':>6s} {'max s':>6s} "
      f"{'raison. méd':>11s} {'p90':>6s} {'max':>6s} {'coût':>7s} {'part $':>7s} {'entrée/appel':>12s}")
    ordre = sorted(agg, key=lambda r: -agg[r]["s"])
    for r in ordre:
        g = agg[r]
        p(f"{r:26s} {g['appels']:6d} {g['s']:6.0f}s {g['s'] / total_s:7.1%} {med(g['par_appel_s']):6.1f} "
          f"{q(g['par_appel_s'], .9):6.1f} {max(g['par_appel_s']):6.1f} {med(g['par_appel_r']):11.0f} "
          f"{q(g['par_appel_r'], .9):6.0f} {max(g['par_appel_r']):6.0f} {g['usd']:7.3f} {g['usd'] / total_usd:7.1%} "
          f"{g['entree'] / g['appels']:12.0f}")
    for k, s in hors.items():
        p(f"{k:26s} {'':6s} {s:6.0f}s {s / total_s:7.1%}")
    ent = sum(g["entree"] for g in agg.values()) * PIN
    sor = sum(g["sortie"] for g in agg.values()) * POUT
    rai = sum(g["raisonnement"] for g in agg.values())
    sto = sum(g["sortie"] for g in agg.values())
    p(f"\nCoût du cerveau : entrée {ent:.3f} USD ({ent / (ent + sor):.0%}), sortie {sor:.3f} USD ({sor / (ent + sor):.0%}) ; "
      f"le raisonnement fait {rai / sto:.0%} des jetons de sortie.")
    n_app = [len(t["appels"]) for t in ok]
    p(f"Appels au cerveau par tour : médiane {med(n_app)}, p90 {q(n_app, .9)}, max {max(n_app)}.")

    # ---- 3. Réécritures : combien, pourquoi
    p("\n## 3. Réécritures : combien de tours, et ce qui les déclenche\n")
    rec = [t for t in ok if any(r.startswith("REECRITURE") for r in roles(t))]
    sautees = [t for t in tous if t["trace"].get("reecriture_sautee")]
    p(f"Tours avec une réécriture jouée : {len(rec)} sur {len(ok)} ({len(rec) / len(ok):.0%}) ; sautées par la garde de "
      f"temps : {len(sautees)}.")
    c_tot, c_seule, s_par = Counter(), Counter(), defaultdict(float)
    for t in rec:
        c = causes_reecriture(t["trace"])
        s = sum(a["s"] for a, r in zip(t["appels"], roles(t)) if r.startswith("REECRITURE"))
        for x in c:
            c_tot[x] += 1
            s_par[x] += s
        if len(c) == 1:
            c_seule[next(iter(c))] += 1
    tps_rec = sum(a["s"] for t in rec for a, r in zip(t["appels"], roles(t)) if r.startswith("REECRITURE"))
    p(f"Temps des réécritures : {tps_rec:.0f} s ({tps_rec / total_s:.0%} du temps total).")
    p(f"{'cause':26s} {'tours':>6s} {'seule cause':>12s}")
    for x, n in c_tot.most_common():
        p(f"{x:26s} {n:6d} {c_seule[x]:12d}")
    rec_t = [t["latence"] for t in rec]
    sans = [t["latence"] for t in ok if t not in rec and not t["echeance"]]
    p(f"Durée d'un tour : médiane {med(rec_t):.1f} s avec réécriture, {med(sans):.1f} s sans (hors échéance).")

    # ---- 4. Appels qui ne font que lire ce que la recherche précédente a rendu
    p("\n## 4. Appels de recherche qui ne font que lire des fiches déjà rendues dans le tour\n")
    lect, devinables = [], {1: 0, 3: 0, 5: 0}
    for t in ok:
        outils, rendus_ordre = t["outils"], []
        for a, r in zip(t["appels"], roles(t)):
            idx = a.get("indices")
            if idx is None:
                continue
            noms = {outils[i]["nom"] for i in idx}
            if r.startswith("RECHERCHE") and noms <= LECTURES | {"mettre_a_jour_profil"} and noms & LECTURES:
                lus = [i for k in idx for i in ids_lus(outils[k])]
                deja = [i for i in lus if i in rendus_ordre]
                if lus and len(deja) == len(lus):
                    lect.append((t, a, lus))
                    for kk in devinables:
                        tete = set()
                        for o in [outils[k] for k in range(min(idx))]:
                            if o["nom"] in CHERCHE:
                                tete |= set(map(str, (o.get("ids_rendus") or [])[:kk]))
                        if set(lus) <= tete:
                            devinables[kk] += 1
            for k in idx:
                rendus_ordre += [str(i) for i in outils[k].get("ids_rendus") or []]
    s_lect = sum(a["s"] for _, a, _ in lect)
    u_lect = sum(cout_appel(a) for _, a, _ in lect)
    p(f"{len(lect)} appels dans {len({id(t) for t, _, _ in lect})} tours : {s_lect:.0f} s ({s_lect / total_s:.1%} du temps), "
      f"{u_lect:.3f} USD ({u_lect / total_usd:.1%} du coût).")
    p("Les fiches lues sont-elles parmi les k premiers résultats d'une recherche faite avant, dans le même tour ? "
      + ", ".join(f"k={k} : {n} sur {len(lect)}" for k, n in devinables.items()))
    p("(Le code pourrait les lire d'office avec les résultats ; borne haute du gain : la lecture reste, l'appel saute.)")

    # ---- 5. Plafond des recherches, appels sans outils
    p("\n## 5. Plafond des 6 recherches\n")
    fin = [t for t in tous if t["trace"].get("fin_annoncee") or t["trace"].get("plafond_atteint")]
    p(f"Tours où le plafond est atteint (MESSAGE_FIN ou appel refusé) : {len(fin)} sur {len(tous)} ({len(fin) / len(tous):.0%}).")
    nrech = [sum(1 for o in t["outils"] if o["nom"] != "mettre_a_jour_profil" and o.get("execute", True)
                 and not o.get("par_le_code")) for t in ok]
    p(f"Recherches exécutées par tour : médiane {med(nrech)}, p90 {q(nrech, .9)}.")

    # ---- 6. Longue traîne : les appels les plus longs
    p("\n## 6. Longue traîne\n")
    seuils = (30, 60, 90)
    tout_app = [(t, a, r) for t in ok for a, r in zip(t["appels"], roles(t))]
    for s in seuils:
        x = [(t, a, r) for t, a, r in tout_app if a["s"] >= s]
        p(f"appels de {s} s ou plus : {len(x)} ({Counter(r.replace('+profil', '') for _, _, r in x).most_common()})")
    for rs in (8000, 12000):
        x = [(t, a, r) for t, a, r in tout_app if a["raisonnement"] >= rs]
        p(f"appels de {rs} jetons de raisonnement ou plus : {len(x)} ; temps {sum(a['s'] for _, a, _ in x):.0f} s "
          f"({Counter(r.replace('+profil', '') for _, _, r in x).most_common()})")
    p(f"Tours coupés à l'échéance : {sum(t['echeance'] for t in tous)} ; appels coupés : "
      f"{sum(len(t['coupes']) for t in tous)}, {sum(sum(t['coupes']) for t in tous):.0f} s.")

    # ---- 7. Raisonnement : mention du budget de recherches
    p("\n## 7. Délibération sur le budget de recherches (texte du raisonnement, jeux du 29/10)\n")
    motif = re.compile(r"(limit|plafond|nombre)[^.]{0,40}recherches|recherches?[^.]{0,30}(restante|limité|permis|max)"
                       r"|\b6 recherches|(budget|quota)[^.]{0,20}(recherche|appel)", re.I)
    n_app_txt = n_mention = 0
    for t in ok:
        for c in t["ligne"].get("appels_cerveau") or []:
            txt = c.get("raisonnement_texte") or ""
            if txt:
                n_app_txt += 1
                n_mention += bool(motif.search(txt))
    p(f"Appels dont le raisonnement évoque le budget de recherches : {n_mention} sur {n_app_txt}.")

    # ---- 8. Anatomie des tours coupés à l'échéance
    p("\n## 8. Tours coupés à l'échéance : où est passé le temps avant la coupure\n")
    ech = [t for t in ok if t["echeance"]]
    avant_red = [t for t in ech if "REDACTION" not in roles(t)]
    p(f"{len(ech)} tours ; coupés AVANT la 1re rédaction finie : {len(avant_red)} ; après (pendant la réécriture) : "
      f"{len(ech) - len(avant_red)}.")
    s_role = defaultdict(float)
    for t in ech:
        for a, r in zip(t["appels"], roles(t)):
            s_role[r.replace("+profil", "")] += a["s"]
        s_role["appel coupé"] += sum(t["coupes"])
    tot = sum(s_role.values())
    p("Temps des tours coupés, par étape : " + ", ".join(f"{r} {s:.0f} s ({s / tot:.0%})" for r, s in
                                                         sorted(s_role.items(), key=lambda x: -x[1])))
    c = [x for t in ech for x in t["coupes"]]
    p(f"Durée de l'appel coupé : médiane {med(c):.0f} s, min {min(c):.0f} s, max {max(c):.0f} s.")
    deb = defaultdict(list)
    for t in ok:
        for a, r in zip(t["appels"], roles(t)):
            if a["s"] and a["s"] > 3:
                deb[t["jeu"]].append(a["sortie"] / a["s"])
    p("Échéances et débit, par jeu (tous appels de plus de 3 s) : " + " ; ".join(
        f"{j} {med(d):.0f}/s, {sum(t['echeance'] for t in par_jeu[j])}/{len(par_jeu[j])}" for j, d in deb.items()))

    # Garde de temps avant la réécriture (B305, sur cette branche, pas en prod) : temps restant au départ de la
    # réécriture, pour les tours coupés après leur brouillon, et pour les réécritures finies (ce que la garde coûterait).
    def reste_au_depart(t):
        lat = (t["trace"].get("latence_s") or {})
        ecoule = (lat.get("filtre") or 0.0)
        for a, r in zip(t["appels"], roles(t)):
            if r.startswith("REECRITURE"):
                break
            ecoule += a["s"]
        ecoule += sum(o.get("secondes") or 0 for o in t["outils"])   # majorant : tous les outils comptés avant
        return (t["trace"].get("echeance_s") or 120.0) - ecoule
    coupes_apres = [reste_au_depart(t) for t in ech if "REDACTION" in roles(t)]
    finies = [(reste_au_depart(t), sum(a["s"] for a, r in zip(t["appels"], roles(t)) if r.startswith("REECRITURE")))
              for t in rec if not t["echeance"]]
    sec = Counter(t["trace"].get("secours") for t in ech)
    p(f"\nRéponse servie à l'échéance (`Pipeline._secours`) : {dict(sec)}. Un tour coupé pendant la réécriture sert DÉJÀ "
      "son premier brouillon nettoyé : la garde ne change pas ce qui est servi, elle le sert plus tôt et ne paie pas "
      "l'appel coupé.")
    p("Garde avant la réécriture (servir le brouillon nettoyé s'il reste moins de N s) :")
    for n in (20, 30, 45, 60):
        sauves = [x for x in coupes_apres if x < n]
        perdues = sum(1 for x, _ in finies if x < n)
        p(f"  N = {n:2d} s : {len(sauves)} des {len(coupes_apres)} tours coupés pendant la réécriture répondent "
          f"{sum(sauves):.0f} s plus tôt au total (médiane {med(sauves):.0f} s) ; {perdues} des {len(finies)} "
          f"réécritures finies à temps auraient été sautées")
    p(f"  temps restant au départ, tours coupés : médiane {med(coupes_apres):.0f} s ; réécritures finies : durée "
      f"médiane {med([d for _, d in finies]):.0f} s, p90 {q([d for _, d in finies], .9):.0f} s")

    # Garde de temps sur les recherches : à partir de T s écoulées, le code retire les outils (MESSAGE_FIN, mécanisme
    # existant du plafond des 6 recherches) et le prochain appel rédige. Pour chaque tour : l'appel de recherche qui
    # PART après T serait remplacé par une rédaction ; on compte les tours touchés, et pour les tours coupés avant leur
    # 1re rédaction, si une rédaction FORCÉE (sans outils, comme après le plafond des 6 recherches) de durée médiane ou
    # p90 tiendrait avant 120 s. Une rédaction forcée est deux fois plus longue qu'une libre (mesuré ci-dessous).
    red = [a["s"] for t in ok for a, r in zip(t["appels"], roles(t)) if r == "REDACTION" and not a["permis"]]
    libre = [a["s"] for t in ok for a, r in zip(t["appels"], roles(t)) if r == "REDACTION" and a["permis"]]
    red_med, red_p90 = med(red), q(red, .9)
    p(f"\nGarde de temps sur les recherches (rédaction forcée quand T s sont écoulées). Rédaction forcée sans outils : "
      f"{len(red)} mesurées, méd. {red_med:.0f} s, p90 {red_p90:.0f} s ; rédaction libre : méd. {med(libre):.0f} s, "
      f"p90 {q(libre, .9):.0f} s.")
    for T in (50, 60, 70, 80):
        touches = coupes_tenus_med = coupes_tenus_p90 = 0
        for t in ok:
            ecoule = (t["trace"].get("latence_s") or {}).get("filtre") or 0.0
            force_a = None
            for a, r in zip(t["appels"], roles(t)):
                if r.startswith("RECHERCHE") and ecoule >= T and "REDACTION" not in roles(t)[:t["appels"].index(a)]:
                    force_a = ecoule
                    break
                if r == "REDACTION":
                    break
                ecoule += a["s"]
            if force_a is None and t["echeance"] and "REDACTION" not in roles(t) and ecoule >= T:
                force_a = ecoule          # coupé pendant un appel parti après T
            if force_a is None:
                continue
            touches += 1
            if t["echeance"] and "REDACTION" not in roles(t):
                coupes_tenus_med += force_a + red_med <= 120
                coupes_tenus_p90 += force_a + red_p90 <= 120
        n_avant = sum(1 for t in ech if "REDACTION" not in roles(t))
        p(f"  T = {T} s : {touches} tours touchés sur {len(ok)} ; des {n_avant} tours coupés avant leur 1re rédaction, "
          f"{coupes_tenus_med} rédigeraient à temps (rédaction médiane), {coupes_tenus_p90} (rédaction p90)")

    # ---- 9. Entrée : préfixe fixe renvoyé à chaque appel
    p("\n## 9. Entrée du cerveau : le préfixe renvoyé à chaque appel\n")
    pref = tot_e = 0
    for t in ok:
        a0 = t["appels"][0]["entree"]
        for a in t["appels"]:
            tot_e += a["entree"]
            pref += min(a0, a["entree"])
    p(f"Entrée totale {tot_e} jetons ; part rejouée du 1er appel du tour (prompt, liste d'outils, historique, message) : "
      f"{pref / tot_e:.0%}. Premier appel : médiane {med([t['appels'][0]['entree'] for t in ok]):.0f} jetons.")
    p(f"À {PIN * 1e6:.4f} USD le million d'entrée sans tarif de cache, ce préfixe coûte {pref * PIN:.3f} USD sur "
      f"{total_usd:.3f} ({pref * PIN / total_usd:.0%}).")

    # ---- 10. Recherches vides, et appel suivant qui relance le même outil
    p("\n## 10. Recherches vides et relances\n")
    vides = relances = 0
    s_rel = u_rel = 0.0
    for t in ok:
        outils = t["outils"]
        groupes = [(a, a.get("indices")) for a in t["appels"] if a.get("indices") is not None]
        for k, (a, idx) in enumerate(groupes[:-1]):
            vid = {outils[i]["nom"] for i in idx if outils[i]["nom"] in FORMATIONS
                   and outils[i].get("execute", True) and not outils[i].get("ids_rendus") and not outils[i].get("erreur")}
            vides += len(vid)
            a2, idx2 = groupes[k + 1]
            if vid & {outils[i]["nom"] for i in idx2}:
                relances += 1
                s_rel += a2["s"]
                u_rel += cout_appel(a2)
    p(f"Recherches de formations vides (0 résultat, sans erreur) : {vides} ; appels suivants qui relancent le même outil : "
      f"{relances}, {s_rel:.0f} s ({s_rel / total_s:.1%}), {u_rel:.3f} USD ({u_rel / total_usd:.1%}).")
    err = Counter(o["nom"] for t in ok for o in t["outils"] if o.get("erreur") and o.get("execute", True))
    p(f"Outils en erreur (paramètre refusé, etc.) : {sum(err.values())} {err.most_common(5)}")
    prem = [t["appels"][0]["s"] for t in ok]
    p(f"Premier appel du tour : médiane {med(prem):.1f} s, p90 {q(prem, .9):.1f} s.")

    # ---- 11. Durée d'un appel et jetons de sortie ; contrôle de l'entrée relevée
    p("\n## 11. Durée d'un appel contre ses jetons de sortie, par jeu (moindres carrés)\n")
    for j, tours in par_jeu.items():
        xs = [a["sortie"] for t in tours if t["appels"] for a in t["appels"]]
        ys = [a["s"] for t in tours if t["appels"] for a in t["appels"]]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        a0 = my - b * mx
        r2 = 1 - sum((y - a0 - b * x) ** 2 for x, y in zip(xs, ys)) / sum((y - my) ** 2 for y in ys)
        p(f"{j:34s} {len(xs):4d} appels : s = {a0:5.2f} + sortie / {1 / b:4.0f}  (R² {r2:.3f})")
    baisses = paires = sans_outils = 0
    for t in ok:
        for a, b2 in zip(t["appels"], t["appels"][1:]):
            paires += 1
            if b2["entree"] < a["entree"]:
                baisses += 1
                sans_outils += (not b2["permis"]) and a["permis"]
    p(f"\nContrôle : entrée plus petite qu'à l'appel précédent {baisses} fois sur {paires} appels consécutifs ; dont "
      f"{sans_outils} où l'appel part sans la liste d'outils alors que le précédent l'avait.")

    open(os.path.join(ICI, "phase0.txt"), "w").write("\n".join(sortie) + "\n")
    json.dump({"jeux": {k: os.path.relpath(v, DEPOT) for k, v in JEUX.items()},
               "etapes": {r: {k: v for k, v in g.items() if not k.startswith("par_")} for r, g in agg.items()},
               "hors_modele_s": hors, "total_s": total_s, "total_usd": total_usd,
               "reecritures": {"tours": len(rec), "sur": len(ok), "causes": dict(c_tot), "seule": dict(c_seule)},
               "lectures_seules": {"appels": len(lect), "s": s_lect, "usd": u_lect, "devinables_topk": devinables}},
              open(os.path.join(ICI, "phase0.json"), "w"), ensure_ascii=False, indent=1)
    print("\n".join(sortie))


if __name__ == "__main__":
    main()
