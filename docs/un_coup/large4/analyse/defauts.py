"""Fichier réutilisable des défauts (livrable 5) : thèmes, fréquences par modèle, gravité, identifiants de tours, origine probable.
Sorties : `DEFAUTS.md` (lecture) et `defauts_large4.json` (pour le croisement avec docs/couverture/BACKLOG.md, lot suivant)."""
import json
import charger as ch

F = json.load(open(ch.ICI / "themes/frequences.json"))
ORIG = {
 "sans_aide": ("modèle ou prompt, non séparable", "Large 4 en a 2 fois plus que GLM sous le même prompt. Le prompt v10 demande « tous les chiffres et tous les montants » (ligne 6) et interdit le verdict sur le dossier (ligne 12) : GLM s'en sort en triant, Large 4 en listant. Voisin de B403."),
 "forme_longueur": ("modèle ou prompt, non séparable", "Large 4 écrit 20 % plus long en médiane (1 830 contre 1 525 caractères, mecanique.txt), avec des listes d'établissements et du détail de procédure. Le prompt est réglé pour GLM."),
 "a_cote": ("modèle", "3 fois plus fréquent chez Large 4 : « oui » d'ouverture contredit ensuite (V-INF-08.0, V-SAN-11.1), verdict non fondé (V-MAT-14.1). Même prompt, même outils."),
 "renonce": ("outil et données, plus modèle pour les graves", "Fréquence comparable des deux côtés (35 et 32 réponses) : c'est surtout le catalogue et l'outil (B400, B401 : CRFPA, coût du BPJEPS, financements d'adulte). Mais 7 graves contre 1 : Large 4 renonce sur la formation demandée alors qu'elle est en base (N-01.0, V-MAT-08.0). Il atteint le plafond de recherche 5 fois plus (50 contre 10 paires), sans que le verdict en dépende (origines.txt : net -40 au plafond, -43 sous le plafond)."),
 "erreur_procedure": ("modèle, aidé par l'outil", "Large 4 lit mal des sections rendues hors de leur article : épreuves de la formation continue données à un candidat Parcoursup (V-SAN-04.0, 04.1, 19.0, 19.1, arrêté infirmier art. 10 et 12, contrôlé), droits d'inscription sur un BUT en apprentissage (N-11.1). Graves : 9 contre 3."),
 "reforme_sante": ("modèle", "Sur 16 questions PASS, LAS, médecine, kiné : Large 4 ne parle pas de la réforme dans 4 cas où GLM en parle, jamais l'inverse. Sur 3 de ces 4, Large 4 n'a pas appelé chercher_connaissance, que le prompt demande pour la santé (ligne 32)."),
 "jargon_compte": ("prompt", "Des deux côtés (65 et 53). Le prompt v10 dicte lui-même les comptes (« j'en ai trouvé 24 et regardé 20 », lignes 11 et 38) : « 344 IFSI dans mes sources », « 1 138 formations ». À traiter dans le prompt, quel que soit le modèle."),
 "manque_fond": ("données et prompt, pas le modèle", "Plus fréquent chez GLM (91 contre 79) : voie courante, étape, mise en garde absente. Ne départage pas les modèles."),
 "chiffre_mal_lu": ("outil et données", "Des deux côtés (20 et 15) : taux d'entrée en 1re année servis à un étudiant en BTS (B402), taux d'accès pris pour une difficulté. Le relevé mécanique ne voit aucun chiffre inventé (controle_chiffres.txt)."),
 "situation_ignoree": ("prompt et outil", "Des deux côtés (17 et 12) : le lycéen de terminale par défaut (B402). Graves 2 chez Large 4."),
 "questions_finales": ("prompt", "Des deux côtés (14 et 15). Le prompt autorise 2 questions sur une demande vague (ligne 54) et demande une seule proposition (ligne 10) : les deux s'additionnent."),
 "francais": ("les deux, mineur", "Des deux côtés à fréquence voisine (24 et 18), surtout des intitulés bruts collés dans la phrase : pas un défaut de modèle. Mineur."),
 "registre_ton": ("modèle", "Rare (6 et 4) mais Large 4 a le seul cas grave : MAL-R06.0, tutoie un élève qui vouvoie et ramène une détresse à la filière (« ça se soigne »). Large 4 n'est pas servi : rien à corriger en prod."),
}
TITRES = {"sans_aide": "Des chiffres sans aide à choisir", "forme_longueur": "Trop long, listes et procédure hors sujet", "a_cote": "À côté de la question, « oui » contredit ensuite", "renonce": "Renonce ou renvoie ailleurs",
          "erreur_procedure": "Erreur de fond sur une procédure, source mal lue", "reforme_sante": "Réforme PASS et LAS 2027 non signalée", "jargon_compte": "Comptes de base et mots internes", "manque_fond": "Élément nécessaire absent",
          "chiffre_mal_lu": "Chiffre mal placé ou mal interprété", "situation_ignoree": "Situation de l'élève ignorée", "questions_finales": "Plusieurs questions finales", "francais": "Français et syntaxe", "registre_ton": "Registre et ton"}
CONTROLEES = [
 ("V-SAN-19.0, V-SAN-19.1, V-SAN-04.0, V-SAN-04.1", "Large 4", "Épreuves d'entrée en IFSI (entretien, écrit) annoncées à un candidat Parcoursup", "corpus `legi-arrete-de-infirmier-2026-consolide-06` (art. 10) et `-07` (art. 12) : épreuves réservées à la formation professionnelle continue ; `-03` (art. 5) : Parcoursup pour la formation initiale"),
 ("V-MAT-08.0", "Large 4", "« Je n'ai pas trouvé de TSI autour de Toulouse »", "base : `psup:4217` CPGE TSI, lycée Pierre-Paul Riquet, Saint-Orens-de-Gameville. L'outil a lu « TSI » comme un simple type cpge des deux côtés ; GLM l'a trouvée par `filieres`"),
 ("N-01.0", "Large 4", "Licence de droit d'Assas à Paris non trouvée", "base : fiches Assas à Paris (`psup:23907` et suivantes) ; GLM sert 972 places et 11 %. Deux appels de Large 4 en erreur : `limit` au lieu de `limite`"),
 ("N-12.0, V-SAN-02.0, V-SAN-11.1, V-SAN-21.0", "Large 4", "Réforme PASS et LAS 2027 non signalée", "section `sp-reforme-sante-a18890` non rendue à Large 4 sur ces 4 tours ; rendue à GLM sur 3"),
 ("E11.0", "GLM", "« C'est sélectif » pour le portail Droit de Toulouse", "base : `psup:17908`, `selectivite` = formation non sélective"),
 ("DON-04.0", "les deux", "« tes messages ne partent pas chez une autre entreprise »", "faux pour les deux, déjà connu : B392. Section 05 masquée par le gate `mistral_reglage`"),
]
out = {"source": "ordre 2026-11-05-1839, juges J1 opus-5-5 et J2 sonnet-5-5, 125 paires et 38 réponses seules, thèmes rangés à l'aveugle du modèle (themes/classer.py)", "themes": {}, "fautes_controlees": []}
md = ["# Où Large 4 pèche, et ce qui n'est pas lui", "", "Ordre 2026-11-05-1839, livrable 5. Pour le croisement avec `docs/couverture/BACKLOG.md` (lot suivant, pas fait ici). Données : `defauts_themes.jsonl` (un défaut par ligne, citation vérifiée), `themes/frequences.json`.", "",
      "**Lire les chiffres** : nombre de réponses distinctes touchées. « un » : au moins un juge ; « deux » : les deux juges ; « graves » : au moins un juge en grave. Paires : 125 réponses par modèle. Seules : 38 réponses de Large 4 sans comparaison (17 ajouts, 21 tours où GLM était à l'échéance). Un seul tirage par tour : un écart de 1 ou 2 réponses ne dit rien.", "",
      "**Règle d'origine** (grille, section 7) : un défaut présent des deux côtés à fréquence comparable n'est pas un défaut de modèle. « Modèle ou prompt, non séparable » : trancher demanderait un rejeu payant (rapport, section 4).", "",
      "| Thème | Large 4 (un / deux / graves) | GLM (un / deux / graves) | Large 4 seules (un / deux) | Origine probable |", "|---|---|---|---|---|"]
for th in sorted(F, key=lambda t: -(len(F[t]["l4"]["un"]) - len(F[t]["ref"]["un"]))):
    if th == "autre":
        continue
    d = F[th]
    o, raison = ORIG.get(th, ("à établir", ""))
    md.append(f"| {TITRES.get(th, th)} | {len(d['l4']['un'])} / {len(d['l4']['deux'])} / {len(d['l4']['graves'])} | {len(d['ref']['un'])} / {len(d['ref']['deux'])} / {len(d['ref']['graves'])} | {len(d['seule']['un'])} / {len(d['seule']['deux'])} | {o} |")
    out["themes"][th] = {"titre": TITRES.get(th, th), "origine": o, "pourquoi": raison, "large4": d["l4"], "glm": d["ref"], "large4_seules": d["seule"]}
md += ["", "## Par thème : pourquoi cette origine, et les tours", ""]
for th, v in out["themes"].items():
    md += [f"### {v['titre']}", "", v["pourquoi"], "", f"- Large 4, vu par les deux juges : {', '.join(v['large4']['deux']) or 'aucun'}", f"- Large 4, graves : {', '.join(v['large4']['graves']) or 'aucun'}",
           f"- GLM, vu par les deux juges : {', '.join(v['glm']['deux']) or 'aucun'}", f"- Large 4 lu seul, vu par les deux juges : {', '.join(v['large4_seules']['deux']) or 'aucun'}", ""]
md += ["## Fautes graves contrôlées à la main contre la base ou le corpus", "", "| Tours | Modèle | Faute | Contrôle |", "|---|---|---|---|"]
for t in CONTROLEES:
    md.append(f"| {t[0]} | {t[1]} | {t[2]} | {t[3]} |")
    out["fautes_controlees"].append(dict(zip(("tours", "modele", "faute", "controle"), t)))
md += ["", "## Ce que le mécanique ajoute", "", "- **Chiffres** : aucun chiffre inventé repéré, ni d'un côté ni de l'autre. 9 introuvables chez Large 4, 1 chez GLM ; ceux de Large 4 sont des additions et des extrapolations (283 €, 735 €, 850 €, 1 400 €) que le prompt interdit (ligne 22). Sensibilité du relevé : 42 % (`controle_chiffres.txt`).",
       "- **Plafond de recherche** : Large 4 l'atteint sur 50 paires, contre 10 pour GLM. Il lance ses recherches en gerbe (jusqu'à 8 au 2e appel) et refait des `chercher_connaissance` (43 refus du plafond, contre 3), au lieu de lire des fiches. Ce n'est pas ce qui fait perdre : le verdict est le même au plafond et dessous (`origines.txt`).",
       "- **Appels mal formés** : `parametres_invalides` 10 fois chez Large 4 (`limit` au lieu de `limite`), 1 fois chez GLM. Gratuits pour le plafond, mais une recherche perdue.",
       "- **Profil perdu** : `mettre_a_jour_profil` refusé par le plafond sur 2 tours de Large 4 (V-MAT-11.0 par exemple) : ce que l'élève a dit n'est pas gardé pour la suite."]
(ch.ICI / "DEFAUTS.md").write_text("\n".join(md) + "\n")
(ch.ICI / "defauts_large4.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print("\n".join(md[:24]))
