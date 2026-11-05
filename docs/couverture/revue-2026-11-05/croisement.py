"""Croisement des thèmes du banc Large 4 avec l'inventaire : pour chaque thème, les entrées encore à faire (ouverte,
décision, non revérifiée) que les vérificateurs ont rattachées à ce thème, plus les entrées nouvelles B405 à B412.
Fréquences : DEFAUTS.md de l'analyse (réponses touchées sur 125, au moins un juge / deux juges / graves).
Usage : python croisement.py <inventaire.json> <themes/frequences.json> > CROISEMENT.md"""
import json, sys
inv = json.load(open(sys.argv[1]))
FREQ = json.load(open(sys.argv[2]))   # themes/frequences.json de l'analyse : réponses touchées (paires), par modèle
compte = lambda t, m: " / ".join(str(len(FREQ[t][m].get(x, []))) for x in ("un", "deux", "graves"))  # noqa: E731
TH = [(k, lib, compte(t, "ref"), compte(t, "l4"), o) for k, t, lib, o in (
 ("element_absent", "manque_fond", "Élément nécessaire absent", "données et prompt"),
 ("jargon", "jargon_compte", "Comptes de base et mots internes", "prompt"),
 ("a_cote", "a_cote", "À côté de la question", "modèle"),
 ("trop_long", "forme_longueur", "Trop long, listes", "modèle ou prompt"),
 ("chiffres_sans_aide", "sans_aide", "Chiffres sans aide à choisir", "modèle ou prompt"),
 ("renonce", "renonce", "Renonce ou renvoie ailleurs", "catalogue et outils"),
 ("erreur_fond", "erreur_procedure", "Erreur de fond, source mal lue", "modèle, aidé par l'outil"),
 ("chiffre_mal_place", "chiffre_mal_lu", "Chiffre mal placé", "outil et données"),
 ("situation_ignoree", "situation_ignoree", "Situation de l'élève ignorée", "prompt et outil"),
 ("francais", "francais", "Français et syntaxe", "les deux, mineur"),
 ("questions_finales", "questions_finales", "Plusieurs questions finales", "prompt"),
 ("reforme_pass_las", "reforme_sante", "Réforme PASS et LAS 2027", "modèle"),
 ("ton", "registre_ton", "Registre et ton", "modèle ; Large 4 seul en grave, non servi"))]
NOUV = {"element_absent": ["B405", "B407", "B408", "B409"], "jargon": ["B410"], "chiffres_sans_aide": ["B405", "B407"],
        "erreur_fond": ["B406", "B411"], "reforme_pass_las": ["B411"], "situation_ignoree": ["B408"], "renonce": ["B408"]}
LIB = {"ouverte": "", "decision": " (décision)", "non_reverifiee": " (non revérifiée)"}
def ref(r, k):
    nom = r["id"] if k != "site" else "site l." + str(r["ligne"])
    return nom + LIB[r["statut"]]
print("# Croisement des thèmes du banc avec les backlogs (05/11/2026)\n")
print("Thèmes et fréquences : lecture du banc Large 4 (`docs/un_coup/large4/analyse/DEFAUTS.md`, branche `docs/analyse-large4`). "
      "Entrées existantes : celles que l'inventaire rattache au thème et qui restent à faire. Le rattachement est celui des "
      "vérificateurs (champ `theme` des verdicts), relu sans être refait : un oubli de rattachement est possible.\n")
print("| Thème | GLM (un / deux / graves) | Large 4 | Origine | Entrées existantes à faire | Nouvelles |\n|---|---|---|---|---|---|")
vides = []
for k, lib, g, l, o in TH:
    ex = [ref(r, src) for src in ("moteur", "branche", "site") for r in inv[src]
          if k in (r.get("theme") or []) and r["statut"] in LIB]
    if not ex and not NOUV.get(k): vides.append(lib)
    print(f"| {lib} | {g} | {l} | {o} | {', '.join(ex) or 'aucune'} | {', '.join(NOUV.get(k, [])) or ''} |")
print(f"\nThèmes sans aucune entrée, ni existante ni nouvelle : {', '.join(vides) or 'aucun'}.")
