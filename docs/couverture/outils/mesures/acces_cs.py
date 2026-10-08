"""Test d'accès METHODE.md (règle 1) pour les CS, hors ligne, aucun modèle. Code : racine passée en argument (git archive),
base passée en argument. Pour chaque (formulation, outil, arguments) : la sortie entière, et si elle trouve une fiche CS
(psup id dont l'intitulé commence par « Certificat de Spécialisation ») ou le diplôme dn:cs:, et si elle dit la durée.

    python -I acces_cs.py <racine_code> <base.sqlite> <sortie.json>
"""
import json, re, sys, sqlite3
racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.v2 import outils as mod
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation
assert mod.__file__.startswith(racine), mod.__file__
con = sqlite3.connect(base)
CS_IDS = {r[0] for r in con.execute("SELECT id FROM formation WHERE intitule LIKE 'Certificat de Sp%'")}
assert len(CS_IDS) == 82, len(CS_IDS)
cyb = con.execute("SELECT id FROM formation WHERE intitule LIKE 'Certificat de Sp%' AND filiere='Cybersécurité' AND apprentissage=0 ORDER BY id LIMIT 1").fetchone()[0]
sno = "psup:33625"   # la fiche lue par le modèle aux rebancs (M2)
o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)

C = [  # (cs, formulation, outil, arguments)
 ("cyber", "nom complet", "metiers", {"mention": "certificat de spécialisation cybersécurité"}),
 ("cyber", "sigle", "metiers", {"mention": "CS cybersécurité"}),
 ("cyber", "sigle court", "metiers", {"mention": "CS cyber"}),
 ("cyber", "par la fiche", "metiers", {"id": cyb}),
 ("cyber", "c'est un BTS ?", "metiers", {"mention": "BTS cybersécurité"}),
 ("sno", "nom complet", "metiers", {"mention": "certificat de spécialisation services numériques aux organisations"}),
 ("sno", "sigle", "metiers", {"mention": "CS services numériques aux organisations"}),
 ("sno", "sigle de filière", "metiers", {"mention": "CS SNO"}),
 ("sno", "par la fiche", "metiers", {"id": sno}),
 ("sno", "c'est un BTS ?", "metiers", {"mention": "BTS services numériques aux organisations"}),
 ("cyber", "nom complet", "chercher_formations", {"intitule_contient": "certificat de spécialisation cybersécurité"}),
 ("cyber", "sigle", "chercher_formations", {"intitule_contient": "CS cybersécurité"}),
 ("cyber", "filière", "chercher_formations", {"filieres": ["Cybersécurité"]}),
 ("cyber", "c'est un BTS ? (types bts)", "chercher_formations", {"types": ["bts"], "intitule_contient": "cybersécurité"}),
 ("cyber", "type autre", "chercher_formations", {"types": ["autre"], "intitule_contient": "cybersécurité"}),
 ("cyber", "type cs", "chercher_formations", {"types": ["cs"], "intitule_contient": "cybersécurité"}),
 ("sno", "nom complet", "chercher_formations", {"intitule_contient": "certificat de spécialisation services numériques aux organisations"}),
 ("sno", "sigle", "chercher_formations", {"intitule_contient": "CS services numériques aux organisations"}),
 ("sno", "nom sans CS", "chercher_formations", {"intitule_contient": "services numériques aux organisations"}),
 ("sno", "filière", "chercher_formations", {"filieres": ["Services numériques aux organisations"]}),
 ("sno", "c'est un BTS ? (types bts, D2)", "chercher_formations", {"types": ["bts"], "intitule_contient": "services numériques aux organisations"}),
 ("sno", "c'est un BTS ? (types bts, filière)", "chercher_formations", {"types": ["bts"], "filieres": ["Services numériques aux organisations"]}),
 ("sno", "type autre", "chercher_formations", {"types": ["autre"], "filieres": ["Services numériques aux organisations"]}),
 ("sno", "lister les filières BTS (D2)", "lister_valeurs", {"champ": "filiere", "types": ["bts"]}),
 ("tous", "lister les types", "lister_valeurs", {"champ": "type"}),
 ("cyber", "nom complet", "trouver_formation", {"texte": "certificat de spécialisation cybersécurité"}),
 ("cyber", "sigle", "trouver_formation", {"texte": "CS cybersécurité"}),
 ("cyber", "c'est un BTS ? (types bts)", "trouver_formation", {"texte": "cybersécurité", "types": ["bts"]}),
 ("sno", "nom complet", "trouver_formation", {"texte": "certificat de spécialisation services numériques aux organisations"}),
 ("sno", "sigle", "trouver_formation", {"texte": "CS services numériques aux organisations"}),
 ("sno", "sigle de filière", "trouver_formation", {"texte": "CS SNO"}),
 ("sno", "c'est un BTS ? (types bts)", "trouver_formation", {"texte": "services numériques aux organisations", "types": ["bts"]}),
 ("cyber", "ça dure combien / c'est quoi", "lire_fiche", {"id": cyb, "detail": True}),
 ("sno", "ça dure combien / c'est quoi", "lire_fiche", {"id": sno, "detail": True}),
 ("sno", "essentiel", "lire_fiche", {"id": sno}),
]
out = []
for cs, form, outil, args in C:
    try:
        t = o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation()).texte
        err = None
    except Exception as e:  # noqa: BLE001
        t, err = "", f"{type(e).__name__}: {e}"
    ids = set(re.findall(r"psup(?:_app)?:\d+", t))
    out.append({"cs": cs, "formulation": form, "outil": outil, "arguments": args, "erreur": err,
                "fiches_cs_rendues": len(ids & CS_IDS), "fiches_rendues": len(ids),
                "nomme_cs": bool(re.search(r"certificat de spécialisation|\bCS\b", t, re.I)),
                "dit_duree": bool(re.search(r"durée|\b1 an\b", t)), "texte": t})
json.dump({"code": mod.__file__.replace(racine, "<git archive>"), "base": base, "cyb": cyb, "sno": sno, "cas": out},
          open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in out:
    print(f"{x['cs']:5} | {x['outil']:19} | {x['formulation']:34} | err={bool(x['erreur'])!s:5} cs={x['fiches_cs_rendues']:3}/{x['fiches_rendues']:3} nomme_cs={x['nomme_cs']!s:5} duree={x['dit_duree']!s:5} | {(x['erreur'] or x['texte'])[:110]!r}")
