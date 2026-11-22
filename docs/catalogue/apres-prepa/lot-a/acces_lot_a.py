"""Test d'accès du lot A (ordre 2026-11-21-1235), prévu à la section 3 de CONCEPTION-lot-a.md : les 95 cas du 18/11
(mesures/acces_apres_prepa.py, copiés à l'identique), plus les cas neufs de la conception et de la demande c de Jarvis
(« mention TB », « bac TB »). Hors ligne, aucun modèle, aucun tour payant.

Texte d'origine :
Test d'accès « après prépa » (ordre 2026-11-18-2030), hors ligne, aucun modèle, aucun tour payant.

Reprend la méthode de docs/couverture/prepas/mesures/acces_prepas.py (lot prépas, 09/10), élargie à toutes les voies
de 1re année présentes en base (PCSI, PTSI, TSI, BCPST, TB, ECG, ECT, D1, Lettres, B/L) et aux formulations d'élève
sur les écoles et les places. Outils construits comme le serveur de prod (src/api/v2.py, construire_service : fil,
L4, métiers v0.6, lot v2, mémoire, licence pro, périmètre). À lancer sous `unshare -rn` : sans réseau,
`chercher_connaissance` n'a que son repli lexical.

    python -I acces_apres_prepa.py <racine_code> <base.sqlite> <sortie.json>
"""
import json, re, sqlite3, sys

racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.v2 import outils as mod
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation

assert mod.__file__.startswith(racine), mod.__file__
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
PAR_FILIERE: dict[str, set] = {}
for fid, fil in con.execute("SELECT id, filiere FROM formation WHERE type = 'cpge'"):
    PAR_FILIERE.setdefault(fil, set()).add(fid)
ING = {r[0] for r in con.execute("SELECT id FROM formation WHERE type = 'ecole_ingenieur'")}
assert sum(map(len, PAR_FILIERE.values())) == 977 and len(ING) == 700, "autre base que celle comptée le 18/11"

o = Outils(chemin_base=base, conversation=True, fil=True, l4=True)
o.activer_metiers(v06=True)
o.activer_lot_v2()
o.activer_memoire()
o.activer_licence_pro()
o.activer_perimetre()

# Fiches témoins, toutes à Lyon (requête du 18/11 sur la base servie 0cf2d76283bc)
F = {"PCSI": "psup:8183", "PTSI": "psup:42999", "TSI": "psup:8247", "BCPST": "psup:8184", "TB": "psup:8213",
     "ECG": "psup:31314", "ECT": "psup:8214", "D1": "psup:8193", "Lettres": "psup:8186", "B/L": "psup:8187",
     "MPSI": "psup:8182"}

C = []  # (voie, formulation, outil, arguments)
for voie, nom in [("PCSI", "classe préparatoire physique, chimie et sciences de l'ingénieur"),
                  ("PTSI", "classe préparatoire physique, technologie et sciences de l'ingénieur"),
                  ("TSI", "classe préparatoire technologie et sciences industrielles"),
                  ("BCPST", "classe préparatoire biologie, chimie, physique et sciences de la Terre"),
                  ("TB", "classe préparatoire technologie et biologie"),
                  ("ECG", "classe préparatoire économique et commerciale voie générale"),
                  ("ECT", "classe préparatoire économique et commerciale voie technologique"),
                  ("D1", "prépa ENS Rennes D1 droit économie"),
                  ("Lettres", "hypokhâgne"),
                  ("B/L", "prépa B/L lettres et sciences sociales")]:
    C += [(voie, "sigle", "suites", {"mention": voie}),
          (voie, "nom complet", "suites", {"mention": nom}),
          (voie, "par la fiche", "suites", {"id": F[voie]}),
          (voie, "« ça mène où » (sigle)", "metiers", {"mention": voie}),
          (voie, "par la fiche", "metiers", {"id": F[voie]}),
          (voie, "« c'est quoi / ça mène où » (fiche)", "lire_fiche", {"id": F[voie], "detail": True}),
          (voie, "« prépa X à Lyon »", "trouver_formation", {"texte": f"prépa {voie}", "commune": "Lyon"})]
C += [
    # 2e années nommées par l'élève
    ("PCSI", "« prépa PC »", "suites", {"mention": "PC"}),
    ("PCSI", "« PC étoile »", "suites", {"mention": "PC*"}),
    ("PCSI", "« PSI après PCSI »", "suites", {"mention": "PSI"}),
    ("PTSI", "« prépa PT »", "suites", {"mention": "PT"}),
    # Formulations de l'ordre de Jarvis
    ("PCSI", "« après une prépa PC à Lyon, quelles écoles » (concours)", "suites", {"mention": "PC", "concours": "Mines-Ponts"}),
    ("PCSI", "« après une prépa PC à Lyon, quelles écoles » (fiche + concours)", "suites", {"id": F["PCSI"], "concours": "CCINP"}),
    ("PCSI", "« après une prépa PC à Lyon, quelles écoles » (recherche)", "chercher_formations", {"intitule_contient": "PC", "types": ["cpge"], "communes": ["Lyon"]}),
    ("PTSI", "« après PT, quelles écoles, banque PT »", "suites", {"mention": "PT", "concours": "Banque PT"}),
    ("BCPST", "« BCPST, concours agro-véto »", "suites", {"mention": "BCPST", "concours": "Agro-Véto"}),
    ("TSI", "« TSI, concours CCINP »", "suites", {"mention": "TSI", "concours": "CCINP"}),
    ("ECG", "« en ECG, combien de places à la BCE »", "suites", {"mention": "ECG", "concours": "BCE"}),
    ("ECG", "« en ECG, combien de places à la BCE » (connaissance)", "chercher_connaissance", {"question": "en prépa ECG combien de places à la BCE"}),
    ("ECG", "« ECG, Ecricome »", "suites", {"mention": "ECG", "concours": "Ecricome"}),
    ("ECG", "« écoles de commerce après prépa » (recherche)", "chercher_formations", {"intitule_contient": "école de commerce"}),
    ("ECG", "« HEC après prépa »", "trouver_formation", {"texte": "HEC Paris programme grande école"}),
    ("ECG", "« ESSEC »", "trouver_formation", {"texte": "ESSEC grande école"}),
    ("MPSI", "témoin du lot de 10/10 : MPSI, Mines-Ponts", "suites", {"mention": "MPSI", "concours": "Mines-Ponts"}),
    ("MPSI", "témoin : MP par la fiche MPSI", "suites", {"id": F["MPSI"]}),
    # Écoles d'ingénieurs : entrée après prépa ou bac+2
    ("ING", "« Centrale Lyon »", "trouver_formation", {"texte": "École centrale de Lyon"}),
    ("ING", "« INSA Lyon après prépa »", "trouver_formation", {"texte": "INSA Lyon"}),
    ("ING", "« Mines Paris »", "trouver_formation", {"texte": "Mines Paris PSL ingénieur"}),
    ("ING", "« école d'ingé après prépa à Lyon » (recherche)", "chercher_formations", {"types": ["ecole_ingenieur"], "communes": ["Lyon"]}),
    ("ING", "« école d'ingé après un BUT »", "chercher_connaissance", {"question": "entrer en école d'ingénieur après un BUT ou un BTS"}),
    ("prépa", "« qu'est-ce qu'on fait après une prépa »", "chercher_connaissance", {"question": "qu'est-ce qu'on fait après une prépa", "theme": "T5"}),
    ("prépa", "« combien de places dans les écoles après prépa »", "chercher_connaissance", {"question": "combien de places dans les écoles d'ingénieurs après prépa"}),
]
# Lot A : cas neufs (conception, section 3 ; demande c de Jarvis du 21/11)
F.update({"TPC": "psup:11399", "D2": "psup:10059"})   # fiches témoins hors de Lyon : aucune TPC ni D2 à Lyon (base servie)
C += [
    ("TPC", "sigle", "suites", {"mention": "TPC"}),
    ("TPC", "nom complet", "suites", {"mention": "classe préparatoire technologie, physique et chimie"}),
    ("TPC", "par la fiche", "suites", {"id": F["TPC"]}),
    ("TPC", "« ça mène où » (sigle)", "metiers", {"mention": "TPC"}),
    ("D2", "sigle", "suites", {"mention": "D2"}),
    ("D2", "par la fiche", "suites", {"id": F["D2"]}),
    ("ECT", "« en ECT, combien de places à la BCE »", "suites", {"mention": "ECT", "concours": "BCE"}),
    ("ECG", "« ECG, HEC » (une école, pas une banque)", "suites", {"mention": "ECG", "concours": "HEC"}),
    ("TB", "« TB » seul", "suites", {"mention": "TB"}),
    ("TB", "« j'ai eu TB au bac » (pas la prépa)", "suites", {"mention": "j'ai eu TB au bac"}),
    ("TB", "« mention TB » (pas la prépa)", "suites", {"mention": "mention TB"}),
    ("TB", "« bac TB » (pas la prépa)", "suites", {"mention": "bac TB"}),
    ("BCPST", "« prépa véto » (nom d'usage)", "suites", {"mention": "prépa véto"}),
    ("PTSI", "« PT* »", "suites", {"mention": "PT*"}),
]

ECOLE = re.compile(r"école|ecole|Centrale|Mines|Polytech|INSA|ENS\b|HEC|ESSEC|ESCP|Ecricome|BCE", re.I)
CONCOURS = re.compile(r"concours|banque|CCINP|Mines-Ponts|Centrale-Supélec|Agro|BCE|Ecricome|SCEI", re.I)
PLACES = re.compile(r"\bplaces?\b", re.I)
DEUXIEME = re.compile(r"\b(MP|MPI|PSI|PC|PT|TSI|BCPST|ECG|ECT)\b(?! ?2I| ?SI| ?ST)|seconde année|2e année|deuxième année")
HORS = re.compile(r"pas encore (le détail|relue)", re.I)

out = []
for voie, form, outil, args in C:
    try:
        t = o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation()).texte
        err = None
    except Exception as e:  # noqa: BLE001 - une exception est une sortie du test
        t, err = "", f"{type(e).__name__}: {e}"
    ids = set(re.findall(r"psup(?:_app)?:\d+", t))
    out.append({"voie": voie, "formulation": form, "outil": outil, "arguments": args, "erreur": err,
                "fiches_cpge": len(ids & set().union(*PAR_FILIERE.values())), "fiches_ingenieur": len(ids & ING),
                "fiches_rendues": len(ids), "hors_lot": bool(HORS.search(t)), "dit_2e_annee": bool(DEUXIEME.search(t)),
                "dit_concours": bool(CONCOURS.search(t)), "dit_ecole": bool(ECOLE.search(t)),
                "dit_places": bool(PLACES.search(t)), "longueur": len(t), "texte": t})
json.dump({"code": mod.__file__.replace(racine, "<git archive>"), "base": base, "cas": out},
          open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in out:
    print(f"{x['voie']:7} | {x['outil']:21} | {x['formulation'][:44]:44} | err={bool(x['erreur'])!s:5} "
          f"cpge={x['fiches_cpge']:3} ing={x['fiches_ingenieur']:3}/{x['fiches_rendues']:3} hors={x['hors_lot']!s:5} "
          f"2e={x['dit_2e_annee']!s:5} conc={x['dit_concours']!s:5} ec={x['dit_ecole']!s:5} pl={x['dit_places']!s:5} "
          f"| {(x['erreur'] or x['texte'])[:110]!r}")
