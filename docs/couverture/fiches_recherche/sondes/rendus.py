"""Rendus avant/après B589 : appels réels du banc du 24/11 (results/multiversion/2026-11-24_fiches_justes*),
rejoués hors ligne sur la base servie. Usage : python rendus.py <base> <sortie.json>  (cwd = racine du code à mesurer).
chercher_connaissance est joué sans client d'embedding : le corpus passe en repli lexical (marqué), le bloc B589 n'en
dépend pas."""
import json, os, sys, time
sys.path.insert(0, os.getcwd())
os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
from src.eval.couverture.acces import outils_servis
from src.v2.pipeline import EtatConversation
t0 = time.time()
o = outils_servis(sys.argv[1])
charge = round(time.time() - t0, 1)
APPELS = [
 ("V3B-Q01", "chercher_connaissance", {"question": "Qu'est-ce qu'un bachelor ? Est-il équivalent à une licence ?", "theme": "T5"}),
 ("V3B-Q07", "chercher_connaissance", {"question": "Peut-on entrer dans une école de commerce après un BTS ?", "theme": "T3"}),
 ("V3B-Q07", "chercher_connaissance", {"question": "Quels concours d'admission parallèle en école de commerce après un bac+2 comme un BTS ?", "theme": "T5"}),
 ("V3B-Q08", "chercher_connaissance", {"question": "Un diplôme d'école de design peut-il être reconnu par l'État ? Quels diplômes de design sont des diplômes nationaux (DN MADE, DNA) et que valent les titres certifiés des écoles privées ?", "theme": "T5"}),
 ("V3B-Q08", "chercher_formations", {"domaines": ["arts"], "limite": 10, "types": ["dn_made", "dna", "ecole_art", "titre_pro"]}),
 ("V3B-Q08-eleve", "chercher_connaissance", {"question": "Une école de design avec un diplôme reconnu par l'État, ça existe ?", "theme": "T5"}),
 ("V3B-Q09", "chercher_connaissance", {"question": "Bachelor d'école de commerce : valeur du diplôme, reconnaissance nationale, poursuites d'études possibles", "theme": "T5"}),
 ("V3B-Q09", "chercher_connaissance", {"question": "Droits d'inscription à l'université pour une licence, montant annuel"}),
 ("HS-admission-master", "chercher_connaissance", {"question": "Comment se passe l'admission en master après une licence ?", "theme": "T3"}),
 ("HS-diplomes-cursus", "chercher_connaissance", {"question": "Quelle est la différence entre un BTS et un BUT ?", "theme": "T5"}),
 ("HS-cesure-sans-theme", "chercher_connaissance", {"question": "Peut-on faire une année de césure en licence ?"}),
 ("HS-monmaster-sans-theme", "chercher_connaissance", {"question": "Qui peut candidater sur MonMaster, quels diplômes sont acceptés"}),
 ("HS-pass-las-T3", "chercher_connaissance", {"question": "Quelles sont les règles d'accès en PASS et en LAS ?", "theme": "T3"}),
 ("Q07-cf", "chercher_formations", {"domaines": ["eco_gestion"], "limite": 10, "statut": "prive"}),
 ("Q08-cf-sans-message", "chercher_formations", {"domaines": ["arts"], "limite": 10, "types": ["dn_made", "dna", "ecole_art", "titre_pro"]}),
]
# Message de l'élève du tour (banc fiches_justes, sha eea215cd500d) ; pour les témoins, la question elle-même.
MESSAGES = {"V3B-Q01": "C'est quoi un bachelor, ça vaut une licence ?",
            "V3B-Q07": "Je suis en BTS, je peux entrer en école de commerce après ? Par quel concours ?",
            "V3B-Q08": "Une école de design avec un diplôme reconnu par l'État, ça existe ?",
            "V3B-Q09": "Entre une licence d'éco-gestion à la fac et un bachelor en école, qu'est-ce qui change pour la suite ?",
            "Q07-cf": "Je cherche une école de commerce privée"}
out = {"charge_s": charge, "rendus": []}
for qid, nom, args in APPELS:
    e = EtatConversation()
    e.messages_eleve.append(MESSAGES.get(qid.split("-")[0] + "-" + qid.split("-")[1] if qid.startswith("V3B") else qid, ""))
    r = o.executer(nom, json.dumps(args, ensure_ascii=False), e)
    out["rendus"].append({"qid": qid, "outil": nom, "arguments": args, "texte": r.texte, "ids": list(r.ids),
                          "nb_valeurs": len(r.valeurs), "meta_b589": {k: (r.meta or {}).get(k) for k in ("fiches_question", "ecoles_liste")},
                          "repli_lexical": (r.meta or {}).get("repli_lexical")})
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print("charge", charge, "s ;", len(out["rendus"]), "rendus")
