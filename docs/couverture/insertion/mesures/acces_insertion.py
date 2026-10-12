"""Test d'accès METHODE.md (règle 1) pour le lot insertion, hors ligne (unshare -rn), aucun modèle.
Le lot n'ajoute aucun type de formation : il ajoute un chiffre à des fiches existantes. Deux lectures :
- ACCÈS : les mots d'un élève (nom actuel, ANCIEN nom du diplôme, sigle, « en alternance », « ça mène où ») trouvent-ils
  les fiches du périmètre ?
- CONTENU : la fiche trouvée dit-elle aujourd'hui une insertion, et laquelle (taux, poursuite, raison du manque) ?
    python -I acces_insertion.py <racine_code> <base.sqlite> <perimetre_ids.json> <sortie.json>"""
import json, re, sqlite3, sys

racine, base, perim, sortie = sys.argv[1:5]
sys.path.insert(0, racine)
from src.v2 import outils as mod
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation

assert mod.__file__.startswith(racine), mod.__file__
G = json.load(open(perim))
assert {k: len(v) for k, v in G.items()} == {"sante_62": 62, "app_40": 40, "licences_163": 163, "licences_I_17": 17}
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
SPEC = {r[0]: r[1] or "" for r in con.execute("SELECT id, specialite FROM formation")}
BM = {i for i in G["sante_62"] if "Biologie" in SPEC[i]}
DN = {i for i in G["sante_62"] if "Diététique" in SPEC[i]}
assert (len(BM), len(DN)) == (34, 28), (len(BM), len(DN))
TOUS_BM = {i for i, s in SPEC.items() if s == "spécialité Biologie médicale"}
TOUS_DN = {i for i, s in SPEC.items() if s == "spécialité Diététique et nutrition"}
APP = set(G["app_40"]); LIC = set(G["licences_163"])
GR = {"BM34": BM, "DN28": DN, "BM_tous": TOUS_BM, "DN_tous": TOUS_DN, "app40": APP, "lic163": LIC}

o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)
C = [
    # BTS Biologie médicale, ex « Analyses de biologie médicale » (ABM)
    ("BM", "nom actuel", "chercher_formations", {"intitule_contient": "biologie médicale"}),
    ("BM", "ancien nom", "chercher_formations", {"intitule_contient": "analyses de biologie médicale"}),
    ("BM", "sigle ancien « ABM »", "trouver_formation", {"texte": "BTS ABM"}),
    ("BM", "« BTS analyses de biologie médicale à Lyon »", "trouver_formation", {"texte": "BTS analyses de biologie médicale", "commune": "Lyon"}),
    ("BM", "« BTS biologie médicale »", "trouver_formation", {"texte": "BTS biologie médicale"}),
    ("BM", "« ça mène où » (mention)", "metiers", {"mention": "BTS Biologie médicale"}),
    ("BM", "« ça mène où » (ancien nom)", "metiers", {"mention": "BTS Analyses de biologie médicale"}),
    ("BM", "« technicien de laboratoire » (métier)", "metiers", {"metier": "technicien de laboratoire d'analyses médicales"}),
    ("BM", "« c'est quoi » fiche Marie Curie", "lire_fiche", {"id": "psup:10062", "detail": True}),
    # BTS Diététique et nutrition, ex « Diététique »
    ("DN", "nom actuel", "chercher_formations", {"intitule_contient": "diététique et nutrition"}),
    ("DN", "ancien nom", "chercher_formations", {"intitule_contient": "diététique"}),
    ("DN", "« BTS diététique Montpellier »", "trouver_formation", {"texte": "BTS diététique", "commune": "Montpellier"}),
    ("DN", "« BTS diététique et nutrition »", "trouver_formation", {"texte": "BTS diététique et nutrition"}),
    ("DN", "« ça mène où » (mention)", "metiers", {"mention": "BTS Diététique et nutrition"}),
    ("DN", "« ça mène où » (ancien nom)", "metiers", {"mention": "BTS Diététique"}),
    ("DN", "« diététicien » (métier)", "metiers", {"metier": "diététicien"}),
    ("DN", "« c'est quoi » fiche Jean Jaurès", "lire_fiche", {"id": "psup:15945", "detail": True}),
    # BTS info en apprentissage
    ("APP", "« BTS SIO en alternance »", "chercher_formations", {"intitule_contient": "services informatiques aux organisations", "apprentissage": True}),
    ("APP", "« BTS SIO en alternance à Paris »", "chercher_formations", {"intitule_contient": "services informatiques", "apprentissage": True, "communes": ["Paris"]}),
    ("APP", "« BTS CIEL en apprentissage à Rennes »", "chercher_formations", {"intitule_contient": "cybersécurité", "apprentissage": True, "communes": ["Rennes"]}),
    ("APP", "« BTS SIO alternance Lyon »", "trouver_formation", {"texte": "BTS SIO en alternance", "commune": "Lyon"}),
    ("APP", "« BTS SIO apprentissage CERFAL »", "trouver_formation", {"texte": "BTS SIO apprentissage Cerfal"}),
    ("APP", "« ça mène où » fiche CERFAL", "metiers", {"id": "psup_app:9532"}),
    ("APP", "fiche CERFAL (taux d'emploi CFA)", "lire_fiche", {"id": "psup_app:9532", "detail": True}),
    ("APP", "fiche Sciences-U (poursuite seule CFA)", "lire_fiche", {"id": "psup_app:29486", "detail": True}),
    ("APP", "fiche CIEL UIMM (SN prédécesseur CFA)", "lire_fiche", {"id": "psup_app:20062", "detail": True}),
    # Licences maths / info / MIASHS
    ("LIC", "« licence maths Rennes »", "chercher_formations", {"types": ["licence"], "domaines": ["maths"], "communes": ["Rennes"]}),
    ("LIC", "« licence info Créteil »", "trouver_formation", {"texte": "licence informatique", "commune": "Créteil"}),
    ("LIC", "« licence MIASHS »", "chercher_formations", {"intitule_contient": "MIASHS"}),
    ("LIC", "« licence maths ça mène où »", "metiers", {"mention": "licence Mathématiques"}),
    ("LIC", "« licence info ça mène où »", "metiers", {"mention": "licence Informatique"}),
    ("LIC", "« licence MIASHS ça mène où »", "metiers", {"mention": "licence MIASHS"}),
    ("LIC", "« et après la licence maths » (suites)", "suites", {"mention": "Mathématiques"}),
    ("LIC", "fiche maths Rennes", "lire_fiche", {"id": "psup:19305", "detail": True}),
    ("LIC", "fiche info UPEC", "lire_fiche", {"id": "psup:23855", "detail": True}),
    ("LIC", "fiche MIASHS Grenoble", "lire_fiche", {"id": "psup:32005", "detail": True}),
]
INS = re.compile(r"insertion|taux d'emploi|emploi salari|poursuite d'[ée]tudes|InserJeunes|InserSup", re.I)
MANQUE = re.compile(r"non disponible|ne publie pas|ne diffuse|pas dans les jeux|n'est pas (mesur|publi)", re.I)
PCT_EMPLOI = re.compile(r"(emploi|poursuite)[^\n]{0,80}\d+(?:[.,]\d+)? ?%", re.I)
NATIONAL = re.compile(r"national", re.I)
ANCIEN = re.compile(r"analyses de biologie|di[ée]t[ée]tique\b(?! et)|pr[ée]d[ée]cesseur", re.I)
out = []
for typ, form, outil, args in C:
    try:
        t, err = o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation()).texte, None
    except Exception as e:  # noqa: BLE001
        t, err = "", f"{type(e).__name__}: {e}"
    ids = set(re.findall(r"psup(?:_app)?:\d+", t))
    out.append({"type": typ, "formulation": form, "outil": outil, "arguments": args, "erreur": err,
                "fiches": {k: len(ids & v) for k, v in GR.items()}, "fiches_rendues": len(ids),
                "dit_insertion": bool(INS.search(t)), "dit_manque": bool(MANQUE.search(t)),
                "dit_pct": bool(PCT_EMPLOI.search(t)), "dit_national": bool(NATIONAL.search(t)),
                "dit_ancien_nom": bool(ANCIEN.search(t)), "texte": t})
json.dump({"code": mod.__file__.replace(racine, "<git archive>"), "base": base, "cas": out},
          open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in out:
    f = x["fiches"]
    print(f"{x['type']:3} | {x['outil']:19} | {x['formulation'][:42]:42} | err={bool(x['erreur'])!s:5} "
          + " ".join(f"{k}={v}" for k, v in f.items()) + f" /{x['fiches_rendues']} | ins={x['dit_insertion']!s:5} "
          f"manque={x['dit_manque']!s:5} pct={x['dit_pct']!s:5} nat={x['dit_national']!s:5} ancien={x['dit_ancien_nom']!s:5}")
