"""Relecture de l'affichage de la prod (ordre 2026-11-17-2011, lot 1, go de Matteo 15656) : ce que les outils du moteur
rendent RÉELLEMENT sur la base servie, pour TOUTES les familles servies et tous les outils que Claire appelle, en vue
d'une relecture indépendante (agent en lecture seule, lancé par Jarvis).

Extension de revue_affichage.py (train 1, sept familles neuves), qui reste tel quel pour rejouer la revue du train 1.

Usage :
    PYTHONPATH=. python docs/catalogue/revue/relecture_prod.py <base> <ids.json de session_catalogue> <sortie> <graine>
        [--imposer <json>]

Par famille : 5 fiches tirées au hasard (graine écrite dans INDEX.md) et 3 cas limites (valeur absente, alternance, non
publiée ou neuve), chacune lue par lire_fiche (essentiel puis détail) ; puis 3 recherches en formulations voisines,
comparer, suites et metiers sur les premières fiches tirées. Familles à part : métiers (outil metiers), chaînes hors
base (prépas, santé, lot L4 : texte tiré du code, pas de la base) et procédures (chercher_connaissance), outils généraux.

`--imposer` : un fichier JSON {famille: {cas_limite: id}} qui impose une fiche à un cas limite (témoin de l'instrument).
Le fichier vit HORS du dossier de sortie : rien dans les sorties ne dit qu'une fiche a été imposée.

Les outils sont construits comme src/api/v2.py les construit en v2w (mêmes activations), sans la mémoire de l'élève
(elle n'agit que sur mettre_a_jour_profil et ma_liste, hors relecture). chercher_connaissance tourne sans client
d'embedding : repli lexical, gratuit ; la prod classe en mixte, l'ordre des extraits peut donc différer (écrit dans
INDEX.md). Aucune écriture dans la base (ouverture `mode=ro`).
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
import sqlite3
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
from src.base_c.outils import TYPES_CALCULES  # noqa: E402
from src.v2.outils import Outils  # noqa: E402

N = 5
SISE = "f.id IN (SELECT noeud_id FROM noeud WHERE cree_par_regle = 'sise_fiches_neuves')"
DAUPHINE = "f.id IN (SELECT noeud_id FROM noeud WHERE cree_par_regle = 'site_dauphine_2026')"
COMMERCE = "f.type_libelle LIKE 'École de commerce%'"
# Doubles licences : la liste du train 1 (docs/catalogue/b445/doubles_2026.csv, fiches neuves) et toute licence dont
# l'intitulé dit « double » (« Double licence », « Double diplôme ») : 425 fiches par l'intitulé sur la base servie
# (mesure du 17/11), contre 60 par la seule liste.
DOUBLES = "(f.id IN (SELECT id FROM _doubles) OR f.intitule LIKE '%double%')"
LP = TYPES_CALCULES["licence_pro"]
DCG = TYPES_CALCULES["dcg"]
CS = TYPES_CALCULES["cs"]

# (famille, prédicat SQL sur `formation f`, type filtrable de chercher_formations ou None). L'ordre est celui des
# fichiers. Chaque fiche servie tombe dans une famille au moins : le compte des fiches non couvertes est écrit dans
# INDEX.md et doit valoir 0 (sinon le script s'arrête).
FAMILLES: list[tuple[str, str, str | None]] = [
    ("bts", "f.type = 'bts'", "bts"),
    ("but", "f.type = 'but'", "but"),
    ("licence", f"f.type = 'licence' AND NOT ({DOUBLES})", "licence"),
    ("doubles_licences", f"f.type = 'licence' AND {DOUBLES}", "licence"),
    ("licence_pro", LP, "licence_pro"),
    ("deust", "f.type = 'deust'", "deust"),
    ("masters_monmaster", "f.espace = 'mm'", None),
    ("masters_sise_univ", f"f.type = 'master' AND {SISE}", None),
    ("site_dauphine", DAUPHINE, None),
    ("cpge", "f.type = 'cpge'", "cpge"),
    ("cupge", "f.type = 'cupge'", "cupge"),
    ("pass", "f.type = 'pass'", "pass"),
    ("las", "f.type = 'las'", "las"),
    ("ifsi", "f.type = 'ifsi'", "ifsi"),
    ("diplome_sante", "f.type = 'diplome_sante'", "diplome_sante"),
    ("efts", "f.type = 'efts'", "efts"),
    ("ecole_ingenieur", "f.type = 'ecole_ingenieur'", "ecole_ingenieur"),
    ("ecoles_commerce", COMMERCE, None),
    ("dcg", DCG, "dcg"),
    ("iep", "f.type = 'iep'", "iep"),
    ("dn_made", "f.type = 'dn_made'", "dn_made"),
    ("dna", "f.type = 'dna'", "dna"),
    ("ecole_art", "f.type = 'ecole_art'", "ecole_art"),
    ("dsp", "f.type = 'dsp'", "dsp"),
    ("fcil", "f.type = 'fcil'", "fcil"),
    ("bpjeps", "f.type = 'bpjeps'", "bpjeps"),
    ("dejeps", "f.type = 'dejeps'", "dejeps"),
    ("titre_pro", "f.type = 'titre_pro'", "titre_pro"),
    ("cs", CS, "cs"),
    ("autres", f"f.type = 'autre' AND NOT ({LP}) AND NOT ({DCG}) AND NOT ({CS}) AND NOT ({COMMERCE}) "
               f"AND NOT ({DAUPHINE}) AND NOT ({SISE})", None),
]

QUESTIONS_PROCEDURE = [
    ("comment marche la phase complémentaire de Parcoursup", None),
    ("quand est-ce que je peux faire mes voeux sur Parcoursup en 2026", "T1"),
    ("comment candidater en master sur MonMaster", "T2"),
    ("c'est quoi un contrat d'apprentissage et qui paie l'école", None),
    ("comment demander une bourse sur critères sociaux", "T7"),
    ("je suis en PASS et j'ai raté, je peux me réorienter comment", None),
    ("d'où viennent tes chiffres", "T0"),
]


def tirer(ids, rng: random.Random, n: int = N) -> list[str]:
    ids = sorted(set(ids))
    return rng.sample(ids, min(n, len(ids)))


def git_tete() -> str:
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True, check=True).stdout.strip()


def preparer(con: sqlite3.Connection) -> None:
    con.execute("CREATE TEMP TABLE _doubles (id TEXT PRIMARY KEY)")
    with (RACINE / "docs/catalogue/b445/doubles_2026.csv").open(encoding="utf-8") as fh:
        con.executemany("INSERT OR IGNORE INTO temp._doubles VALUES (?)", [(x["id"],) for x in csv.DictReader(fh, delimiter=";")])


def ids_famille(con, pred: str) -> list[str]:
    return [r[0] for r in con.execute(f"SELECT f.id FROM formation f WHERE {pred} ORDER BY f.id")]


def cas_limites(con, ids: list[str], session: dict, rng: random.Random, deja: list[str]) -> dict[str, str | None]:
    """Trois cas limites tirés au hasard dans leur sous-ensemble de la famille, hors des fiches déjà lues (tirées ou cas
    précédent), None s'il est vide (écrit tel quel)."""
    pris = set(deja)
    ens = set(ids)
    disp: dict[str, int] = {i: 0 for i in ids}
    for i, n in con.execute("SELECT id, count(*) FROM valeur WHERE statut = 'disponible' GROUP BY id"):
        if i in ens:
            disp[i] = n
    mini = min(disp.values()) if disp else 0
    pauvres = [i for i, n in disp.items() if n == mini]
    avec_lien = {r[0] for r in con.execute("SELECT DISTINCT id FROM alternance_lien")} & ens
    app = [i for i in ids if i.startswith("psup_app:")]
    pref = {"psup": "psup:", "app": "psup_app:"}
    non_pub = {pref[e] + g for e, v in session.get("ids_sans_chiffres_publies", {}).items() for g in v} & ens
    neuves = {pref[e] + g for e, v in session["ids_neuves"].items() for g in v} & ens

    def choix(*groupes):
        for g in groupes:
            libres = sorted(set(g) - pris)
            if libres:
                x = tirer(libres, rng, 1)[0]
                pris.add(x)
                return x
        return None
    return {"valeur_absente": choix(pauvres),
            "alternance": choix(avec_lien, app),
            "non_publiee_ou_neuve": choix(non_pub, neuves)}


def commune(con, fid: str) -> tuple[str | None, str | None]:
    """Nom et code INSEE du premier lieu. Les outils reçoivent le code : un nom homonyme (Valence, La Rochelle) rend une
    erreur que Claire lève ensuite en précisant le département (essai du 17/11, graine 1 : 4 recherches sur 90)."""
    r = con.execute("SELECT commune, code_insee FROM lieu WHERE id = ? ORDER BY rang LIMIT 1", (fid,)).fetchone()
    return (r[0], r[1]) if r else (None, None)


def recherches(con, fam: str, type_: str | None, premiere: str) -> list[tuple[str, dict, str]]:
    f = con.execute("SELECT intitule, type_libelle, filiere FROM formation WHERE id = ?", (premiere,)).fetchone()
    intitule, type_libelle, filiere = f
    ville, insee = commune(con, premiere)
    r1 = ("trouver_formation", {"texte": intitule[:200], **({"commune": insee} if insee else {})}, "la fiche en tête")
    court = f"{type_libelle or ''} {filiere or ''}".strip()[:150]
    r2 = ("trouver_formation", {"texte": f"{court} à {ville}" if ville else court},
          "des fiches de la même famille, nommées par leur diplôme")
    if fam in ("masters_monmaster", "masters_sise_univ"):
        r3 = ("chercher_masters", {"mention_contient": (filiere or intitule)[:80]},
              "des masters de la mention, aucun chiffre inventé")
    elif type_:
        r3 = ("chercher_formations", {"types": [type_], **({"communes": [insee]} if insee else {})},
              "les fiches de la famille dans la ville, aucun chiffre inventé")
    else:
        mot = max((filiere or intitule).split(), key=len)[:60]
        r3 = ("chercher_formations", {"intitule_contient": mot, **({"communes": [insee]} if insee else {})},
              "les fiches dont l'intitulé porte le mot, aucun chiffre inventé")
    return [r1, r2, r3]


def bloc(o: Outils, titre: str, outil: str, args: dict, attendu: str | None = None) -> list[str]:
    r = o.executer(outil, args)
    return [f"## {titre} {outil}({json.dumps(args, ensure_ascii=False)})", *([f"Doit : {attendu}"] if attendu else []),
            r.texte, ""]


def lire(o: Outils, fid: str, etiquette: str) -> list[str]:
    out = []
    for detail in (False, True):
        out += [f"## {etiquette} lire_fiche({fid}, detail={detail})", o.executer("lire_fiche", {"id": fid, "detail": detail}).texte, ""]
    return out


def famille_metiers(con, o: Outils, rng: random.Random) -> tuple[list[str], dict]:
    q = lambda sql, *a: [r[0] for r in con.execute(sql, a)]  # noqa: E731
    avec = q("SELECT DISTINCT n.libelle FROM noeud n JOIN fait f ON f.portee = n.noeud_id WHERE n.type_noeud = 'metier' "
             "AND f.indicateur IN ('salaire_debutant_onisep', 'marche_travail_onisep')")
    tous = q("SELECT DISTINCT libelle FROM noeud WHERE type_noeud = 'metier'")
    tirees = tirer(avec, rng, 3) + tirer(sorted(set(tous) - set(avec)), rng, 2)
    blocs = [f"# Famille : metiers", f"Population : {len(set(tous))} métiers ; tirés : {', '.join(tirees)} "
             "(3 avec salaire ou marché du travail, 2 sans)", ""]
    for m in tirees:
        blocs += bloc(o, "", "metiers", {"metier": m})
    for mention in ("licence pro mention métiers de l'informatique : applications web", "BTS services informatiques aux organisations",
                    "master Actuariat", "DEUST", "titre professionnel"):
        blocs += bloc(o, "RECHERCHE VOISINE", "metiers", {"mention": mention})
    return blocs, {"population": len(set(tous)), "tirees": tirees}


def famille_chaines(con, o: Outils, rng: random.Random) -> tuple[list[str], dict]:
    """Chaînes tirées du code (src/v2/prepas.py, sante.py, chaines_l4.py), rendues par suites : une fiche tirée par chaîne."""
    from src.v2 import chaines_l4 as cl
    blocs, tirees = ["# Famille : chaines_hors_base", "Chaînes de procédure tirées du code et non de la base, rendues par "
                     "l'outil suites : une fiche tirée au hasard par chaîne, plus les mentions nommées.", ""], []
    groupes = [("prepa", "f.type IN ('cpge', 'cupge')"), ("pass", "f.type = 'pass'"), ("las", "f.type = 'las'")]
    for t, cle in sorted(cl.PAR_TYPE.items()):
        groupes.append((f"l4:{cle}:{t}", f"f.type = '{t}'"))
    for nom, pred in groupes:
        x = tirer(ids_famille(con, pred), rng, 1)
        if x:
            tirees.append(x[0])
            blocs += bloc(o, f"[{nom}]", "suites", {"id": x[0]})
    for mention in ("Droit", "Mathématiques", "Sciences de l'éducation"):
        blocs += bloc(o, "RECHERCHE VOISINE", "suites", {"mention": mention})
    return blocs, {"population": len(groupes), "tirees": tirees}


def famille_procedures(o: Outils) -> tuple[list[str], dict]:
    blocs = ["# Famille : procedures", "Corpus de procédures (chercher_connaissance), repli lexical sans embedding.", ""]
    for question, theme in QUESTIONS_PROCEDURE:
        blocs += bloc(o, "", "chercher_connaissance", {"question": question, **({"theme": theme} if theme else {})})
    return blocs, {"population": len(QUESTIONS_PROCEDURE), "tirees": [q for q, _ in QUESTIONS_PROCEDURE]}


def famille_generaux(o: Outils) -> tuple[list[str], dict]:
    blocs = ["# Famille : outils_generaux", ""]
    for nom in ("Saint-Denis", "Lyon", "Paris 13e"):
        blocs += bloc(o, "", "trouver_commune", {"nom": nom})
    for champ in ("type", "secteur_master"):
        blocs += bloc(o, "", "lister_valeurs", {"champ": champ})
    blocs += bloc(o, "", "chercher_formations", {"types": ["licence"], "intitule_contient": "droit", "communes": ["Paris"]},
                  "domaine non couvert : une note le dit")
    return blocs, {"population": 8, "tirees": []}


def main(base: Path, ids_json: Path, sortie: Path, graine: int, imposer: dict) -> int:
    sortie.mkdir(parents=True, exist_ok=True)
    rng = random.Random(graine)
    session = json.loads(ids_json.read_text(encoding="utf-8"))
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    preparer(con)
    o = Outils(chemin_base=base, conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_licence_pro()
    o.activer_perimetre()
    tete = git_tete()
    toutes = set(ids_famille(con, "1"))
    couvertes: set[str] = set()
    index = ["# Relecture de l'affichage de la prod", "",
             f"- base : `{base}` (sha256 du fichier {hashlib.sha256(base.read_bytes()).hexdigest()[:12]})",
             f"- code : tête git {tete[:8]}, outils construits comme src/api/v2.py en v2w, sans la mémoire de l'élève",
             f"- graine : {graine}",
             "- chercher_connaissance : sans client d'embedding, donc repli lexical (la prod classe en mixte : mêmes "
             "sections possibles, ordre possiblement différent)",
             "- par famille : 5 fiches tirées au hasard, 3 cas limites (valeur absente = la fiche de la famille qui a le "
             "moins de valeurs disponibles ; alternance = une fiche sous statut scolaire qui dit exister en alternance, à "
             "défaut une fiche en apprentissage ; non publiée ou neuve = chiffres non publiés ou nouvelle au catalogue "
             "2026), chacune lue en essentiel puis en détail ; 3 recherches voisines ; comparer, suites et metiers sur "
             "les premières tirées", "",
             "| fichier | population | tirées | cas limites |", "|---|---|---|---|"]
    for fam, pred, type_ in FAMILLES:
        ids = ids_famille(con, pred)
        couvertes |= set(ids)
        if not ids:
            raise SystemExit(f"famille {fam} vide : la relecture porterait sur zéro fiche")
        tirees = tirer(ids, rng)
        limites = cas_limites(con, ids, session, rng, tirees)
        for cas, fid in imposer.get(fam, {}).items():
            if fid not in ids:
                raise SystemExit(f"{fid} imposé à {fam}/{cas} n'est pas dans la famille")
            limites[cas] = fid
        blocs = [f"# Famille : {fam}", f"Population : {len(ids)} fiches ; tirées : {', '.join(tirees)}", ""]
        for x in tirees:
            blocs += lire(o, x, "")
        for cas, fid in limites.items():
            blocs += (lire(o, fid, f"CAS LIMITE {cas} :") if fid else
                      [f"## CAS LIMITE {cas} : sans objet (0 fiche de la famille dans ce cas)", ""])
        for outil, args, attendu in recherches(con, fam, type_, tirees[0]):
            blocs += bloc(o, "RECHERCHE VOISINE", outil, args, attendu)
        if len(tirees) >= 2:
            blocs += bloc(o, "", "comparer", {"ids": tirees[:2]})
        blocs += bloc(o, "", "suites", {"id": tirees[0]})
        blocs += bloc(o, "", "metiers", {"id": tirees[0]})
        (sortie / f"{fam}.txt").write_text("\n".join(blocs) + "\n", encoding="utf-8")
        cas_txt = "; ".join(f"{c} {v or 'sans objet'}" for c, v in limites.items())
        index.append(f"| `{fam}.txt` | {len(ids)} | {', '.join(tirees)} | {cas_txt} |")
    reste = toutes - couvertes
    if reste:
        raise SystemExit(f"{len(reste)} fiches servies hors de toute famille, ex. {sorted(reste)[:5]}")
    for nom, (blocs, d) in (("metiers", famille_metiers(con, o, rng)), ("chaines_hors_base", famille_chaines(con, o, rng)),
                            ("procedures", famille_procedures(o)), ("outils_generaux", famille_generaux(o))):
        (sortie / f"{nom}.txt").write_text("\n".join(blocs) + "\n", encoding="utf-8")
        index.append(f"| `{nom}.txt` | {d['population']} | {', '.join(d['tirees'])} | |")
    index += ["", f"Fiches servies : {len(toutes)} ; couvertes par une famille au moins : {len(couvertes)} ; hors famille : 0."]
    (sortie / "INDEX.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    print("\n".join(index))
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    imp: dict = {}
    if "--imposer" in args:
        i = args.index("--imposer")
        imp = json.loads(Path(args[i + 1]).read_text(encoding="utf-8"))
        del args[i:i + 2]
    sys.exit(main(Path(args[0]), Path(args[1]), Path(args[2]), int(args[3]), imp))
