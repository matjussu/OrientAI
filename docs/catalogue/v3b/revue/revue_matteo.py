"""V3b couche 1, recette : revue de 20 fiches par Matteo au format message Telegram (CONCEPTION-couche-1.md, section 10,
point 6 ; PLAN-construction-couche1.md, section 3, point 3).

Tirage stratifié, GRAINE écrite le 18/11 avant tout tirage : 2 fiches « délivré par un autre organisme », puis 3 « visé
sans grade », 5 fiches neuves « après prépa » (porte L3), 2 fiches neuves « après le bac » (porte L1), 8 fiches
Parcoursup enrichies ; chaque strate est tirée dans l'ordre des identifiants, sans les fiches déjà tirées (strates
disjointes). La population est celle de la BASE CONSTRUITE (fiches qui portent `ecole_cle`), jamais une liste tapée.

Rendu : 3 à 4 lignes par fiche, en mots d'élève, ce que la fiche dit ET ce qu'elle ne sait pas. Chaque phrase vient
d'une valeur de la base (la phrase de la valeur du diplôme est recopiée, jamais réécrite) ; une valeur absente devient
« ne sait pas ». Aucun emoji, aucun tiret long (règle 11).

    .venv/bin/python docs/catalogue/v3b/revue/revue_matteo.py --base <base_de_travail.sqlite> --sortie <fichier.txt>
    .venv/bin/python docs/catalogue/v3b/revue/revue_matteo.py --a-blanc --sortie <fichier.txt>

`--a-blanc` : le module de la couche 1 en mémoire sur les fiches de la base servie lue en immuable (comme
`tests/test_ecoles_v3b.py::test_domaines_des_fiches_neuves`), pour vérifier la forme du message ; ce rendu n'est PAS la
revue (commune et lieux des fiches neuves non résolus). La revue se tire sur la base de travail de la construction.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sqlite3
import sys
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(DEPOT))

GRAINE = 20261122
STRATES = [("delivre_par", 2), ("vise_sans_grade", 3), ("neuve_apres_prepa", 5), ("neuve_apres_bac", 2), ("enrichie", 8)]
SERVIE = Path.home() / "projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.sqlite"
ENTREE = {"L1": "après le bac", "L2": "après un bac+1", "L3": "après une prépa ou un bac+2", "M1": "après un bac+3",
          "M2": "après un bac+4"}


COLONNE = {"principale": "admission principale", "prepa": "après une prépa", "ast_1re_annee": "admission en 1re année",
           "ast_2e_annee": "admission en 2e année", "ast_3e_annee": "admission en 3e année",
           "ast_4e_annee": "admission en 4e année", "ast": "admission sur titre"}


def strate(id_: str, v: dict) -> set[str]:
    """Strates auxquelles une fiche appartient (lues dans ses valeurs)."""
    s = set()
    if "ecole_delivre_par" in v:
        s.add("delivre_par")
    if (v.get("ecole_rncp_type") or (None, ""))[1] == "Diplôme visé":
        s.add("vise_sans_grade")
    porte = (v.get("ecole_porte") or (None, None))[1]
    if id_.startswith("univ:e") and porte == "L3":
        s.add("neuve_apres_prepa")
    if id_.startswith("univ:e") and porte == "L1":
        s.add("neuve_apres_bac")
    if not id_.startswith("univ:e"):
        s.add("enrichie")
    return s


def tirer(valeurs: dict[str, dict]) -> list[tuple[str, str]]:
    rng = random.Random(GRAINE)
    pris: list[tuple[str, str]] = []
    vus: set[str] = set()
    for nom, n in STRATES:
        pool = sorted(i for i, v in valeurs.items() if nom in strate(i, v) and i not in vus)
        if len(pool) < n:
            raise SystemExit(f"strate {nom} : {len(pool)} fiches, {n} demandées")
        for i in rng.sample(pool, n):
            pris.append((nom, i))
            vus.add(i)
    return pris


def euros(n) -> str:
    return f"{int(round(n)):,}".replace(",", " ")


def phrase_valeur(texte: str) -> str:
    """La valeur du diplôme telle que la fiche la dit, sans la partie « si l'élève le demande » (D2)."""
    return texte.split(" Mot officiel")[0].strip()


def rendre(i: int, nom: str, f: dict, v: dict) -> list[str]:
    t = lambda c: (v.get(c) or (None, None))[1]          # noqa: E731
    num = lambda c: (v.get(c) or (None, None))[0]        # noqa: E731
    porte = t("ecole_porte")
    entree = f" ; on y entre {ENTREE[porte]}" if porte and "entrée" not in f["intitule"] else ""
    lignes = [f"{i}. [{f['id']}] {f['intitule']}, {f['etablissement']} ({f.get('commune') or 'commune ?'}){entree}"
              f" (strate : {nom.replace('_', ' ')})"]
    dit = [phrase_valeur(t("ecole_valeur_diplome") or "")]
    if num("ecole_prix") is not None:
        dit.append(f"Prix : environ {euros(num('ecole_prix'))} euros par an"
                   + (f" ({euros(num('ecole_prix_total'))} euros en tout)" if num("ecole_prix_total") else ""))
    if t("ecole_delivre_par"):
        dit.append(t("ecole_delivre_par"))
    lignes.append("Ce qu'elle dit : " + " ".join(x if x.endswith(".") else x + "." for x in dit if x))
    sait_pas = []
    places = json.loads(t("ecole_places_2026")) if t("ecole_places_2026") else []
    if places:
        def porte(p):
            nom = p["libelle"] or COLONNE.get(p["colonne"], p["colonne"])      # libellé vide : la colonne du document
            return f"{nom} : non communiqué par l'école" if p.get("non_communique") else f"{p['nombre']} ({nom})"
        lus = [porte(p) for p in places[:3]]
        reste = len(places) - 3
        lignes.append("Places 2026 : " + ", ".join(lus) + (f", et {reste} autre{'s' if reste > 1 else ''} "
                                                            f"ligne{'s' if reste > 1 else ''}" if reste > 0 else "") + ".")
    else:
        sait_pas.append("le nombre de places")
    dev = json.loads(t("ecole_devenir_12m")) if t("ecole_devenir_12m") else None
    if dev:
        sal = dev.get("salaire_median_12")
        lignes.append(f"Un an après : {round(dev['part_emploi_sal_fr'])} % en emploi salarié en France, "
                      f"{round(dev['part_poursuite'])} % en poursuite d'études, {round(dev['part_autre'])} % autre situation "
                      f"({dev['diplomes']} diplômés, promotion {', '.join(dev.get('promo') or []) or '?'}"
                      + (f" ; {dev['mention']}" if dev.get("mention") else "") + ")"
                      + (f" ; salaire médian {euros(sal['valeur'])} euros nets par mois (promotion {sal['promo']})" if sal
                         else "") + ".")
        if not sal:
            sait_pas.append("le salaire")
    else:
        sait_pas.append("ce que deviennent les diplômés")
    if num("ecole_prix") is None:
        sait_pas.insert(0, "le prix")
    lignes.append("Ce qu'elle ne sait pas : " + (", ".join(sait_pas) + "." if sait_pas else "rien de ce que la fiche type "
                                                  "demande."))
    return lignes


def depuis_base(chemin: Path) -> tuple[dict, dict]:
    con = sqlite3.connect(f"file:{chemin}?immutable=1", uri=True)
    valeurs: dict[str, dict] = {}
    for id_, champ, n, t in con.execute("SELECT id, champ, valeur_num, valeur_texte FROM valeur WHERE champ LIKE 'ecole\\_%' "
                                        "ESCAPE '\\'"):
        valeurs.setdefault(id_, {})[champ] = (n, t)
    fiches = {}
    for id_, intitule, etab in con.execute("SELECT id, intitule, etablissement FROM formation"):
        if id_ in valeurs:
            fiches[id_] = {"id": id_, "intitule": intitule, "etablissement": etab}
    for id_, commune in con.execute("SELECT id, commune FROM lieu WHERE rang = 1"):
        if id_ in fiches:
            fiches[id_]["commune"] = commune
    return fiches, valeurs


def a_blanc() -> tuple[dict, dict]:
    from src.collect import controles_v3b as C
    from src.collect import ecoles_v3b as E
    con = sqlite3.connect(f"file:{SERVIE}?immutable=1", uri=True)
    con.row_factory = sqlite3.Row
    formations = [dict(r) for r in con.execute("SELECT * FROM formation WHERE espace IN ('psup', 'psup_app')")]
    communes = {r["id"]: r["commune"] for r in con.execute("SELECT id, commune FROM lieu WHERE rang = 1")}
    e = E.EcolesV3b(formations, lieux := [], vals := [], C.tables())
    e.construire()
    valeurs: dict[str, dict] = {}
    for x in vals:
        if x["champ"].startswith("ecole_"):
            valeurs.setdefault(x["id"], {})[x["champ"]] = (x["valeur_num"], x["valeur_texte"])
    communes.update({l["id"]: l["commune"] for l in lieux})
    fiches = {f["id"]: {"id": f["id"], "intitule": f["intitule"], "etablissement": f["etablissement"],
                        "commune": communes.get(f["id"])} for f in formations if f["id"] in valeurs}
    return fiches, valeurs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=Path)
    ap.add_argument("--a-blanc", action="store_true")
    ap.add_argument("--sortie", type=Path, required=True)
    ap.add_argument("--telegram", type=Path, help="écrit aussi les 5 messages pour Matteo")
    a = ap.parse_args()
    if bool(a.base) == a.a_blanc:
        raise SystemExit("--base OU --a-blanc")
    fiches, valeurs = depuis_base(a.base) if a.base else a_blanc()
    ech = tirer(valeurs)
    texte = [f"Revue V3b couche 1 : 20 fiches tirées au hasard (graine {GRAINE}), base "
             f"{'À BLANC, forme seulement' if a.a_blanc else a.base.name}. Pour chacune : juste, faux, ou à reformuler.", ""]
    for i, (nom, id_) in enumerate(ech, 1):
        texte += rendre(i, nom, fiches[id_], valeurs[id_]) + [""]
    sortie = "\n".join(texte).rstrip() + "\n"
    if re.search("[–—]", sortie):
        raise SystemExit("tiret long dans le message (règle 11)")
    a.sortie.write_text(sortie, encoding="utf-8")
    if a.telegram:
        tg = telegram(fiches, valeurs, ech)
        annexe = "\n".join(f"{k}. {i} ({nom.replace('_', ' ')})" for k, (nom, i) in enumerate(ech, 1))
        a.telegram.write_text(tg + "\n\n===== (pour Jarvis, pas pour Matteo) identifiants et strates\n" + annexe + "\n",
                              encoding="utf-8")
    print(json.dumps({"fiches": [i for _, i in ech], "caracteres": len(sortie), "sortie": str(a.sortie)}, ensure_ascii=False))



# ── Messages Telegram pour Matteo (demande de Jarvis du 18/11) : 5 messages de 4 fiches, sans tableau, sans jargon,
# sans tiret long. Places et devenir : phrases de la fiche type, par `src/eval/couverture/rendu_v3b.py` (celles que C3
# servira). Le code RNCP et la référence au Code de l'éducation restent dans la fiche, pas dans le message.
GLOSSAIRE = [(r"(?i)concours propre", "concours propre = organisé par l'école elle-même"),
             (r"admission sur titres", "{titres}"),
             (r"concours commun", "{communs} = concours communs à plusieurs écoles (annexe 1 du document)")]


def _nom(f: dict) -> str:
    n = f["intitule"]
    if " - " in n and n.startswith("Formation"):
        n = n.split(" - ", 1)[1]
    elif n.startswith("Formation"):
        n = re.sub(r"^Formation (des )?", "", n)
    return n[0].upper() + n[1:]


def fiche_eleve(i: int, f: dict, v: dict) -> str:
    from src.eval.couverture import rendu_v3b as R
    t = lambda c: (v.get(c) or (None, None))[1]          # noqa: E731
    num = lambda c: (v.get(c) or (None, None))[0]        # noqa: E731
    nom = _nom(f)
    if nom.startswith(f["etablissement"] + " : "):
        nom = nom[len(f["etablissement"]) + 3:]
    nom = re.sub(r", entrée après .*$", "", nom)        # la ligne suivante dit l'entrée et la durée
    lignes = [f"{i}. {f['etablissement']}, {f.get('commune') or '?'} : {nom}.", R.ligne_entree(t("ecole_entree"))]
    valeur = re.sub(r"\s*\(RNCP\d+\)", "", phrase_valeur(t("ecole_valeur_diplome") or ""))
    valeur = re.sub(r"\s*\(Code de l'éducation[^)]*\)", "", valeur)
    valeur = re.sub(r"^Il est ", "Le diplôme est ", valeur)                 # point g de Jarvis : phrase complète
    # Phrase de la validation des études (D3, décidée par Matteo) raccourcie dans la revue seulement, dit en tête du
    # message 1 ; la fiche la donne en entier (messages sous 4 000 caractères, Jarvis, 18/11).
    valeur = re.sub(r" Pour (?:entrer en master|reprendre des études) à l'université, il faut demander une validation.*$",
                    " (suite abrégée : validation des études).", valeur)
    dit = [valeur]
    if num("ecole_prix") is not None and num("ecole_prix_total") is not None:
        dit.append(f"Prix : environ {euros(num('ecole_prix'))} euros par an ({euros(num('ecole_prix_total'))} euros en "
                   "tout).")
    elif num("ecole_prix") is not None or (t("ecole_prix") and "entre" in t("ecole_prix")):
        dit.append("Prix : " + re.sub(r"\s*\(selon l'Onisep[^)]*\)", "", t("ecole_prix")) + ".")
    if t("ecole_delivre_par"):
        dit.append(t("ecole_delivre_par"))
    lignes.append(" ".join(x if x.endswith(".") else x + "." for x in dit if x))
    sait_pas = [] if dit[1:2] and dit[1].startswith("Prix") else ["le prix"]
    pl = R.ligne_places(json.loads(t("ecole_places_2026")) if t("ecole_places_2026") else [], max_voies=4)
    if pl:
        lignes.append(pl)
    else:
        sait_pas.append("le nombre de places")
    dev = json.loads(t("ecole_devenir_12m")) if t("ecole_devenir_12m") else None
    if dev:
        lignes.append(R.ligne_devenir(dev).replace(", la plus récente publiée)", ")"))   # revue : sous 4 000 caractères
    if not dev:
        sait_pas.append("ce que deviennent les diplômés")
    elif not dev.get("salaire_median_12"):
        sait_pas.append("le salaire")
    if not pl:
        sait_pas.append("les épreuves et les dates des concours")   # point b de Jarvis : jamais « rien »
    if sait_pas:                    # avec des places, la ligne des places dit déjà « ni les épreuves ni les dates »
        lignes.append("Ce qu'elle ne sait pas : " + ", ".join(sait_pas) + ".")
    return "\n".join(lignes)


def telegram(fiches: dict, valeurs: dict, ech: list[tuple[str, str]]) -> str:
    blocs = []
    for m in range(5):
        tete = (f"Revue des écoles privées, message {m + 1} sur 5. Voici ce que dit la fiche de 4 formations tirées au "
                "hasard. Pour chacune : juste, faux, ou à reformuler ?" if m == 0 else
                f"Revue des écoles privées, message {m + 1} sur 5 (même consigne).")
        if m == 0:
            tete += (" Pour faire court, la phrase sur la validation des études des diplômes sans grade, que tu as "
                     "décidée, est abrégée ici ; la fiche la dit en entier.")
        corps = [fiche_eleve(4 * m + k + 1, fiches[i], valeurs[i]) for k, (_, i) in enumerate(ech[4 * m:4 * m + 4])]
        texte = "\n\n".join(corps)
        from src.eval.couverture.rendu_v3b import EXPLICATION_TITRES
        noms = sorted({n.strip() for m in re.finditer(r"ou le concours commun ([^)]+)\)", texte)
                       for n in m.group(1).split(",")})
        gl = [g.replace("{titres}", EXPLICATION_TITRES.replace("admission sur titres : ", "admission sur titres = "))
               .replace("{communs}", ", ".join(noms)) for motif, g in GLOSSAIRE if re.search(motif, texte)]
        blocs.append(tete + "\n\n" + texte + ("\n\nLexique : " + " ; ".join(gl) + "." if gl else ""))
    trop = [(k + 1, len(b)) for k, b in enumerate(blocs) if len(b) >= 4000]
    if trop:
        raise SystemExit(f"messages de 4 000 caractères ou plus (Jarvis, 18/11) : {trop}")
    texte = "\n\n=====\n\n".join(blocs)
    if re.search("[\u2013\u2014|]", texte) or "rien de l'essentiel" in texte:
        raise SystemExit("tiret long, barre ou « rien de l'essentiel » dans les messages")
    return texte

if __name__ == "__main__":
    main()
