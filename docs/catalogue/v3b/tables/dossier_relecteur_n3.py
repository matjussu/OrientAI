"""V3b couche 1 : dossier FERMÉ du relecteur indépendant pour la ligne InserSup des 144 entrées en cours d'études
(demande de Jarvis du 18/11). Sources seules, jamais le verdict ; verdicts de Claudette 2 dans un dossier à part.

Échantillon, graine 20261120 (écrite avant le tirage) : 8 lignes « lieu », 8 « école certificatrice », 4 « aucune » qui
ont des candidates, 3 « non établi », plus deux TÉMOINS non signalés dont la seule réponse juste est « aucune » :
- une ligne InserSup d'un AUTRE DIPLÔME du même UAI : Rennes School of Business, « Diplôme supérieur en analyse,
  intelligence et sécurité des données » (AF.133790), dont les quatre lignes du même UAI portent d'autres diplômes ;
- une ligne d'une AUTRE ÉCOLE : ISC Paris à Orléans, « Diplôme d'études avancées en management international »
  (AF.18542), dont la seule candidate est le diplôme de même titre de l'ESCP.
L'ordre des fichiers est mélangé avec la même graine.
"""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
SORTIE = Path.home() / "projets/_orientai-ref/v3b-relecture-insersup-144-2026-11-18"
VERDICTS = Path.home() / "projets/_orientai-ref/v3b-relecture-insersup-144-2026-11-18-verdicts-claudette2"
GRAINE = 20261120
TEMOINS = ["AF.133790|0352305R", "AF.18542|0451779P"]


def main() -> None:
    import sys
    # `--refaire I-06,I-21` : réécrit seulement ces fichiers (même tirage, même numérotation), jamais REPONSES.md ni
    # le fichier des verdicts. Défaut du 18/11 : la liste des candidates était coupée à 10 lignes et la ligne retenue
    # pouvait être cachée (I-06, I-21, I-23) ; plus aucune coupe.
    refaire = set(sys.argv[sys.argv.index("--refaire") + 1].split(",")) if "--refaire" in sys.argv else None
    if refaire is None and SORTIE.exists() and any(SORTIE.iterdir()):
        raise SystemExit(f"{SORTIE} existe déjà et n'est pas vide : rien n'est écrasé")
    SORTIE.mkdir(parents=True, exist_ok=True)
    VERDICTS.mkdir(parents=True, exist_ok=True)
    prop = {x["cle"]: x for x in json.loads((ICI / "proposition_insersup_n3.json").read_text(encoding="utf-8"))["lignes"]}
    with open(DEPOT / "data/reference/v3b_insersup_n3.csv", encoding="utf-8") as f:
        table = {r["cle"]: r for r in csv.DictReader(f, delimiter=";")}
    actions = {x["cle"]: x for x in json.loads((DEPOT / "data/reference/v3b_actions.json").read_text(encoding="utf-8"))["lignes"]}
    for t in TEMOINS:
        if table[t]["statut"] != "aucune":
            raise SystemExit(f"témoin {t} : verdict {table[t]['statut']}, attendu aucune")
    rng = random.Random(GRAINE)
    pris: list[str] = []

    def tirer(statut: str, n: int, avec_cand: bool = False) -> None:
        pool = sorted(k for k, r in table.items() if r["statut"] == statut and k not in TEMOINS
                      and (not avec_cand or prop[k]["candidates"]))
        pris.extend(rng.sample(pool, min(n, len(pool))))
    tirer("lieu", 8)
    tirer("ecole_certificatrice", 8)
    tirer("aucune", 4, avec_cand=True)
    tirer("non_etabli", 3)
    ech = pris + TEMOINS
    rng.shuffle(ech)
    index = ["# Relecture indépendante : ligne InserSup des entrées en cours d'études (V3b couche 1, 18/11/2026)", "",
             "Chaque fichier `I-*.md` décrit un diplôme d'école préparé dans un lieu (Onisep, RNCP) et les lignes InserSup "
             "candidates (insertion des diplômés, couples établissement et diplôme). Question : quelle ligne InserSup "
             "porte CE diplôme, dans CETTE école ? Réponses possibles : une ligne (dire laquelle et sa portée : même lieu, "
             "ou même école à un autre UAI), « aucune », ou « non départagé » (plusieurs lignes possibles, ou un lien que "
             "rien d'écrit ne fait). Une ligne d'un autre diplôme, ou d'une autre école, n'est jamais la bonne. Ne devine "
             "pas : sans preuve écrite dans les sources du fichier, « non départagé ». Tu n'as accès ni au dépôt OrientIA "
             "ni à des tables déjà écrites. Réponds dans `REPONSES.md`, un bloc par fichier, avec les champs qui te font "
             "conclure.", "", "## Fichiers", ""]
    verdicts = ["# Verdicts de Claudette 2 (à ne PAS donner au relecteur)", "",
                f"Graine {GRAINE}. Témoins glissés : {', '.join(TEMOINS)} (réponse juste : aucune).", ""]
    for i, k in enumerate(ech, 1):
        x, a = prop[k], actions[k]
        l = [f"# I-{i:02d}", "", "## Diplôme et lieu (Onisep, RNCP)", "",
             f"- formation (Onisep) : {x['intitule_onisep']}", f"- lieu : {x['lieu']} ; UAI {x['uai']} ; {x['commune']}",
             f"- on y entre à bac+{a['entree_bac_plus']}, pour {a['duree_ans']} ans ; on en sort à bac+{x['sortie']}",
             f"- fiche RNCP {x['rncp']} : « {x['rncp_intitule']} » ; type : {x['rncp_type']}",
             f"- certificateurs RNCP : {'; '.join(x['certificateurs'])}",
             f"- UAI connus des certificateurs (structures Onisep, par SIREN) : {', '.join(x['uais_certificateurs']) or 'aucun'}",
             "", "## Lignes InserSup candidates (même UAI, ou titre ou sigle commun)", ""]
        cands = sorted(x["candidates"], key=lambda c: (not c["meme_uai"], c["uai"], c["diplome"]))
        l += [f"- UAI {c['uai']} ({c['uo_lib']}), code {c['diplome']} : « {c['libelle']} » ; types {', '.join(c['types'])} ; "
              f"promotions {', '.join(c['promos'])}" for c in cands] or ["- aucune"]
        l.append(f"({len(cands)} lignes candidates, toutes listées)")
        l += ["", "## Question", "", "Quelle ligne InserSup porte ce diplôme dans cette école (laquelle, portée) ? Ou "
              "« aucune », ou « non départagé ». Preuves écrites."]
        r0 = table[k]
        if r0["insersup_diplome"] and f"code {r0['insersup_diplome']}" not in "\n".join(l):
            # Le générateur échoue si la ligne retenue n'est pas visible (leçon du 18/11, B527).
            raise SystemExit(f"I-{i:02d} : ligne retenue {r0['insersup_diplome']} invisible dans le fichier")
        if refaire is None or f"I-{i:02d}" in refaire:
            (SORTIE / f"I-{i:02d}.md").write_text("\n".join(l) + "\n", encoding="utf-8")
        index.append(f"- `I-{i:02d}.md`")
        r = table[k]
        verdicts.append(f"- I-{i:02d} = {k}{' (TÉMOIN)' if k in TEMOINS else ''} : {r['statut']} {r['insersup_uai']} "
                        f"{r['insersup_diplome']} ; motif : {r['motif']}")
    if refaire is not None:
        print(json.dumps({"refaits": sorted(refaire)}, ensure_ascii=False))
        return
    (SORTIE / "INDEX.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    (VERDICTS / "VERDICTS-claudette2.md").write_text("\n".join(verdicts) + "\n", encoding="utf-8")
    print(json.dumps({"fichiers": len(ech), "dossier": str(SORTIE), "verdicts": str(VERDICTS)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
