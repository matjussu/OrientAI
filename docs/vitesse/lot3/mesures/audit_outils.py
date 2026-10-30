"""Chantier vitesse, lot 3 : audit des outils du cerveau, outil par outil. 0 USD, aucun modèle, aucune base ouverte.

Données : les 165 tours de la phase 0 (`phase0.py`, `JEUX` : bancs servis par Scaleway, bras de référence, prompt v8),
rattachement de chaque outil à l'appel qui l'a demandé par `docs/vitesse/lot2/mesures/commun.py` (`tours_banc`, champ
`indices` ; les 874 outils des 165 tours sont rattachés, dont 113 tours au découpage SÛR). Échantillon étiqueté de la
capture du 29/10 (`results/multiversion/2026-10-29_capture_reflexion/`, `lire_capture.appels`, étiquette « O »).

Conventions :
- jetons = caractères x JETONS_PAR_CARACTERE (0,31, étalonné dans commun.py ; la sonde du 26/10 chez Scaleway donne
  0,308 sur le catalogue compacté : 4 357 jetons pour 14 125 caractères, `json.dumps(..., ensure_ascii=False)`) ;
- coût au prix publié de Scaleway, PRICES["glm-5.3"] (aucun tarif de cache publié) ; total de référence : celui de
  `phase0.py` (cerveau + filtre + embedding, appels coupés non comptés), recalculé ici ;
- coût d'entrée INDUIT par une sortie d'outil : elle est ajoutée aux messages (`pipeline._boucle`) et renvoyée à chaque
  appel suivant du tour, réécriture comprise (`pipeline._cerveau` prolonge les mêmes messages) ; on compte
  caractères rendus x jetons/caractère x appels finis qui suivent x prix d'entrée. Les appels coupés à l'échéance n'ont
  pas de jetons relevés et ne sont pas comptés (comme phase0) : le coût induit est une borne basse sur ce point ;
- le catalogue est reconstruit depuis le code de CETTE branche (`src.v2.outils.catalogue`, drapeaux de
  `src/api/v2.py.fabrique_mistral` : compact=True, l4 pour la v2s seulement), pas lu dans les traces.

Sortie : `audit_outils.txt` à côté de ce fichier.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter, defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.abspath(os.path.join(ICI, "../../../.."))
CAPTURE = os.path.join(DEPOT, "results/multiversion/2026-10-29_capture_reflexion")
sys.path.insert(0, os.path.join(DEPOT, "docs/vitesse/lot2/mesures"))
sys.path.insert(0, ICI)
sys.path.insert(0, CAPTURE)
sys.path.insert(0, DEPOT)
from commun import JETONS_PAR_CARACTERE as JPC, med, q, roles, tours_banc  # noqa: E402
from phase0 import JEUX, cout_annexe, cout_appel  # noqa: E402
from src.eval.battery.config import PRICES  # noqa: E402

PIN, POUT = (p / 1e6 for p in PRICES["glm-5.3"])
PROFIL = "mettre_a_jour_profil"
PLAFOND_TXT = 120          # MESSAGE_PLAFOND, même convention que commun._cout_outil
CHERCHE_IDS = ("chercher_formations", "chercher_masters", "trouver_formation")
LECTURES = ("lire_fiche", "comparer")


def args_de(o: dict) -> dict:
    a = o.get("arguments")
    if isinstance(a, str):
        try:
            a = json.loads(a)
        except ValueError:
            return {}
    a = a or {}
    out = {}
    for k, v in a.items():          # objets imbriqués envoyés en chaîne JSON (pres_de, tri) : décodés comme le code
        if isinstance(v, str) and v.startswith("{"):
            try:
                v = json.loads(v)
            except ValueError:
                pass
        out[k] = v
    return out


def taille(o: dict) -> int:
    return len(o.get("texte") or "") if o.get("execute", True) else PLAFOND_TXT


def motif_erreur(o: dict) -> str:
    t = o.get("texte") or ""
    for rx, m in ((r"filiere .* inconnu", "filière inconnue (nom inexact)"),
                  (r"commune .* homonyme", "commune homonyme sans département"),
                  (r"mention de licence .* sans suite", "suites : mention ou sigle inconnu (MIASHS, TSI)"),
                  (r"mention .* inconnue de ma base", "metiers : mention de master inconnue"),
                  (r"formation .* inconnue", "identifiant de fiche inconnu"),
                  (r"parametres|arguments illisibles", "paramètres refusés par le schéma")):
        if re.search(rx, t):
            return m
    return t[:60]


def motif_vide(o: dict) -> str | None:
    """Résultat vide, par outil (les `ids_rendus` ne suffisent pas : metiers, suites et chercher_connaissance n'en
    rendent jamais, mesure de ce fichier, section 2)."""
    if not o.get("execute", True) or o.get("erreur"):
        return None
    n, m, t = o["nom"], o.get("meta") or {}, o.get("texte") or ""
    if n in ("chercher_formations", "chercher_masters") and m.get("nb_resultats") == 0:
        return "0 formation (note PASS/LAS rendue)" if t.startswith("Lu comme une demande de PASS") else "0 formation"
    if n == "trouver_formation" and m.get("nb_candidats") == 0:
        return "0 candidat"
    if n == "chercher_connaissance" and m.get("rien_trouve"):
        return "aucune section du corpus"
    if n == "metiers":
        if "n'est le nom exact d'aucun métier" in t:
            return "métier : nom inexact"
        if "est le nom de plusieurs fiches" in t:
            return "métier : homonyme non tranché"
        if "pas encore relié ce métier" in t:
            return "métier non relié à la base"
    if n == "suites" and m.get("nb") == 0:
        return "suites : aucune suite (fiche hors licence)" if "aucune suite connue" in t else "suites : chaîne non reliée"
    return None


def charger():
    tours = []
    for nom, chemin in JEUX.items():
        lignes = [json.loads(x) for x in open(chemin)]
        for l, t in zip(lignes, tours_banc(chemin)):
            t["jeu"], t["ligne"] = nom, l
            t["roles"] = roles(t)
            appel_de = {}
            for k, a in enumerate(t["appels"]):
                for i in a.get("indices") or []:
                    appel_de[i] = k
            t["appel_de"] = appel_de
            for i, o in enumerate(t["outils"]):
                k = appel_de.get(i)
                o["_k"] = k
                o["_suivants"] = None if k is None else len(t["appels"]) - k - 1
                o["_args"] = args_de(o)
                o["_vide"] = motif_vide(o)
            tours.append(t)
    return tours


def catalogues():
    from src.v2.outils import catalogue
    kw = dict(connaissance=True, conversation=True, fil=True, metiers=True, metiers_v06=True, lot_v2=True, eco=True)
    return {"v2s": catalogue(**kw, compact=True, l4=True), "v2p/v2r": catalogue(**kw, compact=True, l4=False),
            "v2s non compacté": catalogue(**kw, compact=False, l4=True)}


def main() -> None:
    out: list[str] = []
    p = out.append
    tours = charger()
    ok = [t for t in tours if t["appels"] is not None]
    total_usd = sum(sum(cout_appel(a) for a in t["appels"]) + cout_annexe(t["ligne"]) for t in ok)
    total_s = sum(t["latence"] or 0 for t in ok)
    entree_tot = sum(a["entree"] for t in ok for a in t["appels"])
    prefixe = sum(min(t["appels"][0]["entree"], a["entree"]) for t in ok for a in t["appels"])
    n_outils = sum(len(t["outils"]) for t in ok)
    n_att = sum(1 for t in ok for o in t["outils"] if o["_k"] is not None)
    p("# Audit des outils du cerveau, outil par outil (0 USD)\n")
    p(f"Données : {len(ok)} tours, {sum(len(t['appels']) for t in ok)} appels finis, {n_outils} outils dont {n_att} "
      f"rattachés à leur appel ; tours au découpage sûr : {sum(1 for t in ok if t.get('sur'))}. Temps total "
      f"{total_s:.0f} s, coût total {total_usd:.3f} USD (référence de phase0.txt, section 2). Prix d'entrée "
      f"{PIN * 1e6:.4f} USD le million, {JPC} jeton par caractère.")

    # ---- 1. Catalogue
    p("\n## 1. Liste d'outils envoyée au modèle (catalogue), outil par outil\n")
    cats = catalogues()
    n_permis = Counter()
    for t in ok:
        cle = "v2s" if t["jeu"].startswith("v2s") else "v2p/v2r"
        n_permis[cle] += sum(1 for a in t["appels"] if a["permis"])
    tot_permis = sum(n_permis.values())
    p(f"Appels finis partis AVEC la liste d'outils : {tot_permis} sur {sum(len(t['appels']) for t in ok)} "
      f"(v2s {n_permis['v2s']}, v2p/v2r {n_permis['v2p/v2r']}). Un appel sans outils (après la 6e recherche) ne la "
      "reçoit pas.")
    p(f"{'outil':24s} {'car. compact':>12s} {'jetons':>7s} {'car. pydantic':>13s} {'coût 165 tours':>14s} "
      f"{'part':>6s} {'appels du modèle':>16s}")
    appels_modele = Counter(o["nom"] for t in ok for o in t["outils"] if not o.get("par_le_code"))
    par_outil_cat = {}
    complet = {o["function"]["name"]: o for o in cats["v2s non compacté"]}
    for o in cats["v2s"]:
        n = o["function"]["name"]
        c = len(json.dumps(o, ensure_ascii=False))
        c_autre = {x["function"]["name"]: len(json.dumps(x, ensure_ascii=False)) for x in cats["v2p/v2r"]}[n]
        usd = (c * n_permis["v2s"] + c_autre * n_permis["v2p/v2r"]) * JPC * PIN
        par_outil_cat[n] = usd
        p(f"{n:24s} {c:12d} {c * JPC:7.0f} {len(json.dumps(complet[n], ensure_ascii=False)):13d} {usd:12.3f} $ "
          f"{usd / total_usd:6.1%} {appels_modele[n]:16d}")
    c_tot = len(json.dumps(cats["v2s"], ensure_ascii=False))
    usd_cat = sum(par_outil_cat.values())
    p(f"{'TOTAL v2s (compact)':24s} {c_tot:12d} {c_tot * JPC:7.0f} {len(json.dumps(cats['v2s non compacté'], ensure_ascii=False)):13d} "
      f"{usd_cat:12.3f} $ {usd_cat / total_usd:6.1%}")
    p(f"(v2p/v2r compact : {len(json.dumps(cats['v2p/v2r'], ensure_ascii=False))} caractères.) La liste pèse "
      f"{usd_cat / (prefixe * PIN):.0%} du préfixe rejoué de phase0 (section 9).")
    usd_car = usd_cat / c_tot       # coût de 1 caractère du catalogue v2s sur les 165 tours (approché, mêmes appels)
    p(f"Un caractère retiré du catalogue vaut {usd_car * 1000:.4f} USD par millier sur les 165 tours.")
    p("\n### 1.1 Où pèse chaque outil : description et paramètres (v2s compact, caractères)\n")
    par_nom_cat = {o["function"]["name"]: o["function"] for o in cats["v2s"]}
    for n in ("chercher_formations", "mettre_a_jour_profil", "chercher_masters", "suites", "trouver_formation",
              "lister_valeurs", "metiers", "chercher_connaissance"):
        f = par_nom_cat[n]
        props = (f["parameters"].get("properties") or {})
        defs = f["parameters"].get("$defs") or {}
        lourds = sorted(((k, len(json.dumps(v, ensure_ascii=False))) for k, v in props.items()), key=lambda x: -x[1])
        p(f"{n} : description {len(f['description'])}, $defs {len(json.dumps(defs, ensure_ascii=False))} ; paramètres "
          "les plus lourds : " + ", ".join(f"{k} {c}" for k, c in lourds[:5]))
    cm, cf_ = par_nom_cat["chercher_masters"], par_nom_cat["chercher_formations"]
    propres = {k: v for k, v in cm["parameters"]["properties"].items() if k not in cf_["parameters"]["properties"]}
    garde = len(json.dumps(propres, ensure_ascii=False))
    p(f"Fusion de chercher_masters dans chercher_formations (un type « master ») : le catalogue garde ses {len(propres)} "
      f"paramètres propres ({', '.join(propres)} : {garde} caractères) et perd le reste de l'outil "
      f"({len(json.dumps(cats['v2s'][[o['function']['name'] for o in cats['v2s']].index('chercher_masters')], ensure_ascii=False)) - garde} "
      "caractères), à quelques caractères de description près (supposé).")
    # Définition des types répétée : chercher_formations, trouver_formation et lister_valeurs portent chacun la même
    # description du paramètre `types`. La dire une fois (dans chercher_formations) et renvoyer à elle ailleurs.
    renvoi = len("mêmes valeurs que chercher_formations")
    usd_types = 0.0
    for cle, cat in (("v2s", cats["v2s"]), ("v2p/v2r", cats["v2p/v2r"])):
        fc = {o["function"]["name"]: o["function"] for o in cat}
        econ = sum(len(fc[n]["parameters"]["properties"]["types"].get("description", "")) - renvoi
                   for n in ("trouver_formation", "lister_valeurs"))
        usd_types += econ * n_permis[cle] * JPC * PIN
    desc_types = len(par_nom_cat["chercher_formations"]["parameters"]["properties"]["types"].get("description", ""))
    p(f"Description du paramètre `types` ({desc_types} caractères en v2s) répétée dans chercher_formations, "
      f"trouver_formation et lister_valeurs : la dire une fois économise {usd_types:.3f} USD ({usd_types / total_usd:.1%}).")
    th = par_nom_cat["chercher_connaissance"]["parameters"]["properties"].get("theme")
    p(f"Paramètre `theme` de chercher_connaissance : {len(json.dumps(th, ensure_ascii=False))} caractères. Dans le code "
      "servi, il ne départage que deux sections à score fusionné ÉGAL (src/v2/connaissance.py, `chercher`, tri "
      "`(-fusion[i], theme != demandé, id)`) et route T0 vers la fiche de Claire ; ce n'est plus un filtre "
      "(`theme_filtre` jamais servi).")
    jamais = [n for n in par_outil_cat if appels_modele[n] <= 3]
    usd_rares = sum(par_outil_cat[n] for n in jamais)
    p(f"Outils appelés 3 fois ou moins sur les 165 tours : {jamais} ; leur place dans la liste coûte {usd_rares:.3f} USD "
      f"({usd_rares / total_usd:.1%} du coût total).")
    # Les 165 tours mêlent 92 appels au catalogue v2s et 460 au catalogue v2p/v2r ; la prod sert la v2s. Équivalent v2s :
    # mêmes 552 appels avec outils, catalogue v2s.
    p(f"\n### 1.2 Pistes sur le catalogue, en équivalent v2s (les {tot_permis} appels avec outils, catalogue de la prod)\n")
    v2s_fc = {o["function"]["name"]: o for o in cats["v2s"]}

    def eq(chars):
        return chars * tot_permis * JPC * PIN
    taille_v2s = {n: len(json.dumps(o, ensure_ascii=False)) for n, o in v2s_fc.items()}
    pistes_cat = {
        "retirer comparer, trouver_commune, lister_valeurs": sum(taille_v2s[n] for n in jamais),
        "types décrits une fois (trouver_formation, lister_valeurs renvoient)":
            sum(len(v2s_fc[n]["function"]["parameters"]["properties"]["types"]["description"]) - renvoi
                for n in ("trouver_formation", "lister_valeurs")),
        "types décrits une fois, lister_valeurs retiré": len(
            v2s_fc["trouver_formation"]["function"]["parameters"]["properties"]["types"]["description"]) - renvoi,
        "chercher_masters fusionné dans chercher_formations (supposé)": taille_v2s["chercher_masters"] - garde,
        "paramètre theme de chercher_connaissance retiré": len(json.dumps(th, ensure_ascii=False)),
        "mettre_a_jour_profil retiré (profil par le code, B120)": taille_v2s["mettre_a_jour_profil"],
        "catalogue entier (référence)": c_tot,
    }
    for k, c in pistes_cat.items():
        p(f"  {k:72s} {c:6d} car. {c * JPC:6.0f} jetons/appel {eq(c):7.3f} USD ({eq(c) / total_usd:5.1%})")

    # ---- 2. Par outil : appels, erreurs, vides, tailles, coût induit
    p("\n## 2. Par outil : appels, erreurs, vides, taille rendue, coût d'entrée induit\n")
    p("Vide : 0 formation (chercher_*), 0 candidat (trouver_formation), « aucune section » (chercher_connaissance), "
      "métier non résolu ou non relié (metiers), aucune suite ou chaîne non reliée (suites). Taille : texte rendu au "
      "modèle. Induit : taille x appels finis qui suivent dans le tour x prix d'entrée.")
    p(f"{'outil':22s} {'appels':>6s} {'refusés':>7s} {'erreur':>9s} {'vide':>9s} {'car. méd':>8s} {'p90':>7s} "
      f"{'jet. méd':>8s} {'p90':>6s} {'suiv. méd':>9s} {'induit $':>8s} {'part':>6s}")
    par_nom = defaultdict(list)
    for t in ok:
        for o in t["outils"]:
            par_nom[o["nom"]].append(o)
    induit_tot = 0.0
    lignes_tab = []
    for n, L in sorted(par_nom.items(), key=lambda x: -len(x[1])):
        ex = [o for o in L if o.get("execute", True)]
        err = [o for o in ex if o.get("erreur")]
        vid = [o for o in ex if o["_vide"]]
        tl = [taille(o) for o in ex]
        ind = sum(taille(o) * JPC * (o["_suivants"] or 0) * PIN for o in L)
        induit_tot += ind
        sv = [o["_suivants"] for o in L if o["_suivants"] is not None]
        lignes_tab.append((n, ind))
        p(f"{n:22s} {len(L):6d} {len(L) - len(ex):7d} {len(err):3d} ({len(err) / max(len(ex), 1):3.0%}) "
          f"{len(vid):3d} ({len(vid) / max(len(ex) - len(err), 1):3.0%}) {med(tl):8.0f} {q(tl, .9):7.0f} "
          f"{med(tl) * JPC:8.0f} {q(tl, .9) * JPC:6.0f} {med(sv):9.0f} {ind:8.3f} {ind / total_usd:6.1%}")
    args_ind = sum(len(json.dumps(o.get("arguments") or {}, ensure_ascii=False)) * JPC * (o["_suivants"] or 0) * PIN
                   for t in ok for o in t["outils"])
    p(f"\nTotal induit par les sorties d'outils : {induit_tot:.3f} USD ({induit_tot / total_usd:.1%} du coût total) ; "
      f"par leurs arguments : {args_ind:.3f} USD.")
    # Contrôle d'instrument : sur les tours dont TOUS les appels ont la liste d'outils (un appel sans elle retire ~5 000
    # jetons du préfixe, ce qui fausserait la soustraction), la croissance de l'entrée au-delà du 1er appel doit
    # contenir les sorties d'outils induites.
    pleins = [t for t in ok if all(a["permis"] for a in t["appels"])]
    croissance = sum(a["entree"] - t["appels"][0]["entree"] for t in pleins for a in t["appels"])
    ind_pleins = sum(taille(o) * JPC * (o["_suivants"] or 0) for t in pleins for o in t["outils"])
    p(f"Contrôle : sur les {len(pleins)} tours dont tous les appels portent la liste d'outils, l'entrée croît de "
      f"{croissance} jetons au-delà du 1er appel ; les sorties d'outils induites en estiment {ind_pleins:.0f} "
      f"({ind_pleins / croissance:.0%}) : {'cohérent' if ind_pleins <= croissance else 'INCOHÉRENT'} (le reste : textes "
      "du modèle, arguments, message de réécriture). Sur les 165 tours, la soustraction n'est pas valable : 30 appels "
      "partent sans la liste (phase0, section 11).")
    p(f"Ne sont pas des appels du modèle : {sum(1 for t in ok for o in t['outils'] if o.get('par_le_code'))} lectures "
      "`lire_fiche` faites par le code (lecture d'office M5), comptées dans la ligne lire_fiche.")
    p(f"`ids_rendus` vide n'est pas un résultat vide : metiers {sum(1 for o in par_nom['metiers'] if o.get('execute', True) and not o.get('ids_rendus'))} "
      f"sur {sum(1 for o in par_nom['metiers'] if o.get('execute', True))}, suites "
      f"{sum(1 for o in par_nom['suites'] if o.get('execute', True) and not o.get('ids_rendus'))} sur "
      f"{sum(1 for o in par_nom['suites'] if o.get('execute', True))}, chercher_connaissance "
      f"{sum(1 for o in par_nom['chercher_connaissance'] if o.get('execute', True) and not o.get('ids_rendus'))} sur "
      f"{sum(1 for o in par_nom['chercher_connaissance'] if o.get('execute', True))} n'en rendent pas, même pleins. Les "
      "« 70 recherches vides » de phase0 (section 10) les comptaient : ce fichier les remplace par la définition par outil.")

    p("\n### 2.1 Erreurs, regroupées par motif\n")
    for n, L in par_nom.items():
        err = Counter(motif_erreur(o) for o in L if o.get("execute", True) and o.get("erreur"))
        for m, c in err.most_common():
            p(f"{n:22s} {c:3d}  {m}")
    p("\n### 2.2 Vides, regroupés par motif\n")
    for n, L in par_nom.items():
        for m, c in Counter(o["_vide"] for o in L if o["_vide"]).most_common():
            p(f"{n:22s} {c:3d}  {m}")
    refus = Counter(o["nom"] for t in ok for o in t["outils"] if not o.get("execute", True))
    p(f"\nAppels refusés au plafond des 6 recherches (MESSAGE_PLAFOND) : {sum(refus.values())} {refus.most_common()}")

    # ---- 2.3 Taille selon le paramètre
    p("\n### 2.3 Taille rendue selon les paramètres\n")
    lf = [o for o in par_nom["lire_fiche"] if o.get("execute", True) and not o.get("erreur")]
    for det in (False, True):
        x = [(taille(o), len(o.get("ids_rendus") or []) or 1) for o in lf if bool(o["_args"].get("detail")) == det]
        par_fiche = [c / n for c, n in x]
        ind = sum(taille(o) * JPC * (o["_suivants"] or 0) * PIN for o in lf if bool(o["_args"].get("detail")) == det)
        p(f"lire_fiche detail={det!s:5s} : {len(x)} appels, {med([n for _, n in x]):.0f} fiche(s) par appel en médiane, "
          f"{med(par_fiche):.0f} caractères par fiche (p90 {q(par_fiche, .9):.0f}) ; induit {ind:.3f} USD")
    cf = [o for o in par_nom["chercher_formations"] if o.get("execute", True) and not o.get("erreur") and not o["_vide"]]
    lignes_res = [len([x for x in (o.get("texte") or "").splitlines() if x.startswith("- [")]) for o in cf]
    car_ligne = [len(x) for o in cf for x in (o.get("texte") or "").splitlines() if x.startswith("- [")]
    p(f"chercher_formations non vide : {len(cf)} appels, {med(lignes_res):.0f} formations listées en médiane (p90 "
      f"{q(lignes_res, .9):.0f}), {med(car_ligne):.0f} caractères par ligne de formation (p90 {q(car_ligne, .9):.0f}) ; "
      f"limite demandée : {Counter(o['_args'].get('limite', 20) for o in cf).most_common(5)}")
    cc = [o for o in par_nom["chercher_connaissance"] if o.get("execute", True) and not o.get("erreur")]
    p(f"chercher_connaissance : {Counter(len((o.get('meta') or {}).get('sections') or []) for o in cc).most_common()} "
      f"(sections rendues : nombre d'appels)")

    # ---- 3. Chevauchements et séquences
    p("\n## 3. Chevauchements et séquences d'outils\n")
    bi, co, trans = Counter(), Counter(), Counter()
    for t in ok:
        seq = [o["nom"] for o in t["outils"] if o["nom"] != PROFIL and not o.get("par_le_code")]
        bi.update(zip(seq, seq[1:]))
        groupes = [(k, a["indices"]) for k, a in enumerate(t["appels"]) if a.get("indices")]
        for k, idx in groupes:
            noms = sorted({t["outils"][i]["nom"] for i in idx} - {PROFIL})
            co.update((a, b) for x, a in enumerate(noms) for b in noms[x + 1:])
        for (k, i1), (k2, i2) in zip(groupes, groupes[1:]):
            for a in sorted({t["outils"][i]["nom"] for i in i1} - {PROFIL}):
                for b in sorted({t["outils"][i]["nom"] for i in i2} - {PROFIL}):
                    trans[(a, b)] += 1
    p("Bigrammes dans l'ordre d'exécution du tour (profil exclu), les 15 plus fréquents :")
    for (a, b), c in bi.most_common(15):
        p(f"  {c:3d}  {a} -> {b}")
    p("Outils demandés ENSEMBLE dans un même appel (paires, profil exclu), les 10 plus fréquentes :")
    for (a, b), c in co.most_common(10):
        p(f"  {c:3d}  {a} + {b}")
    p("D'un appel de recherche au suivant (outil de l'appel k -> outil de l'appel k+1), les 12 plus fréquents :")
    for (a, b), c in trans.most_common(12):
        p(f"  {c:3d}  {a} -> {b}")

    def tours_avec(*noms):
        return [t for t in ok if all(any(o["nom"] == n for o in t["outils"]) for n in noms)]
    p("\nRecouvrements de fonction, tours qui emploient les deux :")
    for a, b in (("trouver_formation", "chercher_formations"), ("chercher_formations", "chercher_masters"),
                 ("metiers", "suites"), ("metiers", "chercher_connaissance"), ("suites", "chercher_connaissance"),
                 ("lire_fiche", "comparer")):
        p(f"  {a} et {b} : {len(tours_avec(a, b))} tours")
    multi = sum(1 for o in par_nom["lire_fiche"] if len(o["_args"].get("ids") or []) >= 2)
    p(f"Lectures de 2 fiches ou plus par lire_fiche (ce que fait comparer) : {multi} ; comparer : {len(par_nom['comparer'])}.")
    sante_reg = [t for t in ok if any(o["nom"] == "metiers" and "profession réglementée" in (o.get("texte") or "")
                                      for o in t["outils"])]
    chaine = [t for t in sante_reg if any(o["nom"] == "suites" and str(o["_args"].get("mention", "")).upper() in ("PASS", "LAS")
                                          for o in t["outils"])]
    p(f"Santé : {len(sante_reg)} tours où metiers rend une profession réglementée (chaîne PASS/LAS dans sa sortie) ; "
      f"{len(chaine)} d'entre eux appellent AUSSI suites « PASS » ou « LAS », qui rend la chaîne PASS/LAS.")
    relues = relues_tours = 0
    u_relues = 0.0
    for t in ok:
        deja, d = set(), 0
        for o in t["outils"]:
            if o["nom"] != "lire_fiche" or not o.get("execute", True) or o.get("erreur"):
                continue
            ids = [str(i) for i in o.get("ids_rendus") or []]
            r = [i for i in ids if i in deja]
            if r:
                d += len(r)
                u_relues += taille(o) * len(r) / len(ids) * JPC * (o["_suivants"] or 0) * PIN
            deja |= set(ids)
        relues += d
        relues_tours += d > 0
    p(f"Fiches relues par lire_fiche dans un même tour (déjà lues par un lire_fiche précédent, souvent l'essentiel puis "
      f"le détail) : {relues} lectures dans {relues_tours} tours ; induit {u_relues:.3f} USD (au prorata).")

    # ---- 4. Choix d'outil dans la capture
    p("\n## 4. Le « choix d'outil » dans le raisonnement (capture du 29/10, étiquette O)\n")
    import lire_capture as lc
    ap = lc.appels()
    ech = json.load(open(os.path.join(CAPTURE, "echantillon.json")))
    etq = json.load(open(os.path.join(CAPTURE, "etiquettes.json")))
    paras = []
    for typ in ("recherche", "redaction", "reecriture"):
        for (k, j), e in zip(ech[typ], etq[typ].split()):
            if e == "O":
                x = [s for s in re.split(r"\n\s*\n", ap[k]["texte"]) if s.strip()][j]
                paras.append((typ, ap[k]["tour"], (k, j), x.strip()))
    rech = [x for x in paras if x[0] == "recherche"]
    p(f"Paragraphes étiquetés O : {len(rech)} sur 150 dans les appels de recherche ({len({x[2] for x in rech})} "
      f"distincts : le tirage est avec remise, pondéré par la longueur) ; {len(paras) - len(rech)} dans les rédactions et "
      f"réécritures. Colonne « tirages » : nombre de tirages O qui portent le motif ; « part des O » : sur les {len(rech)} tirages O ; la borne en secondes plus bas rapporte ce nombre aux 150 tirages des recherches (comme la part de 52 % du RAPPORT).")
    noms = ["chercher_formations", "chercher_masters", "trouver_formation", "lire_fiche", "comparer", "suites", "metiers",
            "chercher_connaissance", "mettre_a_jour_profil", "lister_valeurs", "trouver_commune"]
    themes = Counter(o["_args"].get("theme") for t in ok for o in t["outils"] if o["nom"] == "chercher_connaissance")
    p(f"Thèmes passés à chercher_connaissance sur les 165 tours : {themes.most_common()} (T0 : {themes['T0']}).")
    p("Outils nommés dans les paragraphes O : " + ", ".join(
        f"{n} {sum(1 for x in rech if n in x[3])}" for n in sorted(noms, key=lambda n: -sum(1 for x in rech if n in x[3]))))
    motifs = {
        "thème de chercher_connaissance (T1..T9)": r"\btheme\b|\bthème\b|\bT[0-9]\b",
        "nom de filière, intitulé, nom exact": r"\bfilieres\b|fili[eè]res? names?|noms? (exacts? |de fili[eè]re)|exact names?"
                                               r"|intitule_contient|filière name",
        "lire la fiche ou non, detail": r"lire_fiche|\bread (the |both |a |more |all )?\w* ?fiche|lire les fiches|\bdetail\b",
        "rayon, distance": r"\brayon|\bkm\b|radius|\bwiden\b|élargir",
        "budget de recherches, efficacité": r"limited searches|nombre limité|limit(é|ed) (de |number of )?(recherches|searches|calls)|budget for calls|efficient|save rounds|beaucoup d'appels",
        "plan d'appels, parallèle": r"parall[eè]l|together|ensemble|\bblock\b|independent|\bPlan\b",
        "champs du profil": r"mettre_a_jour_profil|\binterets\b|zone_visee|profil|profile",
        "champ de tri": r"\btri\b|\bsort\b",
        "quel outil rend quoi (comparaison d'outils)": r"\bor\b (lire_fiche|comparer|suites|chercher_connaissance)|ou (lire_fiche|comparer|suites)|instead of|à la place|in addition to",
    }
    hesite = r"\bHmm\b|\bActually\b|\bEn fait\b|\bmaybe\b|\bpeut-être\b|\bOr\b|\bOu\b|\bwait\b"
    p(f"{'motif':48s} {'tirages':>7s} {'part des O':>10s}")
    for m, rx in motifs.items():
        c = sum(1 for x in rech if re.search(rx, x[3], re.I))
        p(f"{m:48s} {c:7d} {c / len(rech):10.0%}")
    c = sum(1 for x in rech if re.search(hesite, x[3]))
    p(f"{'marque d’hésitation (Hmm, Actually, maybe, Or...)':48s} {c:7d} {c / len(rech):10.0%}")
    # Borne en secondes : le tirage est pondéré par la longueur, donc la part des tirages estime la part du texte de
    # raisonnement des recherches ; appliquée au temps de raisonnement des appels de recherche des 165 tours (durée x
    # raisonnement / sortie), c'est une BORNE HAUTE du temps qu'un outil plus clair pourrait retirer sur ce motif (un
    # paragraphe qui nomme un motif ne parle pas que de lui).
    s_rech = sum(a["s"] * a["raisonnement"] / max(a["sortie"], 1) for t in ok for a, r in zip(t["appels"], t["roles"])
                 if "RECHERCHE" in r)
    j_rech = sum(a["raisonnement"] for t in ok for a, r in zip(t["appels"], t["roles"]) if "RECHERCHE" in r)
    p(f"Raisonnement des appels de recherche, 165 tours : {s_rech:.0f} s ({s_rech / total_s:.1%} du temps), {j_rech} "
      f"jetons ({j_rech * POUT:.3f} USD). Borne haute par motif = part des 150 tirages x ce total (IC 95 % de Wilson) :")
    lo, hi = lc.wilson(len(rech), 150)
    p(f"  {'tout le choix d’outil (étiquette O)':44s} {len(rech):3d}/150 : {len(rech) / 150 * s_rech:4.0f} s ({lo * s_rech:.0f} "
      f"à {hi * s_rech:.0f}), {len(rech) / 150 * j_rech * POUT:.3f} USD")
    for m in ("thème de chercher_connaissance (T1..T9)", "lire la fiche ou non, detail", "champs du profil",
              "rayon, distance", "nom de filière, intitulé, nom exact", "budget de recherches, efficacité"):
        c = sum(1 for x in rech if re.search(motifs[m], x[3], re.I))
        lo, hi = lc.wilson(c, 150)
        p(f"  {m:44s} {c:3d}/150 : {c / 150 * s_rech:4.0f} s ({lo * s_rech:.0f} à {hi * s_rech:.0f}), "
          f"{c / 150 * j_rech * POUT:.3f} USD")
    p("  (les motifs se recouvrent : un paragraphe peut en porter plusieurs ; ne pas les additionner)")
    p("Cinq extraits (premier tirage distinct qui porte le motif, 240 caractères) :")
    pris = set()
    for m in ("thème de chercher_connaissance (T1..T9)", "nom de filière, intitulé, nom exact", "rayon, distance",
              "lire la fiche ou non, detail", "budget de recherches, efficacité"):
        x = next(x for x in rech if re.search(motifs[m], x[3], re.I) and x[2] not in pris)
        pris.add(x[2])
        s = re.search(motifs[m], x[3], re.I).start()
        debut = max(0, s - 80)
        p(f"  [{m}] {x[1]} : « {'...' if debut else ''}{re.sub('[\u2013\u2014]', '-', x[3].replace(chr(10), ' '))[debut:debut + 240]} »")

    # ---- 5. Arguments qui mènent à une erreur ou à un vide
    p("\n## 5. Arguments qui mènent à une erreur ou à un vide\n")
    fil_err = [(t, o) for t in ok for o in t["outils"] if o["nom"] == "chercher_formations" and o.get("erreur")
               and "filiere" in (o.get("texte") or "")]
    noms_err = Counter(f for _, o in fil_err for f in o["_args"].get("filieres") or [])
    p(f"Filière inexacte (chercher_formations) : {len(fil_err)} erreurs ; noms fautifs : {noms_err.most_common()}")
    reprise = utile = 0
    for t, o in fil_err:
        prop = re.findall(r"'([^']+)'", (o.get("texte") or "").split("valeurs proches", 1)[-1])
        bons = [f for f in (o["_args"].get("filieres") or []) if f in prop]
        apres = [x for x in t["outils"] if x["nom"] == "chercher_formations" and x["_k"] is not None and o["_k"] is not None
                 and x["_k"] > o["_k"]]
        pris = [x for x in apres if set(x["_args"].get("filieres") or []) & set(prop)]
        reprise += bool(pris)
        utile += any(not x.get("erreur") and not x["_vide"] for x in pris)
    p(f"  l'appel suivant reprend un nom des « valeurs proches » rendues : {reprise} sur {len(fil_err)} (dont {utile} "
      "avec résultat) ; les autres changent de voie (intitulé, types) ou abandonnent.")
    p("  suggestions sans rapport, lues dans les erreurs (difflib sur la chaîne entière) : Orthophonie -> Philosophie, "
      "Graphisme ; Maïeutique -> Mécanique, Mathématiques ; Kinésithérapie -> Histoire / Géographie ; "
      "Masso-kinésithérapie -> [] (texte des erreurs, section 2.1 ci-dessus).")
    sans_pass = sum(1 for _, o in fil_err if any(re.search(r"ma[iï]eut|kin[eé]|sage", f, re.I) for f in o["_args"].get("filieres") or []))
    avec_note = sum(1 for t in ok for o in t["outils"] if o["_vide"] == "0 formation (note PASS/LAS rendue)")
    p(f"  filière d'une voie santé SANS entrée post-bac (maïeutique, kiné) : {sans_pass} erreurs sans la note PASS/LAS, alors "
      f"que la même demande par `intitule_contient` reçoit la note ({avec_note} fois).")
    hom = [o for t in ok for o in t["outils"] if o.get("erreur") and "homonyme" in (o.get("texte") or "")]
    p(f"Commune homonyme sans département : {len(hom)} "
      f"({Counter(re.search(r"commune '(.+?)' homonyme", o['texte']).group(1) for o in hom).most_common()} ; la commune "
      "voisine de la même recherche, Villetaneuse, est en Seine-Saint-Denis comme Montreuil (93)).")
    pres = Counter((o["nom"], k) for t in ok for o in t["outils"] if isinstance(o.get("arguments"), dict)
                   for k, v in o["arguments"].items() if isinstance(v, str) and v.startswith("{"))
    obj = sum(1 for t in ok for o in t["outils"] if isinstance(o.get("arguments"), dict)
              and any(isinstance(v, dict) for v in o["arguments"].values()))
    p(f"Objets imbriqués envoyés en chaîne JSON : {sum(pres.values())} {pres.most_common()} ; en objet : {obj}. Tous "
      "décodés par `_objets_decodes` : 0 erreur de ce fait.")
    vides_cf = [o for t in ok for o in t["outils"] if o["nom"] in ("chercher_formations", "chercher_masters") and o["_vide"]]
    intit = [o["_args"].get("intitule_contient") or o["_args"].get("mention_contient") for o in vides_cf
             if o["_args"].get("intitule_contient") or o["_args"].get("mention_contient")]
    p(f"Recherches de formations à 0 résultat : {len(vides_cf)} ; dont par intitulé ou mention : {len(intit)} {Counter(intit).most_common()}")
    nfil = Counter(len([k for k in o["_args"] if k not in ("session", "limite", "tri")]) for o in vides_cf)
    p(f"  nombre de filtres de ces recherches vides : {sorted(nfil.items())} ; avec apprentissage=true : "
      f"{sum(1 for o in vides_cf if o['_args'].get('apprentissage'))}")
    # relances où seul le rayon change
    rayon = 0
    for t in ok:
        cf_t = [o for o in t["outils"] if o["nom"] in ("chercher_formations", "chercher_masters") and o["_k"] is not None]
        for a, b in zip(cf_t, cf_t[1:]):
            ra, rb = (a["_args"].get("pres_de") or {}), (b["_args"].get("pres_de") or {})
            if (isinstance(ra, dict) and isinstance(rb, dict) and ra and rb and ra.get("rayon_km") != rb.get("rayon_km")
                    and {k: v for k, v in a["_args"].items() if k not in ("pres_de", "limite")}
                    == {k: v for k, v in b["_args"].items() if k not in ("pres_de", "limite")}):
                rayon += 1
    p(f"Relances d'une même recherche où seul le rayon change : {rayon}.")
    mv = Counter(o["_vide"] for t in ok for o in t["outils"] if o["nom"] == "metiers" and o["_vide"])
    p(f"metiers non résolus : {sum(mv.values())} {mv.most_common()} ; arguments : "
      f"{Counter(o['_args'].get('metier') for t in ok for o in t['outils'] if o['nom'] == 'metiers' and o['_vide']).most_common()}")
    ck = [o for t in ok for o in t["outils"] if o["nom"] == "chercher_connaissance" and o["_vide"]]
    p(f"chercher_connaissance sans section : {len(ck)} (avec thème : {sum(1 for o in ck if o['_args'].get('theme'))}) ; la "
      "réponse dit « tous thèmes confondus » : le thème n'en est pas la cause, ce sont des sujets absents du corpus "
      "(IFSI, ergothérapie, cursus de médecine, différences BTS SIO / CIEL...).")
    p("Dauphine (« Paris » pour l'université Dauphine) : absent des 165 tours (aucun argument ne nomme Dauphine). Mesuré "
      "ailleurs : docs/couverture/p2/mesures/b240_appels_reels.json, 2 des 171 appels réels de trouver_formation avec "
      "commune portent le signal des campus à l'étranger ; corrigé par B240, en prod depuis la v2s.")

    # ---- 6. Ce que les outils pourraient faire d'office : gains mesurés
    p("\n## 6. Ce que les outils pourraient faire d'office : gain mesuré sur les traces\n")
    # 6.1 relances après une erreur ou un vide
    def rate(o):
        return o.get("execute", True) and (o.get("erreur") or o["_vide"])

    def famille(o):
        m = motif_erreur(o) if o.get("erreur") else o["_vide"]
        if m.startswith("filière") or m.startswith("commune"):
            return "filière ou commune refusée"
        if m.startswith("0 formation") or m == "0 candidat":
            return "recherche de formations à 0"
        return o["nom"] + " non résolu"
    rel_tot = 0
    seul = defaultdict(lambda: [0, 0.0, 0.0, 0])      # famille -> appels, s, USD, raisonnement
    mixte = Counter()
    for t in ok:
        groupes = [(k, a["indices"]) for k, a in enumerate(t["appels"]) if a.get("indices")]
        for (k, i1), (k2, i2) in zip(groupes, groupes[1:]):
            rates = [t["outils"][i] for i in i1 if rate(t["outils"][i])]
            if not rates:
                continue
            suivants = [t["outils"][i] for i in i2 if t["outils"][i]["nom"] != PROFIL]
            rel = [o for o in suivants if o["nom"] in {r["nom"] for r in rates}]
            if not rel:
                continue
            rel_tot += 1
            fam = sorted({famille(r) for r in rates if r["nom"] in {o["nom"] for o in rel}})
            if len(rel) == len(suivants):
                a = t["appels"][k2]
                g = seul[" + ".join(fam)]
                g[0] += 1
                g[1] += a["s"]
                g[2] += cout_appel(a)
                g[3] += a["raisonnement"]
            else:
                mixte[" + ".join(fam)] += 1
    n_seul = sum(g[0] for g in seul.values())
    s_seul = sum(g[1] for g in seul.values())
    u_seul = sum(g[2] for g in seul.values())
    p(f"6.1 Appels qui relancent le même outil après son erreur ou son vide : {rel_tot} ; dont appels qui ne font QUE ces "
      f"relances (évitables si l'outil résolvait lui-même) : {n_seul}, {s_seul:.0f} s ({s_seul / total_s:.1%} du temps), "
      f"{u_seul:.3f} USD ({u_seul / total_usd:.1%}). Par cause :")
    for f, g in sorted(seul.items(), key=lambda x: -x[1][2]):
        p(f"    {f:52s} {g[0]:3d} appels, {g[1]:5.0f} s, {g[2]:.3f} USD, {g[3]} jetons de raisonnement")
    p(f"    relances mêlées à d'autres outils (l'appel resterait) : {sum(mixte.values())} {mixte.most_common()}")

    # 6.2 lecture d'office des premiers résultats
    p("\n6.2 Lecture d'office (essentiel) des k premiers résultats d'une recherche, rendue avec la recherche :")
    lf_ok = [o for o in par_nom["lire_fiche"] if o.get("execute", True) and not o.get("erreur") and not o.get("par_le_code")]
    car = {d: med([taille(o) / max(len(o.get("ids_rendus") or []), 1) for o in lf_ok if bool(o["_args"].get("detail")) == d])
           for d in (False, True)}
    seules = [(t, k) for t in ok for k, a in enumerate(t["appels"]) if a.get("indices")
              and t["roles"][k].startswith("RECHERCHE")
              and {t["outils"][i]["nom"] for i in a["indices"]} <= set(LECTURES) | {PROFIL}
              and {t["outils"][i]["nom"] for i in a["indices"]} & set(LECTURES)]
    avec_detail = sum(1 for t, k in seules if any(t["outils"][i]["_args"].get("detail") for i in t["appels"][k]["indices"]))
    p(f"    appels de recherche qui ne font que lire (lire_fiche, comparer, profil) : {len(seules)}, dont {avec_detail} "
      f"avec detail=true. Taille d'une fiche, médiane : essentiel {car[False]:.0f} caractères, détail {car[True]:.0f}.")

    def office(sources, kk, detail):
        evites, s_ev, u_ev, sortie_ev, ajout = 0, 0.0, 0.0, 0.0, 0.0
        for t in ok:
            tetes = [(o["_k"], o["_suivants"], [str(i) for i in (o.get("ids_rendus") or [])[:kk]])
                     for o in t["outils"] if o["nom"] in sources and o["_k"] is not None and not o.get("erreur")]
            for tt, k in seules:
                if tt is not t:
                    continue
                outs = [t["outils"][i] for i in t["appels"][k]["indices"]]
                if not detail and any(o["_args"].get("detail") for o in outs if o["nom"] == "lire_fiche"):
                    continue
                lus = [str(i) for o in outs if o["nom"] in LECTURES
                       for i in (o["_args"].get("ids") or ([o["_args"]["id"]] if o["_args"].get("id") else []))]
                dispo = {i for k0, _, tete in tetes if k0 < k for i in tete}
                if lus and set(lus) <= dispo:
                    a = t["appels"][k]
                    evites += 1
                    s_ev += a["s"]
                    u_ev += cout_appel(a)
                    sortie_ev += sum(taille(o) * JPC * (o["_suivants"] or 0) * PIN for o in outs if o["nom"] in LECTURES)
            ajout += sum(len(tete) * car[detail] * JPC * (suiv or 0) * PIN for _, suiv, tete in tetes)
        net = u_ev + sortie_ev - ajout
        return (f"{evites} appels évités, {s_ev:.0f} s ({s_ev / total_s:.1%}), {u_ev:.3f} USD d'appels + {sortie_ev:.3f} "
                f"USD de lectures qui ne sont plus renvoyées ; ajouté {ajout:.3f} USD ; solde {net:+.3f} USD "
                f"({net / total_usd:+.1%})")
    for kk in (1, 3, 5):
        p(f"    recherches et trouver_formation, k={kk}, essentiel : {office(CHERCHE_IDS, kk, False)}")
    p(f"    recherches et trouver_formation, k=3, détail : {office(CHERCHE_IDS, 3, True)}")
    p(f"    trouver_formation seul, k=1, essentiel : {office(('trouver_formation',), 1, False)}")
    p(f"    trouver_formation seul, k=1, détail : {office(('trouver_formation',), 1, True)}")
    p("    (Borne : un appel évité raccourcit aussi les appels suivants, non compté ; une fiche lue d'office et jamais "
      "regardée est comptée en coût ajouté, à la taille médiane d'une fiche.)")

    # 6.3 sorties : ce qui n'est jamais cité
    p("\n6.3 Sorties renvoyées mais jamais citées :")
    ext_tot = ext_cite = 0
    u_non = u_34 = 0.0
    par_rang, rendus_rang = Counter(), Counter()
    for t in ok:
        cites = set((t["trace"].get("citations") or []))
        for o in t["outils"]:
            if o["nom"] != "chercher_connaissance" or not o.get("execute", True) or o.get("erreur"):
                continue
            secs = (o.get("meta") or {}).get("sections") or []
            if not secs:
                continue
            nc = sum(1 for s in secs if s not in cites)
            ext_tot += len(secs)
            ext_cite += len(secs) - nc
            u_non += taille(o) * nc / len(secs) * JPC * (o["_suivants"] or 0) * PIN
            u_34 += taille(o) * max(0, len(secs) - 2) / len(secs) * JPC * (o["_suivants"] or 0) * PIN
            for r, s in enumerate(secs):
                rendus_rang[r + 1] += 1
                par_rang[r + 1] += s in cites
    p(f"    chercher_connaissance : {ext_tot} extraits rendus, {ext_cite} cités dans la réponse finale "
      f"({ext_cite / max(ext_tot, 1):.0%}) ; les extraits jamais cités coûtent {u_non:.3f} USD induits "
      f"({u_non / total_usd:.1%}) (au prorata de la taille de la sortie).")
    p("      extraits cités par rang : " + ", ".join(f"rang {r} {par_rang[r]}/{rendus_rang[r]}" for r in sorted(rendus_rang))
      + f" ; les rangs 3 et 4 coûtent {u_34:.3f} USD induits ({u_34 / total_usd:.1%}).")
    rangs_cites, lignes_11 = Counter(), 0.0
    for t in ok:
        cites = {str(s.get("titre")) for s in (t["ligne"].get("sources") or [])} | set(t["trace"].get("designees") or [])
        lus_apres = set()
        for o in t["outils"]:
            if o["nom"] in LECTURES:
                lus_apres |= {str(i) for i in (o.get("ids_rendus") or [])}
        for o in t["outils"]:
            if o["nom"] != "chercher_formations" or o["_vide"] or o.get("erreur") or not o.get("execute", True):
                continue
            ids = [str(i) for i in o.get("ids_rendus") or []]
            for r, i in enumerate(ids):
                if i in cites or i in lus_apres:
                    rangs_cites["1-5" if r < 5 else "6-10" if r < 10 else "11+"] += 1
            lig = [x for x in (o.get("texte") or "").splitlines() if x.startswith("- [")]
            lignes_11 += sum(len(x) for x in lig[10:]) * JPC * (o["_suivants"] or 0) * PIN
    p(f"    chercher_formations : formations listées puis lues ou citées, par rang dans la liste : "
      f"{dict(rangs_cites)} ; les lignes au-delà du 10e rang coûtent {lignes_11:.3f} USD induits ({lignes_11 / total_usd:.1%}).")
    det = [o for o in lf_ok if o["_args"].get("detail")]
    u_det = sum(max(0.0, taille(o) - len(o.get("ids_rendus") or [1]) * car[False]) * JPC * (o["_suivants"] or 0) * PIN
                for o in det)
    p(f"    lire_fiche detail=true : {len(det)} appels ; ce que le détail ajoute à l'essentiel (taille - fiches x "
      f"{car[False]:.0f} car.) coûte {u_det:.3f} USD induits ({u_det / total_usd:.1%}) : borne haute d'un détail ciblé "
      "(champs demandés seulement). Quels champs du détail servent : non mesuré (`valeurs_designees` liste les valeurs "
      "désignables, pas les valeurs citées).")
    mt = [o for o in par_nom["metiers"] if o.get("execute", True) and not o.get("erreur")]
    p(f"    metiers : {len(mt)} sorties, {med([taille(o) for o in mt]):.0f} caractères en médiane, p90 "
      f"{q([taille(o) for o in mt], .9):.0f} ; induit {sum(taille(o) * JPC * (o['_suivants'] or 0) * PIN for o in mt):.3f} USD.")

    # 6.4 Définitions répétées d'un appel à l'autre dans le même tour
    p("\n6.4 Définitions des notions (« Définition : ... Ne dit pas : ... ») dans les sorties :")
    rx_def = re.compile(r"Définition : .*?(?=$|\n)")
    tot_def = tot_txt = 0
    u_rep = u_def = 0.0
    n_rep = 0
    for t in ok:
        vues = set()
        for o in t["outils"]:
            if not o.get("execute", True):
                continue
            txt = o.get("texte") or ""
            tot_txt += len(txt)
            defs = rx_def.findall(txt)
            tot_def += sum(map(len, defs))
            rep = [d for d in defs if d in vues]
            n_rep += len(rep)
            u_rep += sum(map(len, rep)) * JPC * (o["_suivants"] or 0) * PIN
            u_def += sum(map(len, defs)) * JPC * (o["_suivants"] or 0) * PIN
            vues |= set(defs)
    p(f"    elles font {tot_def / tot_txt:.0%} des caractères rendus par tous les outils ({tot_def} sur {tot_txt}), "
      f"toutes dans lire_fiche (soit {tot_def / sum(taille(o) for o in lf_ok + [x for x in par_nom["lire_fiche"] if x.get("par_le_code")]):.0%} de ses caractères) ; induit total {u_def:.3f} USD ({u_def / total_usd:.1%}) ; {n_rep} définitions sont "
      f"rendues alors que le même texte a déjà été rendu plus tôt dans le tour : induit {u_rep:.3f} USD "
      f"({u_rep / total_usd:.1%}).")
    p("    Compteur de recherches restantes dans la sortie (P7 de la phase 0) : phase0, section 7, 16 raisonnements sur 235 "
      "évoquent le budget ; section 4 ci-dessus, 7 tirages O sur 78. Gain en secondes non séparable : supposé petit.")

    # ---- 7. Le temps et la taille de l'entrée
    p("\n## 7. Le temps dépend-il de la taille de l'entrée ?\n")
    xs, ys = [], []
    for t in ok:
        for c in t["ligne"].get("appels_cerveau") or []:
            if c.get("premier_octet_s") is not None and c.get("entree"):
                xs.append(float(c["entree"]))
                ys.append(float(c["premier_octet_s"]))
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    a0 = my - b * mx
    r2 = 1 - sum((y - a0 - b * x) ** 2 for x, y in zip(xs, ys)) / sum((y - my) ** 2 for y in ys)
    p(f"Délai au premier octet contre jetons d'entrée, {len(xs)} appels des jeux du 29/10 (seuls à porter "
      f"`premier_octet_s`) : {a0:.2f} s + {b * 1000:.3f} s par millier de jetons (R² {r2:.3f}), médiane {med(ys):.2f} s. "
      "Retirer de l'entrée ne gagne donc pas de temps mesurable ; le temps suit la sortie (phase0, section 11). Les "
      "pistes sur l'entrée sont des pistes de COÛT ; celles qui retirent des appels gagnent du temps.")

    open(os.path.join(ICI, "audit_outils.txt"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
