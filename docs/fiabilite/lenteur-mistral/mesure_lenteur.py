"""Ordre 2026-12-05-1100 (lot 2) : ce que coûte et ce que rapporte la bascule sur lenteur de Mistral, et ce que
donneraient des règles plus douces. Hors ligne, gratuit : lecture des journaux et traces archivés, aucun appel.

    python3 -I docs/fiabilite/lenteur-mistral/mesure_lenteur.py > docs/fiabilite/lenteur-mistral/mesure_lenteur_sortie.txt

Sources : `corpus.py` (tours servis sous le transport en flux de B685, prod et bancs, dédoublonnés) ; pour les appels
restés chez Mistral AVANT B685 (rien ne basculait), les bancs v2w du 15 au 24/11 (`results/multiversion/`) et les
témoins de prod du 24/11 (`results/demo/2026-11-24-cerveau-mistral-prod-temoins/`). Constantes du journal du 01/12 :
`results/capacite/2026-12-02-lecture-journal-01-12/analyse.py` (PR #380), sans rien y changer.

Tout ce qui porte sur « ce qui se serait passé » est une ESTIMATION, avec son hypothèse écrite à côté.
"""
import collections
import importlib.util
import json
import pathlib
import statistics as st
import sys

ICI = pathlib.Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(ICI))
import corpus  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "analyse", RACINE / "results/capacite/2026-12-02-lecture-journal-01-12/analyse.py")
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

ECHEANCE = 210.0                 # ORIENTIA_ECHEANCE_S en prod
CAR_PAR_JETON = 3.87             # flux_mistral : 1 548 = 20 jetons/s x 20 s x 3,87
FENETRE_S, FENETRE_REELLE_S = 20.0, 60.0
DEBIT_MIN_REEL = 10.0            # flux_mistral.DEBIT_MIN_REEL_JETONS_S
SEUIL_CAR = 1548                 # seuil de la fenêtre de temps actif (20 jetons par seconde)
SEUIL_DOUX_CAR = 774             # règle R1 : 10 jetons par seconde sur la même fenêtre (le niveau du plancher réel)
PS_E, PS_S = A.PRIX["glm-5.3"]   # Scaleway, USD par million de jetons
PM_E, PM_S = A.PRIX["zai-glm-5-3"]
PM_C = A.PRIX_CACHE["zai-glm-5-3"]
ISSUE = {"aucun": "réponse", "vide": "coupé, vide", "fiches": "coupé, fiches", None: "?"}


def q(v, p):
    return A.q(sorted(v), p) if v else None


def jetons_s(car, fenetre):
    return None if car is None else car / CAR_PAR_JETON / fenetre


def debuts(t, ap):
    """Seconde de début de chaque appel depuis le début du tour : filtre, puis appels bout à bout (le temps des outils
    et de la vérification, environ 1 s par tour, n'est pas réparti : le reste du délai est donc surestimé d'autant)."""
    x = ((t.get("latences_pipeline") or {}).get("filtre") or 0.0)
    out = []
    for a in ap:
        out.append(x)
        x += a["secondes"]
    return out


NUMEROS = {}  # request_id -> numéro de la question dans la séance du 01/12 (`analyse.lire()`), rempli par main()


def etiquette(x):
    """Nom d'un tour dans la sortie, sans identifiant de requête (le dépôt est public) : numéro de la question pour la
    séance du 01/12, sinon la date ou le banc."""
    rid = x["tour"].get("request_id")
    if rid in NUMEROS:
        return f"01/12 n°{NUMEROS[rid]}"
    nom = pathlib.Path(x["source"]).name
    if "controle-trace-2026-12-03" in x["source"]:
        return "03/12 contrôle"
    return f"{x['nature']} {nom}"


def motif_panne(a):
    if a.get("echec") == "FournisseurLent":
        return "lent"
    if a.get("echec") == "FournisseurMuet":
        return "muet, aucun octet" if a.get("premier_octet_s") is None else "muet en écrivant"
    return None


# ─────────────────────────── constantes du 01/12 ───────────────────────────

def constantes(T01):
    ab = [a for t in T01 for a in t["appels"] if a["fournisseur"] == "mistral" and not a.get("echec") and a.get("sortie")]
    red = sorted(a["sortie"] for a in ab if a.get("fin") == "stop")
    rec = sorted(a["sortie"] for a in ab if a.get("fin") == "tool_calls")
    deb = [a["sortie"] / (a["secondes"] - a["premier_octet_s"]) for a in ab
           if a.get("premier_octet_s") is not None and a["secondes"] - a["premier_octet_s"] > 1]
    par_tour = sorted(sum(a.get("sortie") or 0 for a in t["appels"]) for t in T01
                      if t["secours"] == "aucun" and t["appels"] and all(a["fournisseur"] == "mistral" and not a.get("echec")
                                                                          for a in t["appels"]))
    return dict(red=red, rec=rec, debit=st.median(deb), octet=st.median([a["premier_octet_s"] for a in ab
                                                                          if a.get("premier_octet_s") is not None]),
                par_tour=par_tour)


def part_sous(v, borne):
    return sum(x <= borne for x in v) / len(v) if v else None


# ─────────────────────────── 1. inventaire ───────────────────────────

def inventaire(C):
    print("## 1. Combien de questions passent par le secours, et pourquoi\n")
    print("Tours servis sous le transport en flux de B685, dédoublonnés (`corpus.py`). Motif = la première panne de "
          "Mistral du tour ; « panne franche » = refus HTTP ou réseau.\n")
    print("source | nature | tours | par le secours | muet, aucun octet | muet en écrivant | lent | panne franche | "
          "échéance chez Mistral sans bascule")
    tot = collections.Counter()
    for (src, nat), xs in sorted(collections.defaultdict(list, {k: v for k, v in _par_source(C).items()}).items()):
        c = collections.Counter()
        for x in xs:
            ap = x["appels"]
            m = next((motif_panne(a) for a in ap if motif_panne(a)), None)
            franche = any(a["fournisseur"] == "mistral" and a.get("echec") and not motif_panne(a)
                          and a["echec"] != "ReadTimeout" for a in ap)
            c["tours"] += 1
            if any(a["fournisseur"] == "scaleway" for a in ap):
                c["secours"] += 1
            if m:
                c[m] += 1
            if franche:
                c["franche"] += 1
            if any(a["fournisseur"] == "mistral" and a.get("echec") == "ReadTimeout" for a in ap):
                c["echeance"] += 1
        for k, v in c.items():
            tot[(nat, k)] += v
        print(f"{src} | {nat} | {c['tours']} | {c['secours']} | {c['muet, aucun octet']} | {c['muet en écrivant']} | "
              f"{c['lent']} | {c['franche']} | {c['echeance']}")
    for nat in ("prod", "banc"):
        n = tot[(nat, "tours")]
        print(f"TOTAL {nat} : {n} tours ; par le secours {tot[(nat, 'secours')]} ({tot[(nat, 'secours')] / n:.1%}) ; "
              f"muet aucun octet {tot[(nat, 'muet, aucun octet')]}, muet en écrivant {tot[(nat, 'muet en écrivant')]}, "
              f"lent {tot[(nat, 'lent')]} ({tot[(nat, 'lent')] / n:.1%}), panne franche {tot[(nat, 'franche')]}")
    print("Le 01/12 compte en plus 1 tour court sans appel au cerveau (0,94 s) : 83 questions, 22 par le secours.\n")
    return tot


def _par_source(C):
    out = collections.defaultdict(list)
    for x in C:
        out[(x["source"], x["nature"])].append(x)
    return out


# ─────────────────────────── 2. les bascules sur lenteur, cas par cas ───────────────────────────

def cas_lents(C, K):
    print("## 2. Chaque bascule sur lenteur, et ce que Mistral aurait fait en restant\n")
    print(f"Débit au jugement = `fenetre_min_car` / {CAR_PAR_JETON} / 20 s : la fenêtre de 20 s de temps actif qui a "
          "déclenché (toutes les fenêtres d'avant passaient le seuil, sinon la bascule aurait eu lieu plus tôt ; c'est "
          "donc aussi le minimum). `fenetre_reelle_min_car` : plus petite fenêtre de 60 s réelles, absente si l'appel a "
          "duré moins de 60 s après son premier octet.")
    print("Reste du délai = 210 s moins le début de l'appel lent et sa durée (temps des outils non réparti : surestimé "
          "d'environ 1 s).")
    print("Travail restant (ESTIMATION) : ce que Scaleway a écrit en reprenant la même demande (même modèle GLM 5.3, "
          "mêmes messages) puis le reste du tour ; si une reprise a été coupée, seule une borne basse est connue. Ce que "
          "Mistral avait déjà écrit n'est pas retranché : le journal ne le garde pas ; on sait seulement qu'il dépasse "
          "les caractères de la fenêtre qui a déclenché (quelques centaines de jetons).\n")
    print("cas | source | appel | début (s) | durée (s) | premier octet (s) | débit au jugement (jetons/s) | débit sur 60 s "
          "réelles (jetons/s) | reste du délai (s) | travail restant chez Scaleway (jetons) | temps à ce débit (s) | "
          "verdict : Mistral fini avant 210 s à ce débit ? | issue aujourd'hui")
    lignes = []
    for x in C:
        t, ap = x["tour"], x["appels"]
        k = next((i for i, a in enumerate(ap) if a.get("echec") == "FournisseurLent"), None)
        if k is None:
            continue
        a = ap[k]
        d0 = debuts(t, ap)[k]
        reste = ECHEANCE - d0 - a["secondes"]
        r20 = jetons_s(a.get("fenetre_min_car"), FENETRE_S)
        r60 = jetons_s(a.get("fenetre_reelle_min_car"), FENETRE_REELLE_S)
        apres = [b for b in ap[k + 1:]]
        sc = [b for b in apres if b["fournisseur"] == "scaleway"]
        complet = bool(sc) and all(not b.get("echec") for b in sc)
        w = sum(b.get("sortie") or 0 for b in sc if not b.get("echec"))
        reprise = sc[0] if sc else None
        type_appel = ({"stop": "rédaction", "tool_calls": "recherche"}.get(reprise.get("fin"))
                      if reprise and not reprise.get("echec") else None)
        t_besoin = w / r20 if r20 else None
        if t_besoin is not None and t_besoin > reste:
            verdict = "non" + ("" if complet else " (borne basse du travail déjà trop longue)")
        elif complet and t_besoin is not None:
            verdict = "oui"
        else:
            verdict = "indécidable (reprise coupée, travail inconnu)"
        # Ce que le reste du délai permet d'écrire à ce débit, contre les sorties d'appels du 01/12.
        capacite = r20 * reste if r20 else None
        relance = [b for b in apres if b["fournisseur"] == "mistral"]
        nom = etiquette(x)
        issue = ISSUE.get(t.get("secours"))
        lignes.append(dict(nom=nom, source=x["source"], nature=x["nature"], k=k, d0=d0, a=a, reste=reste, r20=r20,
                           r60=r60, w=w, complet=complet, verdict=verdict, capacite=capacite, issue=issue, sc=sc,
                           type_appel=type_appel, t=t, ap=ap, relance=relance))
        print(f"{nom} | {x['nature']} {pathlib.Path(x['source']).name} | {k} | {d0:.0f} | {a['secondes']:.1f} | "
              f"{a.get('premier_octet_s')} | {r20:.1f} | {'' if r60 is None else f'{r60:.0f}'} | {reste:.0f} | "
              f"{w if complet else f'au moins {w}'} | {'' if t_besoin is None else f'{t_besoin:.0f}'} | {verdict} | "
              f"{issue}, {t.get('latence_s')} s")
    print()
    print("Ce que le reste du délai permet d'écrire au débit du jugement, rapporté aux appels aboutis de Mistral du "
          f"01/12 (rédactions : {len(K['red'])} appels, médiane {q(K['red'], .5):.0f} jetons ; recherches : "
          f"{len(K['rec'])}, médiane {q(K['rec'], .5):.0f}) :")
    for L in lignes:
        if L["capacite"] is None:
            continue
        print(f"  {L['nom']} : {L['capacite']:.0f} jetons en {L['reste']:.0f} s ; tiendraient : "
              f"{part_sous(K['red'], L['capacite']):.0%} des rédactions, {part_sous(K['rec'], L['capacite']):.0%} des "
              f"recherches ; reprise par Scaleway : {L['type_appel'] or 'coupée'}"
              + (f" ; débit sur 60 s réelles {L['r60']:.0f} jetons/s : l'appel a ralenti en fin de course"
                 if L["r60"] and L["r60"] > 3 * L["r20"] else ""))
    print("  Sortie totale d'un tour servi par Mistral seul, sans panne, le 01/12 : médiane "
          f"{q(K['par_tour'], .5):.0f} jetons, p25 {q(K['par_tour'], .25):.0f}, p75 {q(K['par_tour'], .75):.0f} "
          f"({len(K['par_tour'])} tours) ; à 20 jetons/s, la médiane demande {q(K['par_tour'], .5) / 20:.0f} s, à 10 "
          f"jetons/s {q(K['par_tour'], .5) / 10:.0f} s.\n")
    return lignes


def cote_secours(lignes):
    print("## 3. Le même cas côté secours (qualité non jugée)\n")
    print("cas | appels Scaleway aboutis / coupés | temps chez Scaleway (s) | coût des appels Scaleway aboutis (USD) | "
          "relance de Mistral | issue | durée du tour (s)")
    for L in lignes:
        sc = L["sc"]
        ab = [b for b in sc if not b.get("echec")]
        cout = sum(((b.get("entree") or 0) * PS_E + (b.get("sortie") or 0) * PS_S) / 1e6 for b in ab)
        rel = ", ".join(f"{b['secondes']} s {b.get('echec') or 'aboutie'}" for b in L["relance"]) or "-"
        print(f"{L['nom']} | {len(ab)} / {len(sc) - len(ab)} | {sum(b['secondes'] for b in sc):.0f} | {cout:.3f} | "
              f"{rel} | {L['issue']} | {L['t'].get('latence_s')}")
    rep = sum(L["issue"] == "réponse" for L in lignes)
    print(f"Bilan : {len(lignes)} tours ; réponse {rep}, coupés {len(lignes) - rep}. Un appel interrompu chez Mistral "
          "est facturé (entrée sans cache), en plus du secours (rapport #380, section 1).\n")


# ─────────────────────────── 4. avant B685 : on restait chez Mistral ───────────────────────────

def avant_b685():
    print("## 4. Avant B685 (jusqu'au 25/11), rien ne basculait : les appels lents sont allés au bout\n")
    print("Appels du cerveau chez Mistral (`zai-glm-5-3`) d'au moins 21 s, débit moyen premier octet compris sous 20 "
          "jetons par seconde : ceux que la règle d'aujourd'hui aurait sans doute basculés S'ILS étaient lents d'un bout "
          "à l'autre. Sans flux, on ne sait pas s'ils l'étaient, ou s'ils étaient muets puis rapides (le silence de 15 s "
          "les aurait alors basculés, pas la lenteur) : `docs/fiabilite/b685/MESURE.md`, section 7.\n")
    vus, lignes = set(), []
    for f in sorted((RACINE / "results/multiversion").glob("2026-11-*/*.jsonl")):
        jour = f.parent.name[:10]
        if not ("2026-11-15" <= jour <= "2026-11-24"):
            continue
        for ligne in f.open(encoding="utf-8"):
            try:
                d = json.loads(ligne)
            except ValueError:
                continue
            glm = [a for a in d.get("appels") or [] if a.get("modele") == "zai-glm-5-3"]
            lents = [a for a in glm if (a.get("secondes") or 0) >= 21 and a.get("sortie")
                     and a["sortie"] / a["secondes"] < 20]
            if not lents:
                continue
            cle = (d.get("id"), tuple((a["secondes"], a["sortie"]) for a in glm))
            if cle in vus:
                continue
            vus.add(cle)
            sec = (d.get("trace") or {}).get("secours")
            lignes.append(dict(src=f"{f.parent.name}/{d.get('id')}", lat=d.get("latency_s"),
                               issue="coupé, " + sec if sec else ("erreur" if d.get("error") else "réponse"),
                               lents=[(a["secondes"], a["sortie"], round(a["sortie"] / a["secondes"], 1), a.get("fin"))
                                      for a in lents], prod=False))
    for f in sorted((RACINE / "results/demo/2026-11-24-cerveau-mistral-prod-temoins").glob("tour*.json")):
        for t in json.loads(f.read_text(encoding="utf-8"))["tours"]:
            fc = t.get("fournisseurs_cerveau") or []
            lents = [a for a in fc if (a.get("secondes") or 0) >= 21 and a.get("sortie") and a["sortie"] / a["secondes"] < 20]
            if lents:
                coupe = "pas pu terminer" in (t.get("reponse") or "")
                lignes.append(dict(src=f"prod 24/11 {f.stem}", lat=t.get("latence_s"),
                                   issue="coupé, échéance" if coupe else "réponse",
                                   lents=[(a["secondes"], a["sortie"], round(a["sortie"] / a["secondes"], 1), a.get("fin"))
                                          for a in lents], prod=True))
    print("tour | durée du tour (s) | issue | appels lents (durée s, sortie jetons, jetons/s, fin)")
    for L in lignes:
        print(f"{L['src']} | {L['lat']} | {L['issue']} | {L['lents']}")
    rep = [L for L in lignes if L["issue"] == "réponse"]
    print(f"Bilan : {len(lignes)} tours ; réponse {len(rep)} (durée médiane {q([L['lat'] for L in rep], .5)} s), "
          f"coupés {len(lignes) - len(rep)}.")
    sorties = sorted(s for L in lignes for (_, s, _, _) in L["lents"])
    print(f"Sorties des appels lents : {sorties} jetons (médiane {q(sorties, .5)}).")
    sous10 = [L for L in lignes if min(r for (_, _, r, _) in L["lents"]) < 10]
    print(f"Dont tours à un appel sous 10 jetons/s : {len(sous10)}, réponse {sum(L['issue'] == 'réponse' for L in sous10)} ; "
          f"entre 10 et 20 : {len(lignes) - len(sous10)}, réponse "
          f"{sum(L['issue'] == 'réponse' for L in lignes if L not in sous10)}.\n")
    return lignes


# ─────────────────────────── 5. règles plus douces ───────────────────────────

def frolés(C):
    print("## 5. Les appels qui sont passés près du seuil sans basculer\n")
    v = sorted((a["fenetre_min_car"], a, x) for x in C for a in x["appels"]
               if a["fournisseur"] == "mistral" and not a.get("echec") and a.get("fenetre_min_car") is not None)
    print(f"Appels Mistral aboutis qui ont duré au moins 20 s actives (donc jugés) : {len(v)}. Plus petite fenêtre de 20 s "
          f"actives : {v[0][0]} caractères ; puis {', '.join(str(c) for c, _, _ in v[1:6])}. Médiane "
          f"{q([c for c, _, _ in v], .5):.0f}. Le seuil est à {SEUIL_CAR}, la règle R1 à {SEUIL_DOUX_CAR}.")
    for c, a, x in v[:3]:
        print(f"  {c} car ({jetons_s(c, FENETRE_S):.1f} jetons/s) : appel de {a['secondes']} s, {a.get('sortie')} jetons "
              f"écrits, soit {a['sortie'] / a['secondes']:.0f} jetons/s en moyenne ; plus petite fenêtre de 60 s réelles "
              f"{a.get('fenetre_reelle_min_car')} ; {x['nature']} {pathlib.Path(x['source']).name}, tour "
              f"{etiquette(x)} ({ISSUE.get(x['tour'].get('secours'))}, {x['tour'].get('latence_s')} s)")
    c, a, _ = v[0]
    print(f"Lecture : un appel est descendu à {jetons_s(c, FENETRE_S):.1f} jetons/s sur 20 s, à {c - SEUIL_CAR} caractères "
          f"du seuil, puis a fini à {a['sortie'] / a['secondes']:.0f} jetons/s de moyenne. Un creux de 20 s ne dit pas à "
          "lui seul que l'appel restera lent (un cas, pas une loi). Les autres appels aboutis sont tous au-dessus de "
          f"{v[1][0]} caractères ({jetons_s(v[1][0], FENETRE_S):.0f} jetons/s) : la règle d'aujourd'hui ne frôle presque "
          "jamais un appel normal.\n")


def _fin(L, K, debit_s, besoin):
    """Fin estimée du tour si Mistral continue au débit `debit_s` pour `besoin` jetons (le reste de l'appel lent puis
    les appels suivants, un premier octet médian par appel suivant)."""
    n_suiv = max(0, len(L["sc"]) - 1)
    return L["d0"] + L["a"]["secondes"] + n_suiv * K["octet"] + besoin / debit_s


def issue_reste(L, K, borne):
    """Issue si le tour reste chez Mistral. Besoin : ce que Scaleway a écrit pour la même suite, ou, s'il a été coupé,
    une rédaction médiane du 01/12 (au moins une rédaction est nécessaire : borne basse du besoin)."""
    besoin = L["w"] if L["complet"] else max(L["w"], q(K["red"], .5))
    debit_s = {"creux": L["r20"], "60 s": L["r60"], "médian": K["debit"]}[borne]
    if not debit_s:
        return None
    fin = _fin(L, K, debit_s, besoin)
    return ("réponse", round(fin)) if fin <= ECHEANCE else ("coupé", round(ECHEANCE))


def regles(lignes, K, tot):
    print("## 6. Règles plus douces, sur les mêmes cas\n")
    print(f"R0 : aujourd'hui. Moins de 20 jetons/s sur 20 s de temps actif ({SEUIL_CAR} caractères), jugé dès 20 s "
          "actives après le premier octet, ou moins de 10 sur 60 s réelles (2 322), jugé dès 60 s après : bascule.")
    print(f"R1 : seuil de la fenêtre active abaissé à 10 jetons/s ({SEUIL_DOUX_CAR} caractères), plancher réel inchangé. "
          "Une constante (`DEBIT_MIN_JETONS_S`).")
    print(f"R2 : lenteur tolérée tant que, au débit observé, le reste du délai suffit à une rédaction médiane du 01/12 "
          f"({q(K['red'], .5):.0f} jetons).")
    print("R3 : jamais de bascule sur lenteur (fenêtre active et plancher réel retirés) ; le silence de 15 s reste.")
    print("R4 : fenêtre active retirée, plancher réel seul (10 jetons/s sur 60 s réelles, jugé dès 60 s après le premier "
          "octet) : un creux court passe, un Mistral qui se traîne bascule, mais plus tard.\n")
    print("Une règle plus douce bascule au même paquet qu'aujourd'hui ou plus tard, jamais plus tôt. Pour R4, un appel "
          "sans fenêtre de 60 s connue est jugé à son débit actif : sous 10 jetons/s, bascule à 60 s après le premier "
          "octet (fin du secours décalée d'autant, même durée chez Scaleway qu'aujourd'hui).\n")

    def r4(L):
        if L["r60"] is not None:
            return "reste"
        if L["r20"] >= DEBIT_MIN_REEL:
            return "reste"
        retard = (L["d0"] + L["a"]["premier_octet_s"] + FENETRE_REELLE_S) - (L["d0"] + L["a"]["secondes"])
        return ("bascule", retard)

    regles_ = {
        "R0": lambda L: "bascule",
        "R1": lambda L: "bascule" if L["a"]["fenetre_min_car"] < SEUIL_DOUX_CAR else "reste",
        "R2": lambda L: "bascule" if L["capacite"] < q(K["red"], .5) else "reste",
        "R3": lambda L: "reste",
        "R4": r4,
    }
    print("cas | nature | fenêtre active (car) | 60 s réelles (car) | R1 | R2 | R3 | R4 | issue aujourd'hui")
    for L in lignes:
        d = {n: f(L) for n, f in regles_.items()}
        r4s = d["R4"] if d["R4"] == "reste" else f"bascule {d['R4'][1]:+.0f} s"
        print(f"{L['nom']} | {L['nature']} | {L['a']['fenetre_min_car']} | {L['a'].get('fenetre_reelle_min_car') or '-'} | "
              f"{d['R1']} | {d['R2']} | {d['R3']} | {r4s} | {L['issue']}, {L['t'].get('latence_s')} s")
    print()
    print("Issue d'un tour qui RESTE chez Mistral (ESTIMATION, trois débits pour la suite) :")
    print("  creux : le débit de la fenêtre qui a déclenché tient jusqu'au bout (pessimiste) ;")
    print("  60 s : le plus bas débit sur 60 s réelles de l'appel, connu seulement s'il a duré plus de 60 s après son "
          "premier octet ;")
    print(f"  médian : Mistral reprend son débit médian du 01/12 ({K['debit']:.0f} jetons/s) juste après le creux "
          "(optimiste).")
    print("Besoin : ce que Scaleway a écrit pour la suite du tour, ou au moins une rédaction médiane s'il a été coupé.\n")
    print("cas | issue aujourd'hui | creux | 60 s | médian")
    est = {}
    for L in lignes:
        est[L["nom"]] = {b: issue_reste(L, K, b) for b in ("creux", "60 s", "médian")}
        print(f"{L['nom']} | {L['issue']}, {L['t'].get('latence_s')} s | "
              + " | ".join("?" if e is None else f"{e[0]} {e[1]} s" for e in est[L["nom"]].values()))
    print()
    print("Bilan par règle, tours de prod seulement (le banc v12 à part) ; « sauvés » = coupés aujourd'hui, réponse sous "
          "la règle ; « perdus » = réponse aujourd'hui, coupés sous la règle ; secondes = somme des écarts de durée des "
          "tours touchés ; USD = coût Scaleway évité moins coût Mistral de la même suite (entrée sans cache).")
    n_prod = tot[("prod", "tours")]
    sec_prod = tot[("prod", "secours")]
    for nom, f in regles_.items():
        for borne in ("creux", "60 s", "médian"):
            sauves = perdus = inconnus = 0
            dsec = 0.0
            usd = 0.0
            evites = 0
            for L in lignes:
                if L["nature"] != "prod":
                    continue
                d = f(L)
                auj = L["issue"] == "réponse"
                lat = L["t"].get("latence_s")
                if d == "bascule":
                    continue
                if isinstance(d, tuple):
                    fin = lat + d[1] if auj else ECHEANCE
                    if auj and fin > ECHEANCE:
                        perdus += 1
                        fin = ECHEANCE
                    dsec += fin - lat
                    continue
                evites += 1
                e = est[L["nom"]][borne]
                ab = [b for b in L["sc"] if not b.get("echec")]
                usd += sum(((b.get("entree") or 0) * (PS_E - PM_E) + (b.get("sortie") or 0) * (PS_S - PM_S)) / 1e6
                           for b in ab)
                if e is None:
                    inconnus += 1
                    continue
                ok = e[0] == "réponse"
                sauves += (not auj) and ok
                perdus += auj and not ok
                dsec += e[1] - lat
            print(f"  {nom} / {borne} : bascules sur lenteur évitées {evites} sur 7 ; secours {sec_prod - evites} sur "
                  f"{n_prod} ({(sec_prod - evites) / n_prod:.1%}) ; sauvés {sauves}, perdus {perdus}, inconnus "
                  f"{inconnus} ; secondes {dsec:+.0f} ; USD économisés {usd:.3f}")
    print()


def main():
    T01, _, _ = A.lire()
    NUMEROS.update({t["request_id"]: t["n"] for t in T01})
    K = constantes(T01)
    C = corpus.tours()
    print("# Rester chez Mistral quand il est lent : mesure (ordre 2026-12-05-1100)\n")
    tot = inventaire(C)
    lignes = cas_lents(C, K)
    cote_secours(lignes)
    avant_b685()
    frolés(C)
    regles(lignes, K, tot)


if __name__ == "__main__":
    main()
