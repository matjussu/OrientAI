"""Lot rendu propre, phase 1 (ordre 2026-10-12-1535) : défauts de forme visibles par l'élève, comptés sur les archives,
et leur cause établie par l'étage où ils apparaissent.

Lecture seule, hors ligne, aucun appel au modèle :

    PYTHONPATH=. python docs/couverture/rendu/mesures/mesure_rendu.py --sortie docs/couverture/rendu/mesures/mesure_rendu.json

Périmètre : les tours du cerveau v2 (version `v2*`) de `results/`, trois formats (`archives.py`). Les étages connus d'un
tour, du modèle à l'élève :
    brouillon final (`brouillons[-1]`, texte du modèle)
      -> nettoyage (`Pipeline._nettoyer` : phrases retirées)        = `brute` (`reponse_citee`)
      -> rendu des citations `[[s-...]]` / `[[f-...]]` en sources  = `designee` (multiversion seulement)
      -> retrait des marqueurs de désignation `[[psup:...]]`        = `rendu` (ce que l'élève lit)
La cause d'un défaut est l'étage où il apparaît : présent dans le brouillon = modèle (ou donnée si la chaîne vient d'une
sortie d'outil) ; absent du brouillon, présent après nettoyage = nettoyage ; absent avant le rendu = rendu.

Règles de détection (écrites avant le compte, une par défaut ; témoins positifs exigés en fin de script) :
- TROU_DESIGNATION (B28, B40, B51) : un groupe de marqueurs de désignation en position de nom, c'est-à-dire que le texte
  qui le précède sur la ligne ne se termine pas par un mot porteur de nom (fin de ligne vide ou puce, ponctuation
  ouvrante ou de liste `( : , ; — –`, ou mot-outil `et ou c'est est sont de du des à au aux en la le les l' d' ici voici
  dont par pour sur dans entre avec chez exemple comme notamment soit`) ET que le texte qui le suit ne commence pas par un nom (majuscule, `**` puis
  majuscule, ou guillemet). Retirer le marqueur laisse alors un trou. Un groupe coordonné à un groupe en position de
  nom (« [[a]] et [[b]] », « [[a]] (5 places), [[b]] ») l'est aussi. Lu sur `brute` (ou le brouillon final).
- PONCTUATION_CITATIONS (B52) : deux marqueurs de citation (ou de désignation) séparés par `,` ou `;` (le rendu les
  retire un par un et garde le séparateur).
- SIGNATURES DU RENDU, lues sur le texte affiché (tous formats, y compris l'API sans brouillon) :
  `parenthese_creuse` `\\(\\s*(?:et|ou|,|;)?\\s*\\)` ou `\\s(?:et|ou)\\s*\\)` ;
  `phrase_creuse` `\\b(?:c'est|est ici|voici)\\s*[.;,]` ou `:\\s*[.;,]` ;
  `ponctuation_orpheline` `[,;]\\s*[,;.]` ou `\\(\\s*[,;]` (hors nombres) ;
  `liste_sans_libelle` `:\\s*\\(\\d+ places`, ligne de liste qui commence par `(chiffre` ou par `:`.
- SOURCES_DOUBLEES (B20) : « Sources : » plus d'une fois en tête de ligne, ou plus d'une phrase « se limite aux
  formations de ma base » (celle du code, `PHRASE_LISTE_LIMITEE`, ou une variante écrite par le modèle).
- DESIGNATION_INVALIDE (B21) : marqueur de désignation dont l'identifiant n'a été rendu par aucun outil de la
  conversation jusqu'à ce tour (`designations_invalides` de la trace, sinon recalculé sur les `ids_rendus` archivés).
- LIBELLE_BRUT (B65, B69) : forme interne recopiée dans le texte affiché : le libellé de ligne de prédécesseur de la
  base (`prédécesseur du X, dernière session en N ; arrêté du`), `étape B-1` ou `base C`, identifiant (`psup:`, `mm:`,
  `s-xxxxxxxx`, `[[`). « prédécesseur » seul est du français correct (« son prédécesseur, le BTS SN ») : non compté.
Doublons : un tour copié à l'identique dans un autre fichier (copies pour le juge) n'est compté qu'une fois (version,
question, rang, texte affiché).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archives  # noqa: E402

from src.v2 import designation as des  # noqa: E402
from src.v2.verificateur import PHRASE_LISTE_LIMITEE  # noqa: E402

_ID_DES = r"(?:psup|psup_app|mm):[A-Za-z0-9_.-]+"
_ID_CIT = r"[A-Za-z0-9][A-Za-z0-9_.:-]*"
GROUPE_DES = des.GROUPE
CIT = re.compile(rf"\[\[({_ID_CIT})\]\]")
MOTS_OUTILS = {"et", "ou", "c'est", "est", "sont", "de", "du", "des", "à", "au", "aux", "en", "la", "le", "les", "l'",
               "d'", "ici", "voici", "dont", "par", "pour", "sur", "dans", "entre", "avec", "chez", "c’est", "l’", "d’",
               "exemple", "comme", "notamment", "soit"}
# Entre deux groupes coordonnés : rien, ou une parenthèse de chiffres, puis « , », « ; », « et » ou « ou ».
_COORD = re.compile(r"^(?:\s*\([^()\n]*\))?\s*(?:,|;|\bet\b|\bou\b)\s*$")
_PUCE = re.compile(r"^\s*(?:[-*•]|\d+[.)]|#+|>|\|)?\s*(?:\*\*)?\s*$")

SIGNATURES = {
    "parenthese_creuse": re.compile(r"\(\s*(?:et|ou|,|;)?\s*\)|\s(?:et|ou)\s*\)"),
    "phrase_creuse": re.compile(r"\b(?:c'est|c’est|est ici|voici)\s*[.;,]|:\s*[.;,]"),
    "ponctuation_orpheline": re.compile(r"(?<!\d)[,;]\s*[,;.](?!\d)|\(\s*[,;]"),
    "liste_sans_libelle": re.compile(r":\s*\(\d+ places|^\s*[-*•]\s*(?:\(\d|:)", re.M),
}
JARGON = {
    "libelle_predecesseur": re.compile(r"pr[ée]d[ée]cesseur du [^\n]{0,160}?;\s*arr[êe]t[ée] du"),
    "etape_interne": re.compile(r"[ée]tape B-?1|\bbase C\b"),
    "identifiant": re.compile(rf"\b{_ID_DES}|\bs-[0-9a-f]{{8}}\b|\[\[|\]\]"),
}
_SOURCES = re.compile(r"^Sources\s*:", re.M)
# La phrase de limite du code (`PHRASE_LISTE_LIMITEE`) ou sa variante écrite par le modèle au 2e tour (rebanc du 08/10,
# P1 N4.2 : « les fiches Onisep en citent d'autres (12 pour domoticien, ...) »).
_LIMITE = re.compile(r"se limite aux formations de ma base", re.I)
assert _LIMITE.search(PHRASE_LISTE_LIMITEE), "la phrase de limite du code a changé : règle B20 à revoir"


def trous_designation(texte: str) -> list[str]:
    """Groupes de marqueurs de désignation en position de nom : le contexte gauche, avec le marqueur."""
    out = []
    for lg in (texte or "").split("\n"):
        for m in groupes_en_position_de_nom(lg):
            out.append((lg[max(0, m.start() - 50):m.end() + 30]).strip())
    return out


def groupes_en_position_de_nom(lg: str) -> list[re.Match]:
    """Groupes de la ligne en position de nom (`position_de_nom`), plus ceux qui leur sont coordonnés : dans « Versailles
    [[a]] et [[b]] », [[b]] tient la place d'un nom, donc [[a]] aussi (rebanc prépas, E3)."""
    ms = list(GROUPE_DES.finditer(lg))
    pris = [position_de_nom(lg, m) for m in ms]
    for k in range(len(ms) - 1, 0, -1):
        if pris[k] and not pris[k - 1] and _COORD.match(lg[ms[k - 1].end():ms[k].start()]):
            pris[k - 1] = True
    return [m for m, p in zip(ms, pris) if p]


def position_de_nom(lg: str, m: re.Match) -> bool:
    """Le groupe `m` de la ligne `lg` tient la place d'un nom : rien de nominal à sa gauche ni à sa droite."""
    gauche = lg[:m.start()].rstrip()
    if gauche.endswith(("**", "»", "\"", ")")) and not _PUCE.match(gauche):
        return False
    if re.match(r"(?:\*\*)?\s*[«\"A-ZÀ-Ý]", lg[m.end():].lstrip()):
        return False
    return bool(_PUCE.match(gauche) or gauche[-1:] in "(:,;—–[" or gauche.lower().split()[-1] in MOTS_OUTILS)


def separateurs_citations(texte: str) -> list[str]:
    out = []
    for m in re.finditer(rf"\[\[{_ID_CIT}\]\]\s*[,;]\s*(?=\[\[)", texte or ""):
        out.append(texte[max(0, m.start() - 40):m.end() + 20].replace("\n", " "))
    return out


def signatures(texte: str) -> dict[str, list[str]]:
    sans_sources = (texte or "").split("\nSources :")[0]
    out = {}
    for k, rx in SIGNATURES.items():
        h = [sans_sources[max(0, m.start() - 50):m.end() + 20].replace("\n", " ") for m in rx.finditer(sans_sources)]
        if h:
            out[k] = h
    return out


def jargon(texte: str) -> dict[str, list[str]]:
    out = {}
    for k, rx in JARGON.items():
        h = [texte[max(0, m.start() - 60):m.end() + 30].replace("\n", " ") for m in rx.finditer(texte or "")]
        if h:
            out[k] = h
    return out


def sources_doublees(texte: str) -> dict:
    n_src = len(_SOURCES.findall(texte or ""))
    n_lim = len(_LIMITE.findall(texte or ""))
    return {"sources": n_src, "limite": n_lim} if n_src > 1 or n_lim > 1 else {}


def etage(sig: str, rx: re.Pattern, t: dict) -> str:
    """Premier étage où la signature apparaît (texte lu sans marqueurs de citation pour les étages d'avant le rendu)."""
    bro = t["brouillons"][-1] if t["brouillons"] else None
    if bro is None and t["brute"] is None:
        return "inconnu (rendu seul archivé)"
    def a(x):
        return x is not None and bool(rx.search(x.split("\nSources :")[0]))
    if a(bro):
        return "modele"
    if a(t["brute"]):
        return "nettoyage"
    return "rendu"


def ids_rendus_jusque(conv_tours: list[dict], rang: int) -> set[str]:
    ids = set()
    for t in conv_tours:
        if t["rang"] <= rang:
            for o in t["outils"]:
                if o["execute"] and not o["erreur"]:
                    ids |= set(o["ids_rendus"] if isinstance(o["ids_rendus"], list) else [])
    return ids


def cle_question(t: dict) -> tuple:
    return (re.sub(r"\s+", " ", t["question"].strip().lower()), t["rang"])


def mesurer() -> dict:
    tous, vus = [], set()
    for t in archives.tours():
        cle = (t["version"], t["question"], t["rang"], t["rendu"])
        if (t["version"] or "").startswith("v2") and cle not in vus:
            vus.add(cle)
            tous.append(t)
    par_conv = defaultdict(list)
    for t in tous:
        par_conv[(t["fichier"], t["conversation"])].append(t)
    lignes = []
    for t in tous:
        avant = t["brute"] if t["brute"] is not None else (t["brouillons"][-1] if t["brouillons"] else None)
        d: dict = {"fichier": t["fichier"], "conversation": t["conversation"], "rang": t["rang"], "format": t["format"],
                   "version": t["version"], "date": t["date"], "question": t["question"][:120],
                   "avant_rendu": avant is not None}
        if avant is not None:
            d["trous_designation"] = trous_designation(avant)
            d["separateurs_citations"] = separateurs_citations(avant)
            if t.get("designations_invalides") is not None:
                d["designations_invalides"] = [x["id"] for x in t["designations_invalides"]]
            elif t["outils"]:
                ids = ids_rendus_jusque(par_conv[(t["fichier"], t["conversation"])], t["rang"])
                d["designations_invalides"] = [i for i in des.ecrits(avant) if i not in ids]
        sig = signatures(t["rendu"])
        d["signatures"] = {k: {"extraits": v, "etage": etage(k, SIGNATURES[k], t)} for k, v in sig.items()}
        d["jargon_expose"] = sorted(k for k, rx in JARGON.items() if any(rx.search(o["texte"]) for o in t["outils"]))
        j = jargon(t["rendu"])
        d["jargon"] = {k: {"extraits": v, "etage": etage(k, JARGON[k], t),
                           "dans_sortie_outil": any(JARGON[k].search(o["texte"]) for o in t["outils"])}
                       for k, v in j.items()}
        sd = sources_doublees(t["rendu"])
        if sd:
            bro = t["brouillons"][-1] if t["brouillons"] else ""
            d["sources_doublees"] = {**sd, "dans_brouillon": len(_SOURCES.findall(bro)) > 0
                                     or bool(_LIMITE.search(bro))}
        lignes.append(d)
    return {"lignes": lignes, "tours": tous}


DEFAUTS = {
    "B28_B40_B51 trou de désignation": lambda d: bool(d.get("trous_designation")),
    "B52 séparateur entre citations": lambda d: bool(d.get("separateurs_citations")),
    "B20 sources ou limite doublées": lambda d: bool(d.get("sources_doublees")),
    "B21 désignation invalide": lambda d: bool(d.get("designations_invalides")),
    "B65_B69 jargon ou libellé brut": lambda d: bool(d.get("jargon")),
    "signature : parenthèse creuse": lambda d: "parenthese_creuse" in d["signatures"],
    "signature : phrase creuse": lambda d: "phrase_creuse" in d["signatures"],
    "signature : ponctuation orpheline": lambda d: "ponctuation_orpheline" in d["signatures"],
    "signature : liste sans libellé": lambda d: "liste_sans_libelle" in d["signatures"],
}


def comptes(lignes: list[dict]) -> dict:
    out = {}
    for nom, f in DEFAUTS.items():
        touches = [d for d in lignes if f(d)]
        base = [d for d in lignes if d["avant_rendu"]] if not nom.startswith(("signature", "B65")) else lignes
        e = {"touches": len(touches), "sur": len(base),
             "par_version": dict(Counter(d["version"] for d in touches))}
        if nom.startswith("signature"):
            k = {"parenthèse creuse": "parenthese_creuse", "phrase creuse": "phrase_creuse",
                 "ponctuation orpheline": "ponctuation_orpheline", "liste sans libellé": "liste_sans_libelle"}[
                nom.split(": ")[1]]
            e["par_etage"] = dict(Counter(d["signatures"][k]["etage"] for d in touches))
        if nom.startswith("B65"):
            e["par_type"] = dict(Counter(k for d in touches for k in d["jargon"]))
            e["exposes_par_sortie_outil"] = dict(Counter(k for d in lignes for k in d.get("jargon_expose", [])))
            e["exposes_et_recopies"] = dict(Counter(k for d in lignes for k in d.get("jargon_expose", [])
                                                    if k in d["jargon"]))
            e["par_etage"] = dict(Counter(f"{k}:{v['etage']}" + (":sortie_outil" if v["dans_sortie_outil"] else "")
                                          for d in touches for k, v in d["jargon"].items()))
        if nom.startswith("B20"):
            e["dans_brouillon"] = sum(1 for d in touches if d["sources_doublees"]["dans_brouillon"])
            e["au_tour_1"] = sum(1 for d in touches if d["rang"] == 1)
        out[nom] = e
    return out


def derniere_version(lignes: list[dict], tours: list[dict]) -> list[dict]:
    """Pour chaque question (texte, rang dans la conversation), le tour le plus récent (date, puis ordre de fichier)."""
    meilleur: dict = {}
    for k, (d, t) in enumerate(zip(lignes, tours)):
        c = cle_question(t)
        rangement = (d["date"] or "", d["fichier"], k)
        if c not in meilleur or rangement > meilleur[c][0]:
            meilleur[c] = (rangement, d)
    return [d for _, d in meilleur.values()]


TEMOINS = [  # exemples cités par l'ordre et le BACKLOG : chacun doit être retrouvé par sa règle, sinon la mesure échoue
    ("B28", "trous_designation", "b16b17_v2i_passe3", "M2", "Cannes ([[psup:36480]]"),
    ("B28", "trous_designation", "b16b17_v2i_passe1", "M5", "apprentissage : [[psup_app:19851]]"),
    ("B40", "trous_designation", "eclaireur_prepas_v2i", "P2", "c'est [[psup:8182]]"),
    ("B40", "trous_designation", "rebanc_prepas_v2i_passe3", "P10", ""),
    ("B51", "trous_designation", "pass_las_v2i_passe3", "S1", "détaillés : [[psup:28355]]"),
    ("B52", "separateurs_citations", "pass_las_v2i_passe1", "S9", "[[s-d0fff424]], [[s-3e3687f6]]"),
    ("B52", "separateurs_citations", "pass_las_v2i_passe1", "S12", "[[s-2bceaa24]], "),
    ("B20", "sources_doublees", "b26_v2i_passe1", "M3", "sources"),
    ("B20", "sources_doublees", "lot4-rebanc/reponses_rebanc_v2i_passe1", "N4", "limite"),
    ("B21", "designations_invalides", "b16b17_v2i_passe2", "Q2", "mm:1703353XIGN6"),
    ("B69", "jargon", "rebanc_insertion_v2i_passe1", "N1", "libelle_predecesseur"),
]


def temoins(lignes: list[dict]) -> list[dict]:
    out = []
    for b, champ, fichier, conv, extrait in TEMOINS:
        def vu(d):
            if champ == "sources_doublees":
                return (d.get(champ) or {}).get(extrait, 0) > 1
            return any(extrait in x for x in d.get(champ) or [])
        ok = any(fichier in d["fichier"] and d["conversation"] == conv and vu(d) for d in lignes)
        out.append({"defaut": b, "regle": champ, "fichier": fichier, "conversation": conv, "extrait": extrait,
                    "retrouve": ok})
    # B65 n'a aucune occurrence recopiée : contrôle positif de la règle sur la raison réelle de la base
    # (src/collect/base_etape_c.py, raison du coût des masters), sinon « 0 recopié » ne prouverait rien.
    raison = "coût des masters non collecté (l'étape B-1 couvre le post-bac)"
    out.append({"defaut": "B65", "regle": "jargon:etape_interne", "fichier": "src/collect/base_etape_c.py",
                "conversation": "-", "extrait": raison, "retrouve": "etape_interne" in jargon(raison)})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
    m = mesurer()
    lignes = m["lignes"]
    dern = derniere_version(lignes, m["tours"])
    tem = temoins(lignes)
    sortie = {
        "perimetre": {"tours_v2": len(lignes), "avec_texte_avant_rendu": sum(d["avant_rendu"] for d in lignes),
                      "formats": dict(Counter(d["format"] for d in lignes)),
                      "questions_distinctes": len(dern)},
        "toutes_versions": comptes(lignes),
        "derniere_version": comptes(dern),
        "temoins": tem,
        "touches": [d for d in lignes if any(f(d) for f in DEFAUTS.values())],
    }
    Path(a.sortie).write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: sortie[k] for k in ("perimetre", "toutes_versions", "derniere_version")}, ensure_ascii=False,
                     indent=1))
    manques = [x for x in tem if not x["retrouve"]]
    for x in tem:
        print(("OK  " if x["retrouve"] else "MANQUE ") + f"{x['defaut']} {x['fichier']} {x['conversation']}")
    return 1 if manques else 0


if __name__ == "__main__":
    sys.exit(main())
