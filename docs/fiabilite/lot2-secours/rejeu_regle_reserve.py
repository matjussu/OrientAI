"""Ordre 2026-12-03-1045 : la règle corrigée de la relance, rejouée sur le papier sur les 22 bascules du 01/12 et sur le
cas réel du 03/12.

Hors ligne, gratuit. Lit le journal Railway du 01/12 par `lire()` de
`results/capacite/2026-12-02-lecture-journal-01-12/analyse.py` (rapport fusionné, PR #380), comme `rejeu_papier.py`, et
la ligne du tour du 03/12 dans `<CLAIRIERE_REF>/controle-trace-2026-12-03/journal_controle.txt` (pièce de Jarvis, hors
dépôt ; défaut `~/projets/clairiere/ref`).

    python3 -I docs/fiabilite/lot2-secours/rejeu_regle_reserve.py > docs/fiabilite/lot2-secours/rejeu_regle_reserve_sortie.txt

La règle (`src/api/cerveau.py`, `ClientCerveau.budget_relance`) : relancer Mistral seulement après un SILENCE
(`FournisseurMuet`), jamais après une lenteur (`FournisseurLent`) ; et seulement si, une fois mis de côté la réserve du
secours (`RESERVE_SECOURS_S`) et la marge du transport (`SILENCE_S`), il reste à la relance au moins `SILENCE_S` pour être
jugée. La relance reçoit ce budget comme délai, pas plus : ratée de n'importe quelle façon, elle laisse au secours au
moins la réserve.

Ce que le journal donne : le moment où chaque appel commence, à `hors` près (le temps des outils et de la vérification,
reporté en bloc par le journal, environ 1 s par tour), et la durée de l'appel en panne. Le délai restant au moment de la
panne est donc donné en fourchette ; la décision est dite pour les deux bornes.
"""
import importlib.util
import json
import os
import pathlib
import statistics as st

RACINE = pathlib.Path(__file__).resolve().parents[3]


def _module(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


A = _module("analyse", RACINE / "results/capacite/2026-12-02-lecture-journal-01-12/analyse.py")
P = _module("rejeu_papier", pathlib.Path(__file__).resolve().parent / "rejeu_papier.py")
REF = pathlib.Path(os.environ.get("CLAIRIERE_REF") or pathlib.Path.home() / "projets/clairiere/ref")

ECHEANCE = 210.0          # ORIENTIA_ECHEANCE_S en prod ; le délai d'un appel est ce qui reste du tour (pipeline, l. 333)
SILENCE = 15.0            # flux_scaleway.SILENCE_S


def reserve_mesuree(T) -> float:
    """p90 de la durée d'une rédaction (appel abouti, raison de fin `stop`) chez Scaleway, journal du 01/12."""
    d = [x["secondes"] for t in T for x in t["appels"]
         if x["fournisseur"] == "scaleway" and not x.get("echec") and x.get("fin") == "stop"]
    return len(d), A.q(d, .9), sorted(d)


def decision(motif_brut: str, reste: float, reserve: float) -> tuple[bool, float]:
    """(relancée, budget de la relance). Même règle que `ClientCerveau.budget_relance`."""
    budget = reste - reserve - SILENCE
    return motif_brut == "FournisseurMuet" and budget >= SILENCE, budget


def main():
    T, _, _ = A.lire()
    n, p90, d = reserve_mesuree(T)
    reserve = float(int(p90) + (p90 > int(p90)))          # arrondi à la seconde supérieure
    print("# Règle corrigée de la relance, rejouée sur le papier (ordre 2026-12-03-1045)\n")
    print("## 1. La réserve du secours, mesurée\n")
    print(f"Rédactions abouties chez Scaleway, journal du 01/12 : {n} appels, p90 {p90:.1f} s, arrondi à {reserve:.0f} s")
    print(f"  durées triées : {', '.join(f'{x:.1f}' for x in d)}")
    print(f"  au-dessus de la réserve : {sum(x > reserve for x in d)} sur {n} ; médiane {st.median(d):.1f} s")
    seuil = reserve + 2 * SILENCE
    print(f"Relance permise après un silence si le délai restant est d'au moins {seuil:.0f} s "
          f"(réserve {reserve:.0f} + marge du transport {SILENCE:.0f} + jugement d'un silence {SILENCE:.0f})\n")

    print("## 2. Les 22 bascules du 01/12\n")
    print("Délai restant au moment de la panne : 210 s moins le début de l'appel et sa durée, à `hors` près (fourchette).")
    print("Secours si la relance rate : au moins la réserve (garantie) ; si elle est muette d'entrée, restant - 15 s.\n")
    print("rang | motif | début (s) | perdu (s) | restant à la panne (s) | relancée ? | budget de la relance (s) | "
          "secours si relance ratée (s) | secours aujourd'hui, mesuré (s) | issue aujourd'hui")
    lignes = []
    for t in T:
        ap = t["appels"]
        k = next((i for i, x in enumerate(ap) if x.get("echec") in P.PANNES), None)
        if k is None:
            continue
        x = ap[k]
        motif = ("muet, aucun octet" if x["echec"] == "FournisseurMuet" and x.get("premier_octet_s") is None else
                 "muet en écrivant" if x["echec"] == "FournisseurMuet" else "lent")
        d0 = P.debut_appels(t)[k]
        hors = max(0.0, t["latence_s"] - (t["latences_pipeline"] or {}).get("filtre", 0.0) - sum(a["secondes"] for a in ap))
        haut = ECHEANCE - d0 - x["secondes"]
        bas = haut - hors
        r_bas, b_bas = decision(x["echec"], bas, reserve)
        r_haut, b_haut = decision(x["echec"], haut, reserve)
        sc = sum(a["secondes"] for a in ap[k + 1:])
        if r_bas == r_haut:
            rel = "oui" if r_bas else "non"
        else:
            rel = "selon hors"
        budget = f"{b_bas:.0f} à {b_haut:.0f}" if r_haut else "-"
        si_rate = (f"{reserve:.0f} au moins ; {bas - SILENCE:.0f} à {haut - SILENCE:.0f} si muette d'entrée"
                   if r_haut else f"{bas:.0f} à {haut:.0f} (pas de relance)")
        lignes.append(dict(n=t["n"], motif=motif, rel=rel, bas=bas, haut=haut))
        print(f"{t['n']} | {motif} | {d0:.0f} | {x['secondes']:.0f} | {bas:.0f} à {haut:.0f} | {rel} | {budget} | "
              f"{si_rate} | {sc:.0f} | {P.issue(t)}")
    assert len(lignes) == 22, len(lignes)
    for m in ("muet, aucun octet", "muet en écrivant", "lent"):
        g = [x for x in lignes if x["motif"] == m]
        print(f"  {m} : {len(g)} tours, relancés {sum(x['rel'] == 'oui' for x in g)}, non {sum(x['rel'] == 'non' for x in g)}, "
              f"selon hors {sum(x['rel'] == 'selon hors' for x in g)}")
    print(f"  Total : {sum(x['rel'] == 'oui' for x in lignes)} relancés sur 22 ; les lents ne le sont jamais.")
    print("  Règle de #384 pour mémoire : les 22 étaient relancés, avec tout le délai restant, sans réserve.\n")

    print("## 3. Le cas réel du 03/12 (question de contrôle de Jarvis, tour coupé à 211,6 s, secours « fiches »)\n")
    chemin = REF / "controle-trace-2026-12-03" / "journal_controle.txt"
    tour = None
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        i = ligne.find('{"route": "/v2/answer/stream"')
        if i >= 0:
            tour = json.loads(ligne[i:])
    ce = tour["cerveau"]
    k = next(i for i, x in enumerate(ce) if x.get("echec") in P.PANNES)
    x, apres = ce[k], ce[k + 1:]
    reste_panne = sum(a["secondes"] for a in apres)      # relance + secours ont consommé tout le reste du délai
    print(f"Lu dans {chemin.name} : appels {', '.join(f'{a['fournisseur']} {a['secondes']} s' + (' ' + a['echec'] if a.get('echec') else '') + (' (relance)' if a.get('relance') else '') for a in ce)}")
    print(f"Ligne `relance` du tour : {tour.get('relance')}")
    print(f"Délai restant au moment de la panne : {reste_panne:.2f} s (relance {apres[0]['secondes']} s + secours "
          f"{apres[1]['secondes']} s, coupé en {apres[1].get('echec')})")
    rel, budget = decision(x["echec"], reste_panne, reserve)
    print(f"Règle corrigée : panne {x['echec']} -> relancée : {'oui' if rel else 'non'} (lenteur : jamais) ; même muet, "
          f"budget {budget:.1f} s, sous {SILENCE:.0f} s : pas de relance non plus.")
    print(f"Secours : {reste_panne:.1f} s au lieu de {apres[1]['secondes']} s, au-dessus de la réserve de {reserve:.0f} s. "
          f"Ce que Scaleway aurait écrit dans ce temps n'est pas établi (rédaction p90 {p90:.1f} s).")


if __name__ == "__main__":
    main()
