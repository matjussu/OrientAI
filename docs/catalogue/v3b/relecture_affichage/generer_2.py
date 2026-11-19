"""V3b couche 1 : dossier FERMÉ de la contre-relecture de l'affichage (demande de Jarvis du 19/11, étape 6), sur la base
reconstruite après la fusion (bf5d8e0da77a / b3502dd143a9) et le code final. Celui qui l'écrit ne le lit pas.

    unshare -rn .venv/bin/python docs/catalogue/v3b/relecture_affichage/generer_2.py <base.sqlite> <TIRAGE.json d'hier>

Trois parties, chaque sortie écrite EN ENTIER ; le générateur échoue sur une sortie vide ou en erreur, ou si la marque
attendue manque (il ne juge rien d'autre) :
1. S-01 à S-38 : les 38 appels du 18/11 rejoués à l'identique (mêmes outils, mêmes arguments, même ordre), lus dans le
   TIRAGE.json d'hier ; les marques de la PR B d'hier gardées.
2. F-01 et suivantes : les cas forcés nommés par Jarvis (6 apprentissages R2 en essentiel, en détail et en deux
   comparaisons, emlyon au total écrit, IFM et une autre fiche au « par an » publié, les deux programmes de Rennes SB,
   une EGC Centre Est, Kedge, la recherche de Paris de la borne de 14 200, ISG, « informatique », un bloc de licences, un
   bloc de masters, une fiche de concours, une recherche de LAS en droit). Identifiants relevés le 19/11 par requête sur
   la base finale, écrits ici.
3. N-01 à N-10 : dix sorties neuves tirées avec GRAINE_2, écrite dans ce fichier et commitée avant le tirage : trois
   fiches hors couche 1 dont la sortie porte l'emploi en trois parts (une licence, un master, un BUT), une fiche à lieu à
   vérifier, deux fiches enrichies, deux fiches neuves, une recherche sur la commune d'une école neuve, une recherche par
   le nom d'une école. Une fiche tirée pour l'emploi dont la sortie ne porte pas les trois parts est passée, et la
   suivante est prise ; le nombre de fiches passées est écrit dans le tirage.
Le tirage et les marques vont hors du dossier (`<dossier>-tirage/TIRAGE.json`).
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
SORTIE = Path.home() / "projets/_orientai-ref/v3b-relecture-affichage-2"
GRAINE_2 = 20261119

R2 = ["psup_app:48138", "psup_app:48139", "psup_app:48140", "psup_app:48141", "psup_app:52974", "psup_app:53517"]
GRATUIT = "gratuit pour l'apprenti"
TOUS_CAMPUS = "tous campus de l'école confondus"


def forces() -> list[tuple[str, dict, str]]:
    from src.eval.couverture.sorties_v3b import TETE_BLOC_LICENCE, TETE_BLOC_MASTER
    out = []
    for i in R2:
        out += [("lire_fiche", {"id": i}, GRATUIT), ("lire_fiche", {"id": i, "detail": True}, GRATUIT)]
    out += [("comparer", {"ids": R2[:3]}, "prix : gratuit pour l'apprenti"), ("comparer", {"ids": R2[3:]}, "prix : gratuit pour l'apprenti")]
    out += [
        ("lire_fiche", {"id": "psup:26203"}, "en tout, toutes voies confondues"),          # emlyon, seul total écrit
        ("lire_fiche", {"id": "psup:35963"}, "ne couvre que"),                              # IFM, « par an » publié
        ("lire_fiche", {"id": "psup:31946"}, "ne couvre que"),                              # GEM, « par an » publié
        ("lire_fiche", {"id": "univ:e622e70ead2"}, TOUS_CAMPUS),                            # Rennes SB, 500 places
        ("lire_fiche", {"id": "univ:e1fc56a11bc"}, TOUS_CAMPUS),                            # Rennes SB, 350 places
        ("lire_fiche", {"id": "psup:12051"}, "Concours EGC"),                               # EGC Centre Est (UAI 0011402U)
        ("lire_fiche", {"id": "univ:e98fa0bcc5b"}, "Kedge"),                                # S-21 d'hier
        # S-20 d'hier, la borne de 14 200 (psup:35963, IFM) : marque = la ligne des bornes de l'ensemble elle-même ; l'IFM
        # n'y est plus forcément (son prix est désormais le « par an » publié, C2 du 18/11).
        ("chercher_formations", {"communes": ["Paris"]}, "(toutes, pas seulement celles listées)"),
        ("trouver_formation", {"texte": "Institut Supérieur de Gestion"}, "Institut Supérieur de Gestion"),
        ("chercher_formations", {"intitule_contient": "informatique"}, "informatique"),
        ("chercher_formations", {"types": ["licence"], "communes": ["Lyon"]}, TETE_BLOC_LICENCE),
        ("chercher_masters", {"departements": ["75"]}, TETE_BLOC_MASTER),
        ("lire_fiche", {"id": "concours:sesame"}, "concours commun"),
        ("trouver_formation", {"texte": "licence accès santé droit", "commune": "Bordeaux"}, "psup:27100"),
    ]
    return out


def neuves(con: sqlite3.Connection, rng: random.Random, o) -> tuple[list[tuple[str, dict, str | None]], dict]:
    from src.v2.pipeline import EtatConversation
    ecole = {r[0] for r in con.execute("SELECT id FROM valeur WHERE champ = 'ecole_cle'")}
    lieu = {i: c for i, c in con.execute("SELECT id, commune FROM lieu WHERE rang = 1")}
    etab = dict(con.execute("SELECT id, etablissement FROM formation"))
    out, passees = [], {}
    for typ in ("licence", "master", "but"):
        pop = sorted(r[0] for r in con.execute("SELECT DISTINCT f.id FROM formation f JOIN valeur v ON v.id = f.id "
                                                "WHERE f.type = ? AND v.champ = 'insertion' AND v.statut = 'disponible'",
                                                (typ,)) if r[0] not in ecole)
        rng.shuffle(pop)
        for n, i in enumerate(pop):
            r = o.executer("lire_fiche", json.dumps({"id": i}), EtatConversation())
            if not r.erreur and "diplômés suivis" in r.texte:
                out.append(("lire_fiche", {"id": i}, "diplômés suivis"))
                passees[typ] = n
                break
        else:
            raise SystemExit(f"aucune fiche {typ} hors couche 1 ne porte l'emploi en trois parts")
    av = sorted(r[0] for r in con.execute("SELECT id FROM lieu WHERE rang = 1 AND precision_geo = 'a_verifier'"))
    out.append(("lire_fiche", {"id": rng.choice(av)}, "lieu des cours à vérifier"))
    enrichies = sorted(i for i in ecole if not i.startswith("univ:"))
    nouvelles = sorted(i for i in ecole if i.startswith("univ:e"))
    out += [("lire_fiche", {"id": i}, None) for i in rng.sample(enrichies, 2) + rng.sample(nouvelles, 2)]
    out.append(("chercher_formations", {"communes": [lieu[rng.choice([i for i in nouvelles if i in lieu])]]}, None))
    out.append(("trouver_formation", {"texte": etab[rng.choice(nouvelles)]}, None))
    return out, passees


def main() -> None:
    base, tirage_hier = sys.argv[1], Path(sys.argv[2])
    if SORTIE.exists() and any(SORTIE.iterdir()):
        raise SystemExit(f"{SORTIE} existe déjà et n'est pas vide : rien n'est écrasé")
    from src.eval.couverture.acces import outils_servis
    from src.v2.pipeline import EtatConversation
    con = sqlite3.connect(f"file:{base}?immutable=1", uri=True)
    o = outils_servis(base)
    hier = json.loads(tirage_hier.read_text(encoding="utf-8"))["appels"]
    if len(hier) != 38:
        raise SystemExit(f"{len(hier)} appels dans le tirage d'hier, 38 attendus")
    rejeu = [(f"S-{k:02d}", a["outil"], a["arguments"], a["marque_pr_b"]) for k, a in enumerate(hier, 1)]
    forc = [(f"F-{k:02d}", n, a, m) for k, (n, a, m) in enumerate(forces(), 1)]
    nv, passees = neuves(con, random.Random(GRAINE_2), o)
    neuv = [(f"N-{k:02d}", n, a, m) for k, (n, a, m) in enumerate(nv, 1)]
    if len(neuv) != 10:
        raise SystemExit(f"{len(neuv)} sorties neuves, 10 attendues")
    tous = rejeu + forc + neuv
    SORTIE.mkdir(parents=True, exist_ok=True)
    tirage = Path(str(SORTIE) + "-tirage")
    tirage.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(__file__).with_name("CONSIGNE.md"), SORTIE / "CONSIGNE.md")
    index = ["# Contre-relecture de l'affichage, V3b couche 1 (19/11)", "", "Lire `CONSIGNE.md` d'abord. Fichiers :", ""]
    for nom_f, nom, args, marque in tous:
        r = o.executer(nom, json.dumps(args, ensure_ascii=False), EtatConversation())
        if r.erreur or not r.texte.strip():
            raise SystemExit(f"{nom_f} : sortie vide ou en erreur ({nom} {args}) : {r.texte[:120]}")
        if marque and marque not in r.texte:
            raise SystemExit(f"{nom_f} : la marque attendue manque ({nom} {args}, marque {marque!r})")
        (SORTIE / f"{nom_f}.md").write_text(f"# {nom_f}\n\nOutil : `{nom}`\n\nArguments : `{json.dumps(args, ensure_ascii=False)}`"
                                           f"\n\n## Sortie (texte que lit le modèle, en entier)\n\n```\n{r.texte}\n```\n",
                                           encoding="utf-8")
        index.append(f"- `{nom_f}.md`")
    (SORTIE / "INDEX.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    (tirage / "TIRAGE.json").write_text(json.dumps({
        "graine_neuves": GRAINE_2, "base": base, "tirage_d_hier": str(tirage_hier), "passees_pour_l_emploi": passees,
        "appels": [{"fichier": f, "outil": n, "arguments": a, "marque": m} for f, n, a, m in tous]},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    ecrits = sorted(SORTIE.glob("[SFN]-*.md"))
    if len(ecrits) != len(tous):
        raise SystemExit(f"dossier incomplet : {len(ecrits)} sorties sur {len(tous)}")
    print(json.dumps({"sorties": len(ecrits), "rejeu": len(rejeu), "forces": len(forc), "neuves": len(neuv),
                      "dossier": str(SORTIE), "tirage": str(tirage)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
