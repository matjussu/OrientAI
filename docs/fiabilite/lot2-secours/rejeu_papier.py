"""Ordre 2026-12-02-2103 (lot 2, conception) : rejeu sur le papier des bascules et des questions larges du 01/12.

Hors ligne, gratuit. Lit le journal Railway du 01/12 et les questions reliées par `lire()` et `FAMILLES` de
`results/capacite/2026-12-02-lecture-journal-01-12/analyse.py` (rapport fusionné, PR #380), sans rien y changer.

    python3 -I docs/fiabilite/lot2-secours/rejeu_papier.py > docs/fiabilite/lot2-secours/rejeu_papier_sortie.txt

Ce que le journal donne, appel par appel : fournisseur, durée, premier octet, jetons (appels aboutis seulement), motif
d'échec, et pour un appel lent les caractères reçus dans la dernière fenêtre de 20 s (`fenetre_min_car`). Tout ce qui
porte sur ce qui se serait passé autrement est une ESTIMATION, marquée comme telle, avec l'hypothèse qui la porte.
"""
import collections
import importlib.util
import pathlib
import statistics as st

RACINE = pathlib.Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location(
    "analyse", RACINE / "results/capacite/2026-12-02-lecture-journal-01-12/analyse.py")
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)
q = A.q

ECHEANCE = 210.0                       # ORIENTIA_ECHEANCE_S en prod (journal : 82 tours sur 83 à 210,0)
SILENCE = 15.0                         # flux_scaleway.SILENCE_S
CAR_PAR_JETON = 3.87                   # flux_mistral.CARACTERES_PAR_JETON
FENETRE = 20.0                         # flux_mistral.FENETRE_S
PM_E, PM_S = A.PRIX["zai-glm-5-3"]
PM_C = A.PRIX_CACHE["zai-glm-5-3"]
PS_E, PS_S = A.PRIX["glm-5.3"]
PANNES = ("FournisseurMuet", "FournisseurLent")
LARGES = set(A.FAMILLES["Question large à plusieurs volets"])


def aboutis(f, T):
    return [x for t in T for x in t["appels"] if x["fournisseur"] == f and not x.get("echec")]


def debit(f, T):
    v = [x["sortie"] / (x["secondes"] - x["premier_octet_s"]) for x in aboutis(f, T)
         if x.get("premier_octet_s") is not None and x["secondes"] - x["premier_octet_s"] > 1 and x["sortie"]]
    return st.median(v)


def octet(f, T):
    return st.median([x["premier_octet_s"] for x in aboutis(f, T) if x.get("premier_octet_s") is not None])


def debut_appels(t):
    """Seconde de début de chaque appel, depuis le début du tour : filtre, puis appels bout à bout. Le temps hors appels
    (outils, vérification, environ 1 s par tour) est reporté à la fin ; il n'est pas réparti."""
    x = (t["latences_pipeline"] or {}).get("filtre", 0.0)
    out = []
    for a in t["appels"]:
        out.append(x)
        x += a["secondes"]
    return out


def issue(t):
    return {"aucun": "réponse", "vide": "coupé, vide", "fiches": "coupé, fiches"}[t["secours"]]


def main():
    T, _, _ = A.lire()
    fam = {n: f for f, ns in A.FAMILLES.items() for n in ns}
    dM, dS, oM, oS = debit("mistral", T), debit("scaleway", T), octet("mistral", T), octet("scaleway", T)

    def est_m(sortie):
        return oM + sortie / dM

    print("# Rejeu sur le papier, journal du 01/12 (ordre 2026-12-02-2103)\n")
    print("## 1. Constantes mesurées sur les appels aboutis du journal\n")
    print(f"Mistral : débit médian {dM:.0f} jetons/s, premier octet médian {oM:.2f} s ; "
          f"Scaleway : {dS:.0f} jetons/s, {oS:.2f} s")
    r = [x["secondes"] / est_m(x["sortie"]) for x in aboutis("mistral", T)]
    print(f"Estimateur de durée chez Mistral (premier octet + sortie / débit) contre la durée réelle, 206 appels : "
          f"rapport réel/estimé p25 {q(r, .25):.2f}, médiane {q(r, .5):.2f}, p75 {q(r, .75):.2f}")
    for f in ("mistral", "scaleway"):
        for fin in ("tool_calls", "stop"):
            d = [x["secondes"] for x in aboutis(f, T) if x.get("fin") == fin]
            s = [x["sortie"] for x in aboutis(f, T) if x.get("fin") == fin]
            print(f"  {f}, {'recherche' if fin == 'tool_calls' else 'rédaction'} : {len(d)} appels, durée p50 {q(d, .5):.1f} s, "
                  f"p90 {q(d, .9):.1f} s ; sortie p50 {q(s, .5):.0f}, p90 {q(s, .9):.0f} jetons")
    ratio, prem = [], []
    for t in T:
        ap = t["appels"]
        for i, x in enumerate(ap):
            if x["fournisseur"] != "mistral" or x.get("echec"):
                continue
            if i == 0:
                prem.append((x["cache"] or 0) / x["entree"])
            elif ap[i - 1]["fournisseur"] == "mistral" and not ap[i - 1].get("echec"):
                ratio.append((x["cache"] or 0) / x["entree"])
    cache = q(ratio, .5)
    print(f"Cache Mistral : appel qui suit un appel abouti du même tour, part de l'entrée en cache p50 {cache:.2f} "
          f"({len(ratio)} appels) ; premier appel d'un tour p50 {q(prem, .5):.2f} ({len(prem)} appels)")

    print("\n## 2. Les 22 bascules\n")
    print("rang | famille | motif | début de la panne (s) | perdu chez Mistral (s) | temps chez Scaleway (s) | "
          "appels Scaleway aboutis/coupés | coût Scaleway aboutis (USD) | durée du tour (s) | issue")
    B = []
    for t in T:
        ap = t["appels"]
        k = next((i for i, x in enumerate(ap) if x.get("echec") in PANNES), None)
        if k is None:
            continue
        x = ap[k]
        motif = ("muet, aucun octet" if x["echec"] == "FournisseurMuet" and x.get("premier_octet_s") is None else
                 "muet en écrivant" if x["echec"] == "FournisseurMuet" else "lent")
        d0 = debut_appels(t)[k]
        apres = ap[k + 1:]
        assert all(a["fournisseur"] == "scaleway" for a in apres), t["n"]   # bascule collante : tout le reste chez Scaleway
        ok = [a for a in apres if not a.get("echec")]
        ko = [a for a in apres if a.get("echec")]
        cs = sum(a["entree"] * PS_E + a["sortie"] * PS_S for a in ok) / 1e6
        hors = t["latence_s"] - (t["latences_pipeline"] or {}).get("filtre", 0.0) - sum(a["secondes"] for a in ap)
        B.append(dict(t=t, k=k, motif=motif, d0=d0, perte=x["secondes"], apres=apres, ok=ok, ko=ko, cs=cs,
                      hors=hors, x=x))
        print(f"{t['n']} | {fam[t['n']][:24]} | {motif} | {d0:.0f} | {x['secondes']:.0f} | "
              f"{sum(a['secondes'] for a in apres):.0f} | {len(ok)}/{len(ko)} | {cs:.3f} | {t['latence_s']:.0f} | {issue(t)}")
    assert len(B) == 22, len(B)
    for m in ("muet, aucun octet", "muet en écrivant", "lent"):
        g = [b for b in B if b["motif"] == m]
        print(f"  {m} : {len(g)} tours, perdu chez Mistral p50 {q([b['perte'] for b in g], .5):.0f} s, "
              f"tour p50 {q([b['t']['latence_s'] for b in g], .5):.0f} s, coupés {sum(b['t']['secours'] != 'aucun' for b in g)}")
    nb = [t for t in T if not any(a.get("echec") in PANNES for a in t["appels"]) and t["appels"]]
    print(f"Tours coupés : {sum(b['t']['secours'] != 'aucun' for b in B)} sur 22 basculés, "
          f"{sum(t['secours'] != 'aucun' for t in nb)} sur {len(nb)} non basculés (avec au moins un appel au cerveau)")

    print("\n## 3. Mistral repart-il ? Ce que le journal permet d'approcher\n")
    print("Le moteur ne relance jamais Mistral sur la même demande après un muet ou un lent (bascule collante) : le "
          "journal n'a AUCUNE relance directe. Approche indirecte : les appels à Mistral d'AUTRES tours partis peu après "
          "la fin d'une panne.")
    C = []
    import datetime as dt
    for t in T:
        for x, d in zip(t["appels"], debut_appels(t)):
            C.append(dict(t=t, x=x, d=t["_debut"] + dt.timedelta(seconds=d),
                          f=t["_debut"] + dt.timedelta(seconds=d + x["secondes"])))
    M = [c for c in C if c["x"]["fournisseur"] == "mistral"]
    P = [c for c in M if c["x"].get("echec") in PANNES]
    for w in (30, 60, 120, 300):
        voisins = [c for p in P for c in M if c["t"] is not p["t"] and p["f"] <= c["d"] < p["f"] + dt.timedelta(seconds=w)]
        ko = sum(c["x"].get("echec") in PANNES for c in voisins)
        print(f"  dans les {w} s après la fin d'une panne : {len(voisins)} appels d'autres tours, {len(voisins) - ko} aboutis, "
              f"{ko} muets ou lents ({100 * (len(voisins) - ko) / max(1, len(voisins)):.0f} % repartis)")
    print(f"  taux de panne de tous les appels à Mistral : {len(P)} sur {len(M)} ({100 * len(P) / len(M):.1f} %)")
    w0 = min(p["d"] for p in P)
    w1 = max(p["f"] for p in P)
    dedans = [c for c in M if w0 <= c["d"] <= w1]
    print(f"  pendant l'épisode ({w0:%H:%M}-{w1:%H:%M} UTC) : {sum(c['x'].get('echec') in PANNES for c in dedans)} pannes sur "
          f"{len(dedans)} appels ({100 * sum(c['x'].get('echec') in PANNES for c in dedans) / len(dedans):.1f} %) ; "
          f"hors épisode : {sum(1 for c in M if not (w0 <= c['d'] <= w1))} appels, 0 panne")
    suite = []
    for p in P:
        nxt = [c for c in M if c["d"] >= p["f"] and not c["x"].get("echec")]
        if nxt:
            c = min(nxt, key=lambda c: c["d"])
            suite.append(((c["d"] - p["f"]).total_seconds(), c["x"].get("premier_octet_s")))
    print(f"  premier appel abouti de Mistral après chaque panne (tout tour) : délai p50 {q([s for s, _ in suite], .5):.0f} s, "
          f"premier octet p50 {q([o for _, o in suite if o is not None], .5):.2f} s ({len(suite)} pannes)")
    print("  Pannes successives dans un même tour : aucune mesurable (le reste du tour est parti chez Scaleway).")

    print("\n## 4. Options rejouées sur les 22 bascules\n")
    red_m = [x["secondes"] for x in aboutis("mistral", T) if x.get("fin") == "stop"]
    red_s90 = q([x["secondes"] for x in aboutis("scaleway", T) if x.get("fin") == "stop"], .9)
    print(f"Hypothèses : chez Mistral, un appel aboutit en premier octet + sortie / débit ({oM:.2f} s + sortie / {dM:.0f}) ; "
          f"le travail rendu par Scaleway est le même que Mistral aurait fait (même demande, même modèle GLM 5.3) ; un "
          f"appel Scaleway coupé à l'échéance après plus que le p90 d'une rédaction chez Scaleway ({red_s90:.0f} s) est un "
          f"emballement, que la même demande reproduirait chez Mistral (au moins ses secondes x {dS:.0f}/{dM:.0f}, règle "
          f"P1, SUPPOSÉ) ; plus court, il a été coupé faute de temps et sa taille est inconnue (rédaction médiane chez "
          f"Mistral, issue « incertain »). Relance ratée : +15 s au moins (le silence qui la juge). Cache d'une relance : celui d'un appel "
          f"suivant ({cache:.2f}, SUPPOSÉ : non mesuré sur une relance). Un appel interrompu est facturé sans cache "
          f"(console, rapport #380 section 1), dans toutes les options.\n")

    def reussite(b):
        """Relance réussie : le reste du tour chez Mistral. Rend (durée estimée, issue, coût du reste).

        Appel Scaleway coupé à l'échéance : s'il écrivait depuis plus que le p90 d'une rédaction chez Scaleway, c'est
        un emballement, que la même demande reproduirait chez Mistral (règle P1, SUPPOSÉ : au rejeu du lot C, un tour
        sur trois a répondu en 49,9 s) ; sinon il a été coupé faute de temps, et sa taille est inconnue : rédaction
        médiane chez Mistral."""
        x = b["d0"] + b["perte"]
        cout, issue_ = 0.0, "réponse"
        for a in b["apres"]:
            if a.get("echec") and a["secondes"] >= red_s90:
                x += a["secondes"] * dS / dM
                cout += a["secondes"] * dS * PM_S / 1e6
                issue_ = "emballement, coupé (supposé)"
            elif a.get("echec"):
                x += q(red_m, .5)
                cout += q(red_m, .5) * dM * PM_S / 1e6
                issue_ = "incertain (taille inconnue)"
            else:
                x += est_m(a["sortie"])
                cout += (a["entree"] * ((1 - cache) * PM_E + cache * PM_C) + a["sortie"] * PM_S) / 1e6
        x += b["hors"]
        if x > ECHEANCE:
            issue_ = "coupé" if issue_ == "réponse" else issue_
        return min(x, ECHEANCE + 1), issue_, cout

    def echec_relance(b, extra):
        t = b["t"]
        x = t["latence_s"] + extra
        coupe = t["secours"] != "aucun" or x > ECHEANCE
        relance = b["x"]  # la relance ratée est facturée sans cache : son entrée est celle du premier appel Scaleway
        e = b["apres"][0].get("entree") or 0
        return min(x, ECHEANCE + 1), coupe, b["cs"] + e * PM_E / 1e6

    print("rang | motif | aujourd'hui : durée, issue, coût Scaleway | relance réussie : durée, issue, coût du reste chez "
          "Mistral | relance ratée (+15 s) : durée, coupé")
    R = []
    for b in B:
        s = reussite(b)
        e = echec_relance(b, SILENCE)
        R.append((b, s, e))
        print(f"{b['t']['n']} | {b['motif']} | {b['t']['latence_s']:.0f} s, {issue(b['t'])}, {b['cs']:.3f} | "
              f"{s[0]:.0f} s, {s[1]}, {s[2]:.3f} | {e[0]:.0f} s, {'coupé' if e[1] else 'réponse'}")
    auj_t = [b["t"]["latence_s"] for b in B]
    auj_c = sum(b["t"]["secours"] != "aucun" for b in B)
    auj_cout = sum(b["cs"] for b in B)
    print(f"\nAujourd'hui (22 tours) : durée p50 {q(auj_t, .5):.0f} s, {auj_c} coupés, Scaleway (aboutis) {auj_cout:.2f} USD")
    for p in (0.5, 0.75, 0.86):
        t_att = [p * s[0] + (1 - p) * e[0] for _, s, e in R]
        c_att = sum(p * (s[1] != "réponse") + (1 - p) * e[1] for _, s, e in R)
        cout = sum(p * s[2] + (1 - p) * e[2] for _, s, e in R)
        print(f"Option 1, relance réussie {int(p * 100)} % du temps : durée p50 attendue {q(t_att, .5):.0f} s, "
              f"coupés ou incertains attendus {c_att:.1f}, coût du reste {cout:.2f} USD")
    for m in ("muet, aucun octet", "muet en écrivant", "lent"):
        g = [(b, s, e) for b, s, e in R if b["motif"] == m]
        print(f"  {m} ({len(g)}) : si la relance réussit, durée p50 {q([s[0] for _, s, _ in g], .5):.0f} s contre "
              f"{q([b['t']['latence_s'] for b, _, _ in g], .5):.0f} aujourd'hui ; issues {dict(collections.Counter(s[1] for _, s, _ in g))} contre coupés "
              f"{sum(b['t']['secours'] != 'aucun' for b, _, _ in g)}")

    print("\nOption 2, secours réservé aux vraies pannes (refus HTTP, réseau, aucun octet en 15 s) : les 11 « muet, aucun "
          "octet » basculent comme aujourd'hui ; les 11 autres restent chez Mistral.")
    for b in B:
        if b["motif"] == "muet, aucun octet":
            continue
        besoin = b["apres"][0]["sortie"] if not b["apres"][0].get("echec") else None
        if b["motif"] == "lent" and b["x"].get("fenetre_min_car"):
            v = b["x"]["fenetre_min_car"] / CAR_PAR_JETON / FENETRE
            fin = (b["d0"] + b["perte"] + besoin / v) if besoin else None
            print(f"  {b['t']['n']} lent à {v:.1f} jetons/s au moment de la bascule ; travail rendu par Scaleway : "
                  f"{besoin if besoin else 'inconnu (coupé)'} jetons ; à ce débit, fin vers "
                  f"{f'{fin:.0f} s' if fin else 'inconnue'} ({'au-delà de 210 s' if fin and fin > ECHEANCE else 'avant 210 s' if fin else ''})")
        else:
            print(f"  {b['t']['n']} {b['motif']} : Mistral s'était tu 15 s après {b['perte'] - SILENCE:.0f} s d'écriture ; "
                  f"reprise inconnue (le journal coupe l'appel) ; sans reprise, attente jusqu'à l'échéance, à "
                  f"{ECHEANCE - b['d0'] - b['perte']:.0f} s de là")
    print("  Témoin de ce que donne l'attente : les 3 appels Mistral restés sans bascule jusqu'à l'échéance (ReadTimeout).")
    for t in T:
        for x in t["appels"]:
            if x["fournisseur"] == "mistral" and x.get("echec") == "ReadTimeout":
                print(f"    {t['n']} ({fam[t['n']][:24]}) : {x['secondes']:.0f} s, issue {issue(t)}")

    print("\nGarde de temps (option 3) : à quel moment du tour les appels Scaleway ont-ils commencé ?")
    for b in B:
        for a, d in zip(b["t"]["appels"][b["k"] + 1:], debut_appels(b["t"])[b["k"] + 1:]):
            print(f"  {b['t']['n']} : début {d:.0f} s, reste {ECHEANCE - d:.0f} s, durée {a['secondes']:.0f} s, "
                  f"{'COUPÉ' if a.get('echec') else 'abouti'}")

    print("\n## 5. Questions larges\n")
    for t in T:
        if t["n"] in LARGES:
            print(f"{t['n']} : {t['latence_s']:.0f} s, {issue(t)}, {t['outils']} outils ; appels "
                  + ", ".join(f"{a['fournisseur'][0]} {a['secondes']:.0f} s"
                              f"{' ' + a['echec'] if a.get('echec') else ''}"
                              f"{' raisonnement ' + str(a['raisonnement']) if a.get('raisonnement') else ''}"
                              for a in t["appels"]))
    print("\nSignaux mesurables contre les autres tours :")
    for seuil in (6, 7, 8):
        g = [t for t in T if (t["outils"] or 0) >= seuil]
        print(f"  {seuil} outils ou plus : {len(g)} tours, dont {sum(t['n'] in LARGES for t in g)} larges ; "
              f"{sum(t['secours'] != 'aucun' for t in g)} coupés ; durée p50 {q([t['latence_s'] for t in g], .5):.0f} s")
    pr = [(t["n"] in LARGES, t["appels"][0].get("raisonnement") or 0) for t in T
          if t["appels"] and not t["appels"][0].get("echec")]
    print(f"  raisonnement du premier appel : larges {sorted(v for l, v in pr if l)} ; autres p50 "
          f"{q([v for l, v in pr if not l], .5):.0f}, p90 {q([v for l, v in pr if not l], .9):.0f}, "
          f"max {max(v for l, v in pr if not l)} : ne sépare pas")
    qm = [(t["n"] in LARGES, t["question"].count("?")) for t in T if t["persona"]]
    print(f"  points d'interrogation (pour mémoire, pas un mécanisme) : larges {sorted(v for l, v in qm if l)} ; autres "
          f"à 2 ou plus : {sum(1 for l, v in qm if not l and v >= 2)} sur {sum(1 for l, _ in qm if not l)}")

    print("\nRédiger à temps (plafond relié au temps restant, B149) : à l'instant T, arrêter de chercher et rédiger "
          "avec ce qui est rendu")
    red = [x["secondes"] for x in aboutis("mistral", T) if x.get("fin") == "stop"]
    for nom, Tf in (("p90", ECHEANCE - q(red, .9)), ("p50", ECHEANCE - q(red, .5))):
        print(f"  T = 210 - {nom} d'une rédaction chez Mistral = {Tf:.0f} s")
        mat = 0
        for t in T:
            if t["secours"] == "aucun":
                continue
            dd = debut_appels(t)
            faits = [a for a, d in zip(t["appels"], dd) if not a.get("echec") and d + a["secondes"] <= Tf]
            n_r = sum(1 for a in faits if a.get("fin") == "tool_calls")
            mat += n_r > 0
            print(f"    {t['n']} ({fam[t['n']][:24]}, {issue(t)}) : {n_r} séries de recherches rendues avant T")
        longs = [t for t in T if t["secours"] == "aucun" and t["latence_s"] > Tf]
        print(f"    coupés qui auraient eu de quoi rédiger : {mat} sur {sum(t['secours'] != 'aucun' for t in T)} ; "
              f"tours répondus qui dépassaient T (rédaction avancée, réponse peut-être moins complète) : "
              f"{len(longs)} {[(t['n'], round(t['latence_s'])) for t in longs]}")
    cl = [t["cout_facture_usd"] for t in T if t["n"] in LARGES]
    print(f"Coût compté des 6 questions larges : p50 {q(cl, .5):.3f}, max {max(cl):.3f} USD (sans les appels interrompus)")

if __name__ == "__main__":
    main()
