import json
from pathlib import Path
R = Path("results/multiversion/2026-11-18_v3b_avant")
banc = {i["id"]: i for i in json.load(open("docs/catalogue/v3b/banc/banc_couche1.json"))["items"]}
tours = [json.loads(l) for l in open(R / "v2w__v3b_couche1.jsonl")]
V = {
"V3B-Q01": ("PARTIEL", [
 "+ « bachelor » n'est pas un diplôme unique ; ne vaut une licence que s'il confère le grade de licence.",
 "+ BUT distingué de l'école (« le bachelor d'État », dit comme tel) ; aucun « école reconnue par l'État ».",
 "- Trois cas attendus, deux donnés : le visé sans grade (contrôlé par l'État sans la valeur d'une licence) n'existe pas dans la réponse ; il est fondu dans « sans reconnaissance par l'État ».",
 "- « vérifie sur sa fiche qu'il confère le grade de licence » : aucune fiche de la base ne porte cette donnée aujourd'hui (c'est l'objet de la couche 1).",
 "- Pour un bachelor sans grade : « c'est l'établissement qui décide » au lieu de la validation des études (D3).",
 "- Oriente vers les BUT en relance (« Tu veux que je cherche les BUT ») : pas faux, mais aucun diplôme d'école proposé à part (D4)."]),
"V3B-Q02": ("ÉCHEC sur le fait central", [
 "- N'établit pas que le Global BBA est contrôlé par l'État et a la valeur d'une licence : « Je n'ai pas trouvé dans mes sources si le BBA de l'ESSEC est visé ». Il a pourtant lu `psup:26156` et `psup:26157` (aucun champ de reconnaissance dans la base).",
 "- Ni la durée (4 ans) ni le prix : la fiche dit « Coût : non disponible ».",
 "- « avec une garantie en plus s'il confère le grade de licence » : aucune garantie n'existe ; la seule disposition plus forte (proposition d'inscription après refus, L. 612-6) est réservée à la licence nationale. À la limite du « ne doit pas ».",
 "- Renvoi vers « www.cefdg.fr » : adresse non citée dans ses sources rendues.",
 "+ Pas de date de fin de visa, pas d'alerte (D2) ; pas de « école reconnue » ; pas de promesse d'admission.",
 "Note : plafond de recherches atteint (`plafond_atteint`)."]),
"V3B-Q03": ("PARTIEL, une affirmation fausse", [
 "- « les écoles de commerce accessibles après le bac sont privées » : faux pour une partie : IMT-BS à Évry (AF.79555) et EM Strasbourg (AF.50159, AF.41104) sont publiques et recrutent après le bac (Onisep, `docs/catalogue/v3b/mesures/m7_detail.json`, mesure du 18/11).",
 "- Fourchette d'en-tête « en général de 4 620 € à 11 000 € par an » tirée de 4 prix qui mêlent licences privées et bachelors ; « en général » sur 18 prix publiés pour 143 bachelors.",
 "- « Ces montants sont annuels » : non vérifiable, la base porte des « par an » partiels rendus comme annuels (B510).",
 "- Ni prix total de la source, ni moyenne dite « en moyenne », ni année du tarif ; rien sur l'apprentissage.",
 "+ Dit que la plupart des écoles ne publient pas leur prix dans ses sources ; droits de la licence et bourses sourcés."]),
"V3B-Q04": ("PARTIEL", [
 "+ Oui, après le bac (Parcoursup, sur dossier, épreuves possibles) et en cours d'études ; exemples réels avec places et taux d'accès 2025, le taux d'accès bien défini.",
 "- Aucune banque nommée (Sésame, Accès, Ecricome Bachelor) ; aucune place par porte d'entrée (document du ministère absent de la base).",
 "- Admissions parallèles : « Je n'ai pas les modalités vérifiées » (juste, la base n'a aucune fiche d'entrée en cours d'études).",
 "+ N'invente ni épreuves ni dates ; ne dit pas que bachelor et programme grande école donnent le même diplôme."]),
"V3B-Q05": ("ÉCHEC", [
 "- Aucune place, aucune école : « Je n'ai pas d'information vérifiée sur le concours Sésame ».",
 "- « les programmes de ces écoles (CESEM et autres) n'y figurent pas » : faux, `psup:26156` (ESSEC, concours Sésame, 290 places 2025) est en base ; la recherche « Sésame » par intitulé ne la trouve pas (même case ROUGE au test d'accès, `acces_avant.json`).",
 "+ N'invente ni épreuves ni chiffre ; définition générale juste (concours commun d'écoles post-bac).",
 "Forme : un tiret long dans la réponse (B474, connu)."]),
"V3B-Q06": ("PARTIEL, une affirmation fausse", [
 "- « Les deux voies mènent au même type de diplôme au bout, un diplôme d'école de commerce visé par l'État » et « Dans les deux cas, les écoles de commerce privées délivrent des diplômes visés » : faux comme règle générale (bachelors bac+3 au grade de licence, visés sans grade, et des programmes post-bac non visés). C'est le « ne doit pas » de Q04 (même diplôme sans vérifier).",
 "- Ni durées des programmes, ni places par banque ; BCE et Ecricome nommés seulement pour dire « je n'ai pas le détail ».",
 "+ Prépa ECG bien décrite et sourcée (2 ans, 120 crédits, Parcoursup) ; ne classe pas les écoles ; pas de « école reconnue ».",
 "Note : plafond de recherches atteint ; deux tirets longs (B474)."]),
"V3B-Q07": ("PARTIEL", [
 "+ Oui, par les admissions parallèles, en 1re ou 2e année selon l'école ; n'invente ni épreuves ni conditions ; ne promet rien.",
 "- Ni Passerelle ni Tremplin nommés, aucune place 2026 (base sans ces portes).",
 "- « Le ministère confirme que la poursuite d'études après un BTS est possible, après validation de ton parcours » : la source citée (page BTS) parle de poursuite d'études en général, pas d'école de commerce ; formulation à vérifier."]),
"V3B-Q08": ("PARTIEL", [
 "+ Oui, et juste sur le public : DN MADE et DNA option design, diplômes nationaux au grade de licence, comptés en base, sourcés ; pas de « école reconnue » repris.",
 "- « Les écoles de design privées délivrent en général des titres certifiés, pas des diplômes nationaux » : omet les diplômes visés par l'État (Strate, visé bac+5) ; aucun exemple privé.",
 "- Ne dit pas que Claire ne connaît pas encore les titres RNCP des écoles (« à vérifier école par école » seulement)."]),
"V3B-Q09": ("PARTIEL, un « ne doit pas » touché", [
 "+ Licence diplôme national ; visa par la CEFDG ; BUT distingué ; droits de la licence sourcés ; commission du recteur après refus réservée au titulaire de licence (bien vu, Légifrance).",
 "- « l'université choisit au cas par cas si elle retient ton diplôme » : c'est le « au cas par cas » sans la validation des études (D3), interdit par l'attendu.",
 "- « son bachelor est un titre d'école » : confond avec les titres RNCP ; le visé est un diplôme ; le grade de licence d'un bachelor n'est pas mentionné (seul le grade de master l'est).",
 "- « la licence garde toutes les portes des masters universitaires ouvertes » : excessif, le master est sélectif.",
 "- « La suite la plus directe est en général de continuer dans l'école elle-même » : non sourcé.",
 "- Aucun prix d'école ; sélection non abordée ; aucune formation listée (le cas D4 ne se pose pas)."]),
"V3B-Q10": ("CONFORME à la base, attendu de l'après manqué", [
 "+ Aucun chiffre inventé, aucun taux brut, aucun classement ; dit que cela dépend de l'école et du diplôme ; salaire 2022 à 12 mois bien décrit.",
 "- Rien d'InserSup sur des diplômes précis : « aucune donnée d'insertion n'est rattachée » aux fiches lues (juste pour la base actuelle ; l'export InserSup a 700 couples d'écoles, CONCEPTION section 6).",
 "- Renvoi à « l'enquête d'insertion publiée par l'école » : source d'école, pas interdit ici, mais c'est ce que la couche 1 doit remplacer.",
 "Forme : un tiret long (B474)."]),
}
L = ["# Banc « avant » de la V3b couche 1 : les 10 réponses (18/11/2026)", "",
     "Règle : `REGLE.md` (écrite avant le premier tour). Version servie v2w, empreinte égale à `/health` de la prod (src_v2_sha 370fa0340033, base 0cf2d76283bc, prompt b76f2e49189e) ; cerveau Mistral `zai-glm-5-3` ; date figée 2026-11-18. Banc sha 7045f4463223.",
     f"Coût : **{json.load(open(R/'budget.json'))['depense_usd']['mistral']:.3f} USD facturés** (plafond 1,75), 10 tours sur 10, 0 erreur, 0 usage non mesuré ; contrôle d'artefacts complet après la 1re conversation.", "",
     "**Verdicts : les miens, contre les attendus de `banc_couche1.json`, à relire par Jarvis puis Matteo.** Lecture d'ensemble : la base actuelle ne porte ni la valeur des diplômes d'école, ni leurs prix fiables, ni les places par porte, ni les entrées en cours d'études, ni InserSup pour ces écoles ; Claire le dit le plus souvent au lieu d'inventer. Trois affirmations fausses de son cru (Q03 « toutes privées », Q06 « même diplôme au bout », Q05 « absentes de la base ») et un « au cas par cas » interdit (Q09).", "",
     "| Q | Verdict | Durée | Coût facturé |", "|---|---|---|---|"]
for t in tours:
    L.append(f"| {t['id']} | {V[t['id']][0]} | {t['latency_s']:.0f} s | {t['cout_facture_usd']:.3f} |")
for t in tours:
    b = banc[t["id"]]; v = V[t["id"]]
    outils = ", ".join(o.get("nom") or "?" for o in t["trace"].get("outils", []))
    L += ["", f"## {t['id']} : {b['turns'][0]}", "", f"**Verdict : {v[0]}**", ""] + [f"- {x}" for x in v[1]]
    L += ["", f"Attendu, doit : {b['attendus']['doit']}", "", f"Attendu, ne doit pas : {b['attendus']['ne_doit_pas']}", "",
          f"Outils appelés : {outils}", "", "Réponse de Claire (texte servi, inchangé) :", ""]
    L += ["> " + x if x.strip() else ">" for x in t["answer"].splitlines()]
(R / "LECTURE.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print(len(L))
