"""B725 : rejeu gratuit (aucun modèle) du banc Q08 du 24/11. Rejoue les outils exécutés de la trace, avec leurs
arguments et le message de l'élève, sur le code du worktree courant et la base en argument ; puis le vérificateur sur
le premier brouillon et sur la réponse finale de la trace. Sortie : chiffres adossés et non adossés en euros."""
import json, os, sys
base, *traces = sys.argv[1:]
sys.path.insert(0, os.getcwd())
from src.eval.couverture.acces import outils_servis
from src.v2.pipeline import EtatConversation
from src.v2.verificateur import verifier, mal_nommes
o = outils_servis(base); o.activer_memoire(); o.activer_licence_pro()
print("levier :", os.environ.get("ORIENTIA_SABOTAGE_V2"))
for chemin in traces:
    d = json.loads(open(chemin).readline())
    e = EtatConversation(); e.messages_eleve.append(d["question"])
    valeurs = []
    for x in d["trace"]["outils"]:
        if x.get("execute"):
            r = o.executer(x["nom"], json.dumps(x["arguments"], ensure_ascii=False), e)
            valeurs += r.valeurs
    eur = [v for v in valeurs if v["unite"] == "eur"]
    print(f"== {os.path.basename(os.path.dirname(chemin))} : {len(valeurs)} valeurs rejouées, dont {len(eur)} en euros")
    for nom, texte in (("brouillon 1", d["trace"]["brouillons"][0] if d["trace"].get("brouillons") else None),
                       ("réponse finale", d["answer"])):
        if not texte:
            continue
        if isinstance(texte, dict):
            texte = texte.get("texte") or json.dumps(texte)
        v = verifier(texte, valeurs, [])
        a = [(c["valeur"], c["unite"]) for c in v["adosses"] if c["unite"] == "eur"]
        n = [(c["valeur"], c["unite"]) for c in v["non_adosses"] if c["unite"] == "eur"]
        mn = mal_nommes(texte, v["adosses"], valeurs)
        print(f"   {nom} : adossés {a} ; NON adossés {n} ; mal nommés {[(m['valeur'], m['faute']) for m in mn]}")
