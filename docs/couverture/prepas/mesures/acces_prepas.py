"""Test d'accès METHODE.md (règle 1) pour les prépas du lot (MPSI, MP2I, CUPGE), hors ligne, aucun modèle.

Code : racine passée en argument (git archive du commit mesuré), base passée en argument. À lancer sous `unshare -rn`
(aucun réseau : `chercher_connaissance` n'a alors que son repli lexical, ce qui est dit dans la sortie).
Pour chaque (type, formulation, outil, arguments) : la sortie entière, le nombre de fiches rendues de chaque type du lot,
et des indicateurs de contenu (2e année nommée, concours ou banque, école, métier). Deux lectures distinctes :
- ACCÈS : la formulation trouve-t-elle une fiche du type (outils de recherche) ou la reconnaît-elle (metiers, suites) ?
- CONTENU : une fois la fiche trouvée, l'outil dit-il quelque chose de la suite (2e année, concours) ?

    python -I acces_prepas.py <racine_code> <base.sqlite> <sortie.json>
"""
import json, re, sqlite3, sys

racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.v2 import outils as mod
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation

assert mod.__file__.startswith(racine), mod.__file__
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
IDS = {
    "MPSI": {r[0] for r in con.execute("SELECT id FROM formation WHERE type='cpge' AND filiere='MPSI'")},
    "MP2I": {r[0] for r in con.execute("SELECT id FROM formation WHERE type='cpge' AND filiere='MP2I'")},
    "CUPGE": {r[0] for r in con.execute("SELECT id FROM formation WHERE type='cupge'")},
}
# Comptes de comptes-base.md (Q2, Q1) : un écart arrête la mesure (autre base que celle relue).
assert (len(IDS["MPSI"]), len(IDS["MP2I"]), len(IDS["CUPGE"])) == (124, 41, 14), {k: len(v) for k, v in IDS.items()}
AUTRES_CPGE = {r[0] for r in con.execute("SELECT id FROM formation WHERE type='cpge'")} - IDS["MPSI"] - IDS["MP2I"]
MPSI, MPSI_LYON, MP2I, CUPGE = "psup:10926", "psup:8182", "psup:32116", "psup:8340"   # Parc des Loges, du Parc, Clemenceau, Lyon 1

o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)

C = [  # (type, formulation, outil, arguments)
    # --- metiers : « X ça mène où », par le nom, le sigle, la fiche
    ("MPSI", "sigle", "metiers", {"mention": "MPSI"}),
    ("MPSI", "sigle avec CPGE", "metiers", {"mention": "CPGE MPSI"}),
    ("MPSI", "nom complet", "metiers", {"mention": "classe préparatoire mathématiques, physique et sciences de l'ingénieur"}),
    ("MPSI", "« prépa maths »", "metiers", {"mention": "prépa maths"}),
    ("MPSI", "par la fiche", "metiers", {"id": MPSI}),
    ("MP2I", "sigle", "metiers", {"mention": "MP2I"}),
    ("MP2I", "nom complet", "metiers", {"mention": "classe préparatoire mathématiques, physique, ingénierie et informatique"}),
    ("MP2I", "par la fiche", "metiers", {"id": MP2I}),
    ("CUPGE", "sigle", "metiers", {"mention": "CUPGE"}),
    ("CUPGE", "nom complet", "metiers", {"mention": "cycle universitaire préparatoire aux grandes écoles"}),
    ("CUPGE", "par la fiche", "metiers", {"id": CUPGE}),
    ("prépa", "« classe prépa »", "metiers", {"mention": "classe préparatoire aux grandes écoles"}),
    ("prépa", "« après une prépa » (métier visé)", "metiers", {"metier": "ingénieur"}),
    # --- suites : seul outil qui parle de « suites » (licences seulement aujourd'hui)
    ("MPSI", "« qu'est-ce qu'on fait après une MPSI »", "suites", {"mention": "MPSI"}),
    ("MPSI", "par la fiche", "suites", {"id": MPSI}),
    ("MP2I", "par la fiche", "suites", {"id": MP2I}),
    ("CUPGE", "par la fiche", "suites", {"id": CUPGE}),
    # --- chercher_formations : trouver les fiches
    ("MPSI", "sigle, type cpge", "chercher_formations", {"types": ["cpge"], "intitule_contient": "MPSI"}),
    ("MPSI", "sigle seul", "chercher_formations", {"intitule_contient": "MPSI"}),
    ("MPSI", "sigle en filière", "chercher_formations", {"filieres": ["MPSI"]}),
    ("MPSI", "« MPSI à Lyon »", "chercher_formations", {"intitule_contient": "MPSI", "communes": ["Lyon"]}),
    ("MPSI", "nom complet", "chercher_formations", {"intitule_contient": "mathématiques, physique et sciences de l'ingénieur"}),
    ("MPSI", "« prépa maths » (domaine)", "chercher_formations", {"types": ["cpge"], "domaines": ["maths"]}),
    ("MPSI", "« prépa maths » (intitulé)", "chercher_formations", {"intitule_contient": "prépa maths"}),
    ("MPSI", "« classe préparatoire » (intitulé)", "chercher_formations", {"intitule_contient": "classe préparatoire"}),
    ("MPSI", "« prépa ou licence maths »", "chercher_formations", {"types": ["cpge", "licence"], "domaines": ["maths"]}),
    ("MP2I", "sigle, type cpge", "chercher_formations", {"types": ["cpge"], "intitule_contient": "MP2I"}),
    ("MP2I", "sigle en filière", "chercher_formations", {"filieres": ["MP2I"]}),
    ("MP2I", "« prépa info » (domaine)", "chercher_formations", {"types": ["cpge"], "domaines": ["info"]}),
    ("MP2I", "nom complet", "chercher_formations", {"intitule_contient": "mathématiques, physique, ingénierie et informatique"}),
    ("CUPGE", "type cupge", "chercher_formations", {"types": ["cupge"]}),
    ("CUPGE", "sigle", "chercher_formations", {"intitule_contient": "CUPGE"}),
    ("CUPGE", "nom complet", "chercher_formations", {"intitule_contient": "cycle universitaire préparatoire aux grandes écoles"}),
    ("CUPGE", "« prépa intégrée / à la fac »", "chercher_formations", {"intitule_contient": "préparatoire"}),
    # --- trouver_formation : la formation nommée par l'élève
    ("MPSI", "sigle", "trouver_formation", {"texte": "MPSI"}),
    ("MPSI", "« MPSI à Lyon »", "trouver_formation", {"texte": "MPSI", "commune": "Lyon"}),
    ("MPSI", "« la MPSI du lycée du Parc »", "trouver_formation", {"texte": "MPSI lycée du Parc"}),
    ("MPSI", "« prépa maths »", "trouver_formation", {"texte": "prépa maths"}),
    ("MPSI", "nom complet", "trouver_formation", {"texte": "classe préparatoire mathématiques physique sciences de l'ingénieur"}),
    ("MP2I", "« MP2I à Clemenceau »", "trouver_formation", {"texte": "MP2I Clemenceau"}),
    ("MP2I", "sigle", "trouver_formation", {"texte": "MP2I"}),
    ("CUPGE", "sigle", "trouver_formation", {"texte": "CUPGE"}),
    ("CUPGE", "« la prépa de Lyon 1 »", "trouver_formation", {"texte": "prépa université Lyon 1"}),
    ("CUPGE", "nom complet", "trouver_formation", {"texte": "cycle universitaire préparatoire aux grandes écoles"}),
    # --- lire_fiche : « c'est quoi X », « X ça mène où » une fois la fiche trouvée
    ("MPSI", "« c'est quoi / ça mène où » (fiche)", "lire_fiche", {"id": MPSI_LYON, "detail": True}),
    ("MP2I", "« c'est quoi / ça mène où » (fiche)", "lire_fiche", {"id": MP2I, "detail": True}),
    ("CUPGE", "« c'est quoi / ça mène où » (fiche)", "lire_fiche", {"id": CUPGE, "detail": True}),
    # --- K0, cases ajoutées par le lot (CONCEPTION-lot-prepas.md, section 6)
    ("MPSI", "« MP étoile »", "metiers", {"mention": "MP étoile"}),
    ("MPSI", "« MP* »", "suites", {"mention": "MP*"}),
    ("MPSI", "« MPSI, Polytechnique ? » (concours X)", "suites", {"mention": "MPSI", "concours": "Polytechnique"}),
    ("MPSI", "« l'X » (concours)", "suites", {"mention": "MPSI", "concours": "X-ENS"}),
    ("MPSI", "« Mines-Ponts » (concours)", "suites", {"mention": "MPSI", "concours": "Mines-Ponts"}),
    ("prépa", "« 5/2, trois ans de prépa »", "suites", {"mention": "prépa"}),
    ("MP2I", "« MPI ou MP après MP2I »", "suites", {"id": MP2I}),
    # --- chercher_connaissance (hors liste de METHODE.md, lu pour « c'est quoi » ; repli lexical sans réseau)
    ("prépa", "« qu'est-ce qu'on fait après une prépa »", "chercher_connaissance", {"question": "qu'est-ce qu'on fait après une prépa", "theme": "T5"}),
    ("MPSI", "« c'est quoi une MPSI »", "chercher_connaissance", {"question": "c'est quoi une MPSI"}),
    ("prépa", "« prépa ou licence maths »", "chercher_connaissance", {"question": "prépa ou licence maths, que choisir"}),
]
DEUXIEME = re.compile(r"\b(MP|MPI|PSI|PC|PT)\b(?! ?2I)|seconde année|2e année|deuxième année")
CONCOURS = re.compile(r"concours|banque|CCINP|Mines|Centrale|SCEI", re.I)
ECOLE = re.compile(r"école d'ingénieur|grande école|écoles d'ingénieurs", re.I)

out = []
for typ, form, outil, args in C:
    try:
        t = o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation()).texte
        err = None
    except Exception as e:  # noqa: BLE001 - une exception est une sortie du test, pas une panne du test
        t, err = "", f"{type(e).__name__}: {e}"
    ids = set(re.findall(r"psup(?:_app)?:\d+", t))
    out.append({"type": typ, "formulation": form, "outil": outil, "arguments": args, "erreur": err,
                "fiches": {k: len(ids & v) for k, v in IDS.items()}, "autres_cpge": len(ids & AUTRES_CPGE),
                "fiches_rendues": len(ids), "refus": t.lstrip().lower().startswith(("erreur", "refus")) or "inconnu" in t[:300].lower(),
                "dit_2e_annee": bool(DEUXIEME.search(t)), "dit_concours": bool(CONCOURS.search(t)),
                "dit_ecole": bool(ECOLE.search(t)), "texte": t})
json.dump({"code": mod.__file__.replace(racine, "<git archive>"), "base": base, "cas": out},
          open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in out:
    f = x["fiches"]
    print(f"{x['type']:5} | {x['outil']:21} | {x['formulation'][:38]:38} | err={bool(x['erreur'])!s:5} "
          f"mpsi={f['MPSI']:3} mp2i={f['MP2I']:3} cupge={f['CUPGE']:3} autres={x['autres_cpge']:3}/{x['fiches_rendues']:3} "
          f"2e={x['dit_2e_annee']!s:5} conc={x['dit_concours']!s:5} | {(x['erreur'] or x['texte'])[:150]!r}")
