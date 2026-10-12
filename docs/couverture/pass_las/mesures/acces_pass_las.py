"""Test d'accès METHODE.md (règle 1) pour le lot PASS/LAS, hors ligne, aucun modèle.

Code : racine passée en argument (git archive du commit mesuré), base passée en argument. À lancer sous `unshare -rn`
(aucun réseau : `chercher_connaissance` n'a alors que son repli lexical, ce qui est dit dans la sortie ; en prod il est
sémantique, donc ses cases vertes sont un minimum et ses cases rouges sont à relire).
Pour chaque (type, formulation, outil, arguments) : la sortie entière, le nombre de fiches rendues de chaque type du lot,
et des indicateurs de contenu. Deux lectures distinctes :
- ACCÈS : la formulation trouve-t-elle une fiche du type (outils de recherche) ou la reconnaît-elle (metiers, suites) ?
- CONTENU : une fois la fiche trouvée, l'outil dit-il la suite (filières MMOPK candidatables, places en 2e année, deux
  candidatures, poursuite en licence ou LAS 2 en cas d'échec, réforme 2027) ?

    python -I acces_pass_las.py <racine_code> <base.sqlite> <sortie.json>
"""
import json, re, sqlite3, sys

racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.v2 import outils as mod
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation

assert mod.__file__.startswith(racine), mod.__file__
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
IDS = {t: {r[0] for r in con.execute("SELECT id FROM formation WHERE type=?", (t,))} for t in ("pass", "las")}
# Comptes de la remesure du 09/10 (couverture-2026-10-09) : un écart arrête la mesure (autre base que celle relue).
assert (len(IDS["pass"]), len(IDS["las"])) == (287, 513), {k: len(v) for k, v in IDS.items()}
LICENCES = {r[0] for r in con.execute("SELECT id FROM formation WHERE type='licence'")}
PASS_CLERMONT, PASS_LILLE_MATHS, PASS_PARIS = "psup:26626", "psup:29183", "psup:28097"
LAS_LIMOGES, LAS_POITIERS_MATHS, LAS_INALCO, LAS_STRASBOURG = "psup:26472", "psup:28736", "psup:29588", "psup:29215"

o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)

C = [  # (type, formulation, outil, arguments)
    # --- metiers : « X ça mène où »
    ("PASS", "sigle", "metiers", {"mention": "PASS"}),
    ("PASS", "nom complet", "metiers", {"mention": "parcours d'accès spécifique santé"}),
    ("PASS", "« PASS médecine »", "metiers", {"mention": "PASS médecine"}),
    ("PASS", "par la fiche", "metiers", {"id": PASS_CLERMONT}),
    ("LAS", "sigle", "metiers", {"mention": "LAS"}),
    ("LAS", "nom complet", "metiers", {"mention": "licence accès santé"}),
    ("LAS", "« LAS maths »", "metiers", {"mention": "licence accès santé mathématiques"}),
    ("LAS", "par la fiche", "metiers", {"id": LAS_POITIERS_MATHS}),
    ("LAS", "par la fiche (INALCO, sans faculté de santé)", "metiers", {"id": LAS_INALCO}),
    ("santé", "« je veux être médecin » (métier)", "metiers", {"metier": "médecin"}),
    ("santé", "« sage-femme » (métier)", "metiers", {"metier": "sage-femme"}),
    ("santé", "« kiné » (métier)", "metiers", {"metier": "masseur-kinésithérapeute"}),
    # --- suites : « et après », « si je rate »
    ("PASS", "sigle", "suites", {"mention": "PASS"}),
    ("PASS", "par la fiche", "suites", {"id": PASS_CLERMONT}),
    ("LAS", "sigle", "suites", {"mention": "LAS"}),
    ("LAS", "par la fiche", "suites", {"id": LAS_POITIERS_MATHS}),
    ("LAS", "par la fiche (INALCO)", "suites", {"id": LAS_INALCO}),
    # --- chercher_formations : trouver les fiches
    ("PASS", "type pass", "chercher_formations", {"types": ["pass"]}),
    ("PASS", "sigle en intitulé", "chercher_formations", {"intitule_contient": "PASS"}),
    ("PASS", "nom complet", "chercher_formations", {"intitule_contient": "parcours d'accès spécifique santé"}),
    ("PASS", "« PASS à Lille »", "chercher_formations", {"types": ["pass"], "communes": ["Lille"]}),
    ("PASS", "« PASS à Poitiers » (aucun : Poitiers n'a que des LAS)", "chercher_formations", {"types": ["pass"], "communes": ["Poitiers"]}),
    ("PASS", "« PASS option maths »", "chercher_formations", {"types": ["pass"], "intitule_contient": "mathématiques"}),
    ("PASS", "« première année de médecine »", "chercher_formations", {"intitule_contient": "médecine"}),
    ("PASS", "domaine santé", "chercher_formations", {"types": ["pass"], "domaines": ["sante"]}),
    ("LAS", "type las", "chercher_formations", {"types": ["las"]}),
    ("LAS", "sigle en intitulé", "chercher_formations", {"intitule_contient": "LAS"}),
    ("LAS", "« L.AS » en intitulé", "chercher_formations", {"intitule_contient": "L.AS"}),
    ("LAS", "nom complet", "chercher_formations", {"intitule_contient": "accès santé"}),
    ("LAS", "« LAS maths à Poitiers »", "chercher_formations", {"types": ["las"], "communes": ["Poitiers"], "domaines": ["maths"]}),
    ("LAS", "« licence » (la description dit qu'elle inclut les LAS)", "chercher_formations", {"types": ["licence"], "communes": ["Poitiers"], "domaines": ["maths"]}),
    ("LAS", "« LAS à Nancy »", "chercher_formations", {"types": ["las"], "communes": ["Nancy"]}),
    # --- trouver_formation : la formation nommée par l'élève
    ("PASS", "« PASS Lille »", "trouver_formation", {"texte": "PASS", "commune": "Lille"}),
    ("PASS", "« PASS de Limoges option physique »", "trouver_formation", {"texte": "PASS Limoges option physique"}),
    ("PASS", "« la PACES à Grenoble » (ancien nom)", "trouver_formation", {"texte": "PACES", "commune": "Grenoble"}),
    ("PASS", "« médecine à Grenoble »", "trouver_formation", {"texte": "médecine", "commune": "Grenoble"}),
    ("PASS", "« première année de médecine »", "trouver_formation", {"texte": "première année de médecine"}),
    ("LAS", "« LAS maths Poitiers »", "trouver_formation", {"texte": "LAS maths", "commune": "Poitiers"}),
    ("LAS", "« licence accès santé droit Bordeaux »", "trouver_formation", {"texte": "licence accès santé droit", "commune": "Bordeaux"}),
    ("LAS", "« L.AS psycho »", "trouver_formation", {"texte": "L.AS psychologie"}),
    # --- lire_fiche : « c'est quoi X », « X ça mène où » une fois la fiche trouvée
    ("PASS", "« c'est quoi / ça mène où » (fiche Clermont)", "lire_fiche", {"id": PASS_CLERMONT, "detail": True}),
    ("PASS", "fiche Lille option maths", "lire_fiche", {"id": PASS_LILLE_MATHS, "detail": True}),
    ("PASS", "fiche Paris Cité", "lire_fiche", {"id": PASS_PARIS, "detail": True}),
    ("LAS", "fiche Limoges", "lire_fiche", {"id": LAS_LIMOGES, "detail": True}),
    ("LAS", "fiche Poitiers maths", "lire_fiche", {"id": LAS_POITIERS_MATHS, "detail": True}),
    ("LAS", "fiche INALCO (sans faculté de santé)", "lire_fiche", {"id": LAS_INALCO, "detail": True}),
    ("LAS", "fiche Strasbourg", "lire_fiche", {"id": LAS_STRASBOURG, "detail": True}),
    # --- chercher_connaissance (repli lexical sans réseau)
    ("PASS", "« c'est quoi le PASS »", "chercher_connaissance", {"question": "c'est quoi le PASS"}),
    ("PASS", "« PASS ou LAS »", "chercher_connaissance", {"question": "PASS ou LAS, que choisir pour faire médecine"}),
    ("PASS", "« combien de fois on peut tenter médecine »", "chercher_connaissance", {"question": "en PASS ou en LAS, on peut tenter médecine combien de fois"}),
    ("PASS", "« si je rate le PASS »", "chercher_connaissance", {"question": "j'ai raté mon PASS, je fais quoi"}),
    ("PASS", "« redoubler le PASS »", "chercher_connaissance", {"question": "peut-on redoubler le PASS"}),
    ("PASS", "« choisir sa mineure »", "chercher_connaissance", {"question": "quelle mineure choisir en PASS"}),
    ("LAS", "« LAS 2 après un PASS »", "chercher_connaissance", {"question": "LAS 2 après un PASS validé mais pas classé"}),
    ("LAS", "« LAS sans fac de médecine »", "chercher_connaissance", {"question": "LAS dans une université sans faculté de médecine, où candidater"}),
    ("santé", "« réforme 2027 »", "chercher_connaissance", {"question": "réforme PASS LAS rentrée 2027"}),
    ("santé", "« je suis en terminale, PASS ou nouveau système »", "chercher_connaissance", {"question": "je suis en terminale cette année, je rentre en 2027, PASS ou nouvelle première année"}),
    ("santé", "« kiné par STAPS »", "chercher_connaissance", {"question": "devenir kiné en passant par STAPS ou PASS"}),
]
MMOPK = re.compile(r"m[ée]decine|pharmacie|odontologie|ma[ïi]eutique|kin[ée]sith", re.I)
PLACES_2A = re.compile(r"capacit[ée]s?_mmopk|places? (offertes )?en (2e|deuxi[èe]me) ann[ée]e|capacités d'accueil", re.I)
DEUX = re.compile(r"deux fois sa candidature|deux candidatures|au moins deux des formations", re.I)
ECHEC = re.compile(r"LAS ?2|deuxi[èe]me ann[ée]e de (licence|LAS)|r[ée]orient|ne peut pas redoubler|redoublement", re.I)
REFORME = re.compile(r"2027|r[ée]forme", re.I)
PASSAGE = re.compile(r"passage_mmopk|Passage en MMOPK|passage_pass_las", re.I)

out = []
for typ, form, outil, args in C:
    try:
        t = o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation()).texte
        err = None
    except Exception as e:  # noqa: BLE001 - une exception est une sortie du test, pas une panne du test
        t, err = "", f"{type(e).__name__}: {e}"
    ids = set(re.findall(r"psup(?:_app)?:\d+", t))
    out.append({"type": typ, "formulation": form, "outil": outil, "arguments": args, "erreur": err,
                "fiches": {k: len(ids & v) for k, v in IDS.items()}, "licences": len(ids & LICENCES),
                "fiches_rendues": len(ids),
                "refus": t.lstrip().lower().startswith(("erreur", "refus")) or "inconnu" in t[:300].lower(),
                "dit_mmopk": bool(MMOPK.search(t)), "dit_places_2a": bool(PLACES_2A.search(t)),
                "dit_deux_candidatures": bool(DEUX.search(t)), "dit_echec": bool(ECHEC.search(t)),
                "dit_reforme": bool(REFORME.search(t)), "dit_passage": bool(PASSAGE.search(t)), "texte": t})
json.dump({"code": mod.__file__.replace(racine, "<git archive>"), "base": base, "cas": out},
          open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in out:
    f = x["fiches"]
    print(f"{x['type']:5} | {x['outil']:21} | {x['formulation'][:40]:40} | err={bool(x['erreur'])!s:5} "
          f"pass={f['pass']:3} las={f['las']:3} lic={x['licences']:3}/{x['fiches_rendues']:3} "
          f"mmopk={x['dit_mmopk']!s:5} pl2a={x['dit_places_2a']!s:5} deux={x['dit_deux_candidatures']!s:5} "
          f"echec={x['dit_echec']!s:5} ref={x['dit_reforme']!s:5} | {(x['erreur'] or x['texte'])[:140]!r}")
