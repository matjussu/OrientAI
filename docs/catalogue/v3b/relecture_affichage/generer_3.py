"""V3b couche 1 : dossier FERMÉ de vérification BORNÉE (dossier -3, demande de Jarvis du 19/11 après-midi), sur la base
reconstruite l'après-midi (4e7f5b8c6378 / d0430277a98e) et le code final. Dernière passe de relecture avant le banc, sur
les cinq points de la contre-relecture seulement (CONSIGNE-3.md). Celui qui l'écrit ne le lit pas.

    unshare -rn .venv/bin/python docs/catalogue/v3b/relecture_affichage/generer_3.py <base.sqlite> <TIRAGE.json du -2>

Sorties, chacune écrite EN ENTIER ; le générateur échoue sur une sortie vide ou en erreur, si une marque attendue manque,
si une marque interdite paraît, ou si le contrôle de porte (sorties_v3b.niveaux_sous_porte) rougit :
- point 1 : F-15 (emlyon) rejouée, et deux autres des 22 fiches dont une case « sur titres » nomme une banque (tirées) ;
- point 2 : N-07 et N-08 rejouées, et quatre autres des 21 fiches dont la porte n'est pas le début du programme, dont
  la seule sans case à son niveau, une qui écarte la ligne d'un autre programme, deux autres (tirées) ;
- point 3 : six des 26 sorties du -2 qui portaient « plus haut sur la fiche » (dont F-09 et S-19, à places Parcoursup
  « non disponible ») ;
- point 4 : trois des 13 sorties du -2 qui portaient « aucune source d'insertion par formation rattachée » ;
- point 5 : S-06, F-16, F-17 (total partiel), S-21 (« le même nombre »), F-13, F-14 (comparer), F-25 (borne de Lyon) ;
- dix fiches à places tirées avec GRAINE_3, écrite dans ce fichier et commitée avant le tirage.
Les sorties du -2 sont rejouées par leur appel (TIRAGE.json du -2), sous leur nom d'origine. Tirage et marques hors du
dossier (`<dossier>-tirage/TIRAGE.json`).
"""
from __future__ import annotations

import json
import random
import shutil
import sqlite3
import sys
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(DEPOT))
import os  # noqa: E402
# V3B_SORTIE : régénérer ailleurs pour une comparaison à l'octet (B585, 19/11), sans toucher au dossier relu.
SORTIE = Path(os.environ.get("V3B_SORTIE") or Path.home() / "projets/_orientai-ref/v3b-relecture-affichage-3")
GRAINE_3 = 20261120

PLUS_HAUT = ["S-05", "S-08", "S-12", "F-09", "S-19", "N-05"]
INSERTION = ["S-04", "S-36", "N-06"]
POINT_5 = ["S-06", "F-16", "F-17", "S-21", "F-13", "F-14", "F-25"]
R4 = "aucune statistique d'insertion publiée n'est rattachée à cette formation"
MARQUES = {   # (attendues, interdites) des sorties rejouées
    "F-15": (["Concours SESAME : 584 places"], ["admission sur titres (concours propre de l'école) : 584"]),
    "N-07": ([], []), "N-08": ([], []),
    **{n: ([], ["plus haut sur la fiche"]) for n in PLUS_HAUT},
    **{n: ([R4], ["aucune source d'insertion par formation rattachée"]) for n in INSERTION},
    "S-06": (["(selon l'Onisep, tarif", "ne couvre que"], ["l'Onisep  tarif"]),
    "F-16": (["(selon l'Onisep, tarif", "ne couvre que"], ["l'Onisep  tarif"]),
    "F-17": (["(selon l'Onisep, tarif", "ne couvre que"], ["l'Onisep  tarif"]),
    "S-21": (["les deux cases du document portent le même nombre"], ["; le même nombre)"]),
    "F-13": (["voir le prix de l'école ci-dessous", "prix : gratuit pour l'apprenti"], []),
    "F-14": (["voir le prix de l'école ci-dessous", "prix : gratuit pour l'apprenti"], []),
    "F-25": (["privées sans coût publié, hors du compte"], []),
}


def tirer(con: sqlite3.Connection, rng: random.Random) -> tuple[list[tuple], dict]:
    from src.v2 import rendu_v3b as R
    pl = {i: json.loads(t) for i, t in con.execute("SELECT id, valeur_texte FROM valeur WHERE champ = 'ecole_places_2026' "
                                                    "AND valeur_texte IS NOT NULL")}
    po = dict(con.execute("SELECT id, valeur_texte FROM valeur WHERE champ = 'ecole_porte'"))
    en = dict(con.execute("SELECT id, valeur_texte FROM valeur WHERE champ = 'ecole_entree'"))
    porte = {i: R.porte_de_la_fiche(po.get(i), en.get(i)) for i in pl}
    # Cases à banque GARDÉES pour la porte de la fiche (point 2 : une case d'avant la porte est écartée, à raison).
    garde = {i: R.places_de_la_porte([dict(x) for x in v], porte[i])[0] for i, v in pl.items()}
    banque = sorted(i for i in pl if i != "psup:26203" and any(
        p.get("colonne") in R.ANNEE and R.est_banque(p) for p in garde[i]))
    decal = {i: p for i, p in porte.items() if p and pl[i][0].get("debut_programme") not in (None, R.PORTE_BAC[p])}
    deja = {"univ:ea785331ae9", "univ:ed51197bc4e"}                      # N-07, N-08 du -2
    phr = {i: R.places_de_la_porte([dict(x) for x in pl[i]], p) for i, p in decal.items() if i not in deja}
    sans = sorted(i for i, (g, _) in phr.items() if not g)
    autre_prog = sorted(i for i, (g, f) in phr.items() if g and f and "autre programme" in f)
    reste = sorted(i for i in phr if i not in sans and i not in autre_prog)
    choix_b = rng.sample(banque, 2)
    choix_p = sans[:2] + rng.sample(autre_prog, 1) + rng.sample(reste, 4 - len(sans[:2]) - 1)
    marque_b = {i: [f"{R._lib(p)} : {p['nombre']} places" for p in garde[i]
                    if p.get("colonne") in R.ANNEE and R.est_banque(p)][:1] for i in choix_b}
    autres = sorted(set(pl) - set(choix_b) - set(choix_p) - deja - {"psup:26203"})
    choix_t = rng.sample(autres, 10)
    appels = ([(f"B-{k:02d}", "lire_fiche", {"id": i}, (marque_b[i], [])) for k, i in enumerate(choix_b, 1)]
              + [(f"P-{k:02d}", "lire_fiche", {"id": i}, (["aucune place pour cette entrée"] if i in sans else
                                                          ["L'école a aussi un autre programme"] if i in autre_prog else [], []))
                 for k, i in enumerate(choix_p, 1)]
              + [(f"T-{k:02d}", "lire_fiche", {"id": i}, ([], [])) for k, i in enumerate(choix_t, 1)])
    return appels, {"banques": len(banque), "decalees": len(decal), "sans_case": len(sans),
                    "autre_programme": len(autre_prog), "porte": porte}


def main() -> None:
    base, tirage_2 = sys.argv[1], Path(sys.argv[2])
    if SORTIE.exists() and any(SORTIE.iterdir()):
        raise SystemExit(f"{SORTIE} existe déjà et n'est pas vide : rien n'est écrasé")
    from src.eval.couverture.acces import outils_servis
    from src.v2 import sorties_v3b as S
    from src.v2.pipeline import EtatConversation
    con = sqlite3.connect(f"file:{base}?immutable=1", uri=True)
    o = outils_servis(base)
    du_2 = {a["fichier"]: a for a in json.loads(tirage_2.read_text(encoding="utf-8"))["appels"]}
    rejeu = [(n, du_2[n]["outil"], du_2[n]["arguments"], MARQUES[n]) for n in
             ["F-15", "N-07", "N-08"] + PLUS_HAUT + INSERTION + POINT_5]
    tires, info = tirer(con, random.Random(GRAINE_3))
    tous = rejeu + tires
    SORTIE.mkdir(parents=True, exist_ok=True)
    tirage = Path(str(SORTIE) + "-tirage")
    tirage.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(__file__).with_name("CONSIGNE-3.md"), SORTIE / "CONSIGNE.md")
    index = ["# Vérification bornée de l'affichage, V3b couche 1 (19/11, dossier 3)", "",
             "Lire `CONSIGNE.md` d'abord. Fichiers :", ""]
    for nom_f, nom, args, (attendues, interdites) in tous:
        r = o.executer(nom, json.dumps(args, ensure_ascii=False), EtatConversation())
        if r.erreur or not r.texte.strip():
            raise SystemExit(f"{nom_f} : sortie vide ou en erreur ({nom} {args}) : {r.texte[:120]}")
        manque = [m for m in attendues if m not in r.texte]
        paru = [m for m in interdites if m in r.texte]
        porte = info["porte"].get(args.get("id")) if nom == "lire_fiche" else None
        sous = S.niveaux_sous_porte(r.texte, porte)
        if manque or paru or sous:
            raise SystemExit(f"{nom_f} ({nom} {args}) : marques manquantes {manque}, interdites {paru}, porte {sous[:1]}")
        (SORTIE / f"{nom_f}.md").write_text(f"# {nom_f}\n\nOutil : `{nom}`\n\nArguments : `{json.dumps(args, ensure_ascii=False)}`"
                                           f"\n\n## Sortie (texte que lit le modèle, en entier)\n\n```\n{r.texte}\n```\n",
                                           encoding="utf-8")
        index.append(f"- `{nom_f}.md`")
    (SORTIE / "INDEX.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    (tirage / "TIRAGE.json").write_text(json.dumps({
        "graine": GRAINE_3, "base": base, "tirage_du_2": str(tirage_2),
        "populations": {k: v for k, v in info.items() if k != "porte"},
        "appels": [{"fichier": f, "outil": n, "arguments": a, "attendues": m[0], "interdites": m[1]}
                   for f, n, a, m in tous]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    ecrits = sorted(SORTIE.glob("[SFNBPT]-*.md"))
    if len(ecrits) != len(tous):
        raise SystemExit(f"dossier incomplet : {len(ecrits)} sorties sur {len(tous)}")
    print(json.dumps({"sorties": len(ecrits), "dossier": str(SORTIE), "tirage": str(tirage),
                      "populations": {k: v for k, v in info.items() if k != "porte"}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
