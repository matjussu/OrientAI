"""Où part le temps d'un tour, appel par appel, et rejeu sur le papier de quatre architectures (ordre 2026-12-02-2234).

Aucun appel réseau, aucun appel payant. Lit trois fichiers versionnés :
- le journal Railway du 01/12 (`results/capacite/2026-12-02-lecture-journal-01-12/journal-moteur-railway-2026-12-01.txt`,
  sha256 f424977a...dfb) : durée, réflexion, premier octet et fin de chaque appel au cerveau ;
- `questions-reliees.json` du même dossier : la question et la famille de chaque tour ;
- `attente-reliees.json` (ce dossier, produit par `extraire_attente.py`) : les phrases d'attente vues par l'élève,
  horodatées par le pont du site depuis son clic, pour 64 tours.

Usage : python3 -I ventilation.py > ventilation.txt

Définitions (toutes écrites ici pour être relues) :
- appel de recherche : appel au cerveau fini sur `tool_calls` ; appel de rédaction : fini sur `stop`.
- tour « propre » : aucun appel chez Scaleway, aucun appel perdu, pas coupé à l'échéance. Seuls ces tours servent aux
  rejeux : les autres mêlent la lenteur de l'architecture et la panne du fournisseur (traitée par l'ordre 2103).
- tour « long » : latence de 143 s ou plus (T de l'option C de #381 ; `docs/fiabilite/lot2-secours/CONCEPTION.md`).
- temps de réflexion d'un appel (estimé) : premier octet + jetons de réflexion / débit, débit = sortie / (durée -
  premier octet). Suppose un débit constant dans l'appel ; le journal ne date pas la fin de la réflexion.
- temps du texte d'un appel (estimé) : le reste de sa durée.
"""
from __future__ import annotations

import json
import re
import statistics as st
from pathlib import Path

ICI = Path(__file__).resolve().parent
LECTURE = ICI.parents[3] / "results" / "capacite" / "2026-12-02-lecture-journal-01-12"
JOURNAL = LECTURE / "journal-moteur-railway-2026-12-01.txt"
LONG_S = 143.0

# Tarifs de src/eval/battery/config.py (USD par million de jetons), repris de l'analyse du 02/12 ; cache Mistral 0,14.
PRIX_GLM = (1.4, 4.4)
PRIX_CACHE = 0.14

# Familles du 02/12 (analyse.py du lot de lecture), seule la famille « large » sert ici.
LARGES = {12, 14, 20, 59, 62, 64}


def q(v, p):
    v = sorted(v)
    if not v:
        return float("nan")
    k = (len(v) - 1) * p
    f = int(k)
    c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


def res(v, nd=1, unite=" s"):
    if not v:
        return "n=0"
    return (f"n={len(v)} med={q(v, .5):.{nd}f}{unite} p90={q(v, .9):.{nd}f}{unite} max={max(v):.{nd}f}{unite} "
            f"somme={sum(v):.{nd}f}{unite}")


def lire():
    tours = []
    for ligne in JOURNAL.open(encoding="utf-8"):
        m = re.match(r"(\S+ \S+) \[INFO\] (\{.*\})\s*$", ligne)
        if m:
            d = json.loads(m.group(2))
            if d.get("route") == "/v2/answer/stream":
                tours.append(d)
    rel = json.loads((LECTURE / "questions-reliees.json").read_text(encoding="utf-8"))
    assert len(rel) == len(tours)
    for i, (t, r) in enumerate(zip(tours, rel)):
        assert t["request_id"] == r["request_id"]
        t["n"], t["question"] = r["n"], r["question"]
        assert t["n"] == i
    att = json.loads((ICI / "attente-reliees.json").read_text(encoding="utf-8"))
    for a in att["tours"]:
        tours[a["n"]]["attente"] = a["attente"]
    return tours


def propre(t):
    return (t["secours"] == "aucun" and t["appels"]
            and all(a["fournisseur"] == "mistral" and a.get("fin") in ("tool_calls", "stop") for a in t["appels"]))


def reflexion_s(a):
    """(temps de réflexion, temps du texte) estimés d'un appel abouti."""
    actif = a["secondes"] - (a.get("premier_octet_s") or 0)
    if not a.get("sortie") or actif <= 0:
        return a["secondes"], 0.0
    debit = a["sortie"] / actif
    r = (a.get("premier_octet_s") or 0) + (a.get("raisonnement") or 0) / debit
    return min(r, a["secondes"]), max(0.0, a["secondes"] - r)


def cout_appel(a):
    e, c, s = a.get("entree") or 0, a.get("cache") or 0, a.get("sortie") or 0
    return ((e - c) * PRIX_GLM[0] + c * PRIX_CACHE + s * PRIX_GLM[1]) / 1e6


# --- classement des appels de recherche à partir des phrases d'attente -------------------------------------------------
DEBUT = re.compile(r"^(Je |J'utilise|recherche refusée)")
DECALAGE_S = 0.3   # une phrase d'outil arrive après la fin de l'appel qui l'a demandé (décalage du pont mesuré 0,6 à 2,7 s)


DEPENDANTE = re.compile(r"encore|reformule|refusée|cette |^Je lis|^Je compare|^J'utilise")


def classer_appels(t):
    """Pour chaque appel de recherche du rang 2 et plus, le genre des outils qu'il a demandés, lu dans les phrases :
    - « nouvelle » : que des recherches neuves (Je cherche X, Je retrouve « X ») après un résultat non vide : elles
      auraient PU partir avec le premier appel ;
    - « mixte » : des recherches neuves ET des suites d'un résultat ;
    - « suite » : que des suites d'un résultat : lecture ou comparaison de fiches désignées avant (Je lis, Je compare,
      J'utilise), « de cette formation », relance (« encore », « reformule »), ou appel qui suit un résultat vide ;
    - « muet » : aucune phrase rattachée (outil sans phrase : profil répété, erreur ; ou phrase manquée par le pont).
    Rattachement : une phrase de début d'outil appartient au dernier appel fini avant elle (horloge du tour : filtre +
    durées cumulées). Le résultat d'un outil (« aucune formation ne passe ces filtres ») suit son début dans l'ordre des
    phrases : il est rattaché au même appel que lui, pas à son heure, que le pont échantillonne.
    Classement mécanique par les mots de la phrase : SUPPOSÉ quant à la dépendance réelle."""
    if "attente" not in t:
        return None
    fins, c = [], t["latences_pipeline"]["filtre"]
    for a in t["appels"]:
        c += a["secondes"]
        fins.append(c)
    phrases = {k: [] for k in range(len(t["appels"]))}
    vide = {}
    k_courant = None
    for e in t["attente"]:
        if DEBUT.match(e["texte"]):
            k_courant = max((i for i, f in enumerate(fins) if f <= e["s"] - DECALAGE_S), default=None)
            if k_courant is not None:
                phrases[k_courant].append(e["texte"])
        elif k_courant is not None and re.match(r"^aucun|^0 ", e["texte"]):
            vide[k_courant] = True
    genres = []
    for k, a in enumerate(t["appels"]):
        if a["fin"] != "tool_calls" or k == 0:
            continue
        ps = [p for p in phrases[k] if not p.startswith("Je note")]
        dep = [p for p in ps if DEPENDANTE.search(p)]
        if not ps:
            g = "muet"
        elif vide.get(k - 1) or len(dep) == len(ps):
            g = "suite"
        elif dep:
            g = "mixte"
        else:
            g = "nouvelle"
        genres.append((k, g, ps))
    return genres


def main():
    T = lire()
    P = [t for t in T if propre(t)]
    ordinaires = [t for t in P if t["latence_s"] < LONG_S]
    longs = [t for t in P if t["latence_s"] >= LONG_S]
    print("# Ventilation du temps, journal du 01/12/2026, et rejeux sur le papier\n")
    print(f"Tours : {len(T)} ; propres (Mistral seul, sans panne ni coupure) : {len(P)} ; dont ordinaires (< {LONG_S:.0f} s) "
          f"{len(ordinaires)}, longs {len(longs)} ; avec phrases d'attente : {sum(1 for t in P if 'attente' in t)}")
    print(f"Tours non propres (bascule, appel perdu ou coupure), hors rejeux : {len(T) - len(P)}")
    print(f"Questions larges (famille du 02/12) parmi les propres : {sorted(t['n'] for t in P if t['n'] in LARGES)}")

    print("\n## 1. Le tour : latence, nombre d'appels, part de chaque poste\n")
    for nom, G in (("ordinaires", ordinaires), ("longs", longs)):
        lat = [t["latence_s"] for t in G]
        print(f"### Tours {nom}\n")
        print("Latence :", res(lat))
        print("Appels au cerveau par tour :", res([len(t["appels"]) for t in G], 0, ""))
        print("Appels de recherche par tour :", res([sum(a["fin"] == "tool_calls" for a in t["appels"]) for t in G], 0, ""))
        print("Outils exécutés par tour :", res([t["outils"] for t in G], 0, ""))
        rech = [a for t in G for a in t["appels"] if a["fin"] == "tool_calls"]
        red = [a for t in G for a in t["appels"] if a["fin"] == "stop"]
        n_rech = sum(1 for t in G for a in t["appels"] if a["fin"] == "tool_calls")
        print(f"Outils par appel de recherche (outils du tour / appels de recherche du tour, sommés) : "
              f"{sum(t['outils'] for t in G) / max(1, n_rech):.2f}")
        tot = sum(lat)
        filtre = sum(t["latences_pipeline"]["filtre"] for t in G)
        t_rech = sum(a["secondes"] for a in rech)
        t_red = sum(a["secondes"] for a in red)
        r_rech = sum(reflexion_s(a)[0] for a in rech)
        r_red = sum(reflexion_s(a)[0] for a in red)
        reste = tot - filtre - t_rech - t_red
        print(f"Somme des latences {tot:.0f} s : filtre {100 * filtre / tot:.1f} % ; appels de recherche "
              f"{100 * t_rech / tot:.1f} % (dont réflexion estimée {100 * r_rech / tot:.1f} %) ; rédaction "
              f"{100 * t_red / tot:.1f} % (dont réflexion estimée {100 * r_red / tot:.1f} %, texte "
              f"{100 * (t_red - r_red) / tot:.1f} %) ; reste (outils, vérificateur, réseau) {100 * reste / tot:.1f} %")
        print("Durée d'un appel de recherche :", res([a["secondes"] for a in rech]))
        print("Durée d'une rédaction :", res([a["secondes"] for a in red]))
        print("Réflexion / sortie, recherche (jetons) :", res([a["raisonnement"] / a["sortie"] for a in rech if a["sortie"]], 3, ""))
        print("Réflexion / sortie, rédaction (jetons) :", res([a["raisonnement"] / a["sortie"] for a in red if a["sortie"]], 3, ""))
        print("Temps du texte de la rédaction (estimé) :", res([reflexion_s(a)[1] for a in red]))
        print("Premier octet, rédaction :", res([a["premier_octet_s"] for a in red]))
        print("Jetons de sortie, rédaction :", res([a["sortie"] for a in red], 0, ""))
        print("Jetons de texte (hors réflexion), rédaction :", res([a["sortie"] - a["raisonnement"] for a in red], 0, ""))
        print()

    print("## 2. Par rang d'appel (tours propres)\n")
    for rang in range(6):
        A = [t["appels"][rang] for t in P if len(t["appels"]) > rang]
        if not A:
            continue
        fins = {f: sum(a["fin"] == f for a in A) for f in ("tool_calls", "stop")}
        print(f"rang {rang + 1} : {fins} ; durée {res([a['secondes'] for a in A])} ; réflexion/sortie med "
              f"{q([a['raisonnement'] / a['sortie'] for a in A if a['sortie']], .5):.3f}")

    print("\n## 3. Recherches en série : qu'aurait-on pu lancer avec le premier appel ?\n")
    genres_tot, exemples = {}, {}
    duree_genre = {}
    for t in P:
        g = classer_appels(t)
        if g is None:
            continue
        for k, genre, ps in g:
            genres_tot[genre] = genres_tot.get(genre, 0) + 1
            duree_genre.setdefault(genre, []).append(t["appels"][k]["secondes"])
            exemples.setdefault(genre, []).append(f"n={t['n']} appel {k + 1} ({t['appels'][k]['secondes']:.1f} s) : "
                                                 + " | ".join(p[:70] for p in ps))
    print("Appels de recherche de rang 2 et plus, tours propres avec phrases, par genre :")
    for genre in ("nouvelle", "mixte", "suite", "muet"):
        print(f"  {genre} : {genres_tot.get(genre, 0)} appels ; durée {res(duree_genre.get(genre, []))}")
    for genre in ("nouvelle", "mixte", "suite", "muet"):
        print(f"\n  Tous les appels « {genre} » (relecture du classement) :")
        for x in exemples.get(genre, []):
            print("   ", x)

    print("\n## 3 bis. Les questions larges et les tours longs non propres, appel par appel\n")
    for t in T:
        if t["n"] in LARGES or (not propre(t) and t["latence_s"] >= LONG_S):
            seq = " ; ".join(f"{a['fournisseur'][:3]} {a['secondes']:.0f}s {a.get('fin') or a.get('echec') or a.get('motif') or '?'}"
                             + (f" r{a['raisonnement']}/{a['sortie']}" if a.get("sortie") else "") for a in t["appels"])
            print(f"n={t['n']}{' (large)' if t['n'] in LARGES else ''} {t['latence_s']:.0f} s, outils {t['outils']}, "
                  f"secours {t['secours']} : {seq}")

    print("\n## 4. Rejeux sur le papier (tours propres)\n")
    print("Chaque rejeu retire ou raccourcit des appels MESURÉS ; il suppose que les appels gardés durent ce qu'ils ont duré\n"
          "et que la réponse ne change pas. Ce sont des bornes, pas des prédictions.\n")

    def rejeu(nom, f, G):
        avant = [t["latence_s"] for t in G]
        apres = [f(t) for t in G]
        gains = [a - b for a, b in zip(avant, apres)]
        return (f"{nom} : latence med {q(avant, .5):.1f} -> {q(apres, .5):.1f} s ; p90 {q(avant, .9):.1f} -> "
                f"{q(apres, .9):.1f} s ; gain med {q(gains, .5):.1f} s, p90 {q(gains, .9):.1f} s")

    def sans_appels(t, garder):
        return t["latence_s"] - sum(a["secondes"] for k, a in enumerate(t["appels"]) if not garder(t, k, a))

    def a_nouvelle(t):
        g = classer_appels(t) or []
        return {k for k, genre, _ in g if genre == "nouvelle"}

    def a_nouvelle_ou_mixte(t):
        g = classer_appels(t) or []
        return {k for k, genre, _ in g if genre in ("nouvelle", "mixte")}

    def lecture_pure(t):
        """Appels de rang 2+ dont toutes les phrases sont « Je lis » (lecture de fiches désignées par le résultat d'avant)."""
        return {k for k, genre, ps in (classer_appels(t) or [])
                if ps and all(p.startswith("Je lis") for p in ps)}

    def premier_mot(t):
        """Latence jusqu'au premier mot si le texte de la dernière rédaction partait au fil de l'eau."""
        a = t["appels"][-1]
        return t["latence_s"] - reflexion_s(a)[1] if a["fin"] == "stop" else t["latence_s"]

    def chercheur_rapide(t):
        """Chaque appel de recherche ne garde que son temps hors réflexion, plus 1 s (filtre mesuré : 0,63 s médian)."""
        return t["latence_s"] - sum(max(0.0, a["secondes"] - (reflexion_s(a)[1] + 1.0))
                                    for a in t["appels"] if a["fin"] == "tool_calls")

    archis = [
        ("A haut (toutes les recherches de rang 2+ parties avec le 1er appel)",
         lambda t: sans_appels(t, lambda t, k, a: not (k > 0 and a["fin"] == "tool_calls"))),
        ("A bas (seules les recherches « nouvelles » parties avec le 1er appel)",
         lambda t: sans_appels(t, lambda t, k, a: k not in a_nouvelle(t))),
        ("A milieu (recherches « nouvelles » et « mixtes » parties avec le 1er appel)",
         lambda t: sans_appels(t, lambda t, k, a: k not in a_nouvelle_ou_mixte(t))),
        ("A' (fiches lues par le code avec le résultat : appels « Je lis » seuls retirés)",
         lambda t: sans_appels(t, lambda t, k, a: k not in lecture_pure(t))),
        ("B (un seul aller-retour : aucune recherche par le modèle, rédaction seule)",
         lambda t: sans_appels(t, lambda t, k, a: a["fin"] != "tool_calls")),
        ("C (premier mot : texte de la rédaction au fil de l'eau ; fin inchangée)", premier_mot),
        ("D (recherches choisies par un modèle sans réflexion, rédaction inchangée)", chercheur_rapide),
    ]
    for nom, G in (("ordinaires", ordinaires), ("longs", longs), ("tous propres", P)):
        print(f"### Tours {nom} (n={len(G)})")
        for titre, f in archis:
            print("  " + rejeu(titre, f, G))
        print()

    print("## 5. Coût des appels retirés (tours propres, tarifs de config.py, cache au tarif cache)\n")
    cout_tour = [sum(cout_appel(a) for a in t["appels"]) for t in P]
    c_rech2 = [sum(cout_appel(a) for k, a in enumerate(t["appels"]) if k > 0 and a["fin"] == "tool_calls") for t in P]
    c_rech = [sum(cout_appel(a) for a in t["appels"] if a["fin"] == "tool_calls") for t in P]
    print(f"Coût du cerveau par tour : med {q(cout_tour, .5):.4f} USD, somme {sum(cout_tour):.3f}")
    print(f"Part des recherches de rang 2+ : {100 * sum(c_rech2) / sum(cout_tour):.1f} % ; de toutes les recherches : "
          f"{100 * sum(c_rech) / sum(cout_tour):.1f} %")
    prix_small = (0.15, 0.6)   # mistral-small-2603, tarifs de config.py (analyse.py du 02/12)
    c_d = [sum(cout_appel(a) for a in t["appels"] if a["fin"] != "tool_calls")
           + sum(((a.get("entree") or 0) * prix_small[0] + ((a.get("sortie") or 0) - (a.get("raisonnement") or 0))
                  * prix_small[1]) / 1e6 for a in t["appels"] if a["fin"] == "tool_calls") for t in P]
    print(f"D (recherches par mistral-small, même entrée sans cache, sortie sans réflexion) : coût du cerveau par tour med "
          f"{q(c_d, .5):.4f} USD, somme {sum(c_d):.3f} ({100 * (sum(c_d) / sum(cout_tour) - 1):+.1f} %)")
    entree_red = [t["appels"][-1]["entree"] for t in P if t["appels"][-1]["fin"] == "stop"]
    print("Entrée de la rédaction (jetons) :", res(entree_red, 0, ""))


if __name__ == "__main__":
    main()
