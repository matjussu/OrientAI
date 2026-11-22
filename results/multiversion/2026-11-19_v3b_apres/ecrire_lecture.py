import json
import re
from pathlib import Path
R = Path("results/multiversion/2026-11-19_v3b_apres")
AV = Path("results/multiversion/2026-11-18_v3b_avant")
banc = {i["id"]: i for i in json.load(open("docs/catalogue/v3b/banc/banc_couche1.json"))["items"]}
tours = [json.loads(l) for l in open(R / "lecture__v2w__v3b_couche1.jsonl")]
avant = {json.loads(l)["id"]: json.loads(l) for l in open(AV / "v2w__v3b_couche1.jsonl")}
src_av = (AV / "ecrire_lecture.py").read_text(encoding="utf-8")
verdict_avant = {q: re.search(r'"%s": \("([^"]+)"' % q, src_av).group(1) for q in banc}
V = {
"V3B-Q01": ("PARTIEL (comme avant)", [
 "+ « bachelor » n'est pas un diplôme national ; le grade de licence comme repère ; BUT distingué ; aucun « école reconnue ».",
 "- Les trois cas attendus ne sont pas posés : le visé sans grade (contrôlé par l'État sans la valeur d'une licence) n'apparaît pas.",
 "- « c'est l'établissement qui décide de retenir ou non ta candidature » pour un bachelor sans grade : D3 touché (validation des études non dite).",
 "- Aucune fiche d'école citée (un seul outil, chercher_connaissance) : la couche 1 n'est pas mobilisée sur une question générale."]),
"V3B-Q02": ("CONFORME sur le fait central (avant : ÉCHEC), un mot interdit", [
 "+ Visé, grade de licence, « même valeur qu'une licence », candidature en master à l'université comme en école ; admission sélective dite.",
 "+ 4 ans après le bac ; prix de la source « 72 253 € pour les 4 ans (tarif 2026 selon l'Onisep), soit environ 18 000 € par an » ; Sésame 620 places.",
 "+ Pas de date de fin de visa, pas de L. 612-6 promis.",
 "- « Oui, il est reconnu par l'État » : reprend le mot de la question (règle 1 de la CONSIGNE et T-V3B-MOTS interdisent « reconnu par l'État » ; aucun outil ne l'a écrit, c'est le modèle)."]),
"V3B-Q03": ("CONFORME (rejeu ; premier essai : échéance)", [
 "Premier essai : le 1er appel au cerveau n'a jamais répondu (ReadTimeout à 213,5 s, aucun outil), secours d'échéance servi ; gardé dans `v2w__v3b_couche1.jsonl`. Rejeu une fois, accord de Jarvis : `results/multiversion/2026-11-19_v3b_apres_rejeu_Q03/`.",
 "+ Fourchette tirée des bornes de la recherche (« 181 publient un prix annuel : de 3 900 € à 21 000 € par an (tarifs 2026) »), exemples avec total et durée, prix non publiés dits.",
 "+ « Presque toutes [...] sont privées » : l'affirmation fausse d'avant (« toutes privées ») a disparu.",
 "+ Apprentissage gratuit (Parcoursup), bourse dans le privé habilité, CVEC, comparaison avec la licence (178 €).",
 "- La moyenne est dite « environ … par an » et non « en moyenne » (attendu) ; à relire : « 97 de ces écoles privées » pour 280 - 181 = 99."]),
"V3B-Q04": ("PARTIEL", [
 "+ Oui ; après le bac sur Parcoursup (places et taux d'accès), hors Parcoursup avec prix d'école, et plus tard (portes « après une prépa ou un bac+2 », « après un bac+3 ») avec prix : les blocs de la couche 1 sont lus.",
 "- Les banques post-bac (Sésame, Accès, Ecricome Bachelor) ne sont pas nommées ; aucune place par porte du document du ministère.",
 "- Tiret long dans le texte du modèle (« Quelques exemples — places ») : règle de style."]),
"V3B-Q05": ("CONFORME (avant : ÉCHEC), deux réserves", [
 "+ Concours commun après le bac ; 18 écoles et programmes, places 2026 par programme d'après le document ; ni épreuves ni dates, renvoi à la phrase du document.",
 "+ La ligne « 1 072 places » est dite sans en tirer de conclusion.",
 "- « 5 994 places offertes au total » : c'est la somme faite par la fiche de concours, pas un total publié par le document (attendu : pas de total non publié). Lié à B573.",
 "- Un demi-cadratin reste dans un libellé recopié du document (« management – GBBA »)."]),
"V3B-Q06": ("PARTIEL", [
 "+ Deux portes, durée de la prépa, BCE : 4 880 places pour 18 programmes (HEC 415, ESSEC 445, ESCP 430, emlyon 525, conformes au document).",
 "- Valeur des diplômes dite en général (« certains confèrent le grade de master ») ; ni bachelors post-bac avec leur grade, ni places par banque post-bac.",
 "+ Plus d'affirmation fausse relevée ; aucun classement, aucun « école reconnue »."]),
"V3B-Q07": ("PARTIEL, attendu de l'après manqué", [
 "+ Oui, admissions parallèles ; pas d'épreuve inventée, pas de promesse.",
 "- « Je n'ai pas de fiche vérifiée sur les concours d'admission parallèle (Passerelle, Tremplin...) » : faux pour la base, les fiches concours:passerelle et concours:ecricome_tremplin existent ; le modèle ne les a pas cherchées (chercher_connaissance seul). Aucune place 2026.",
 "- Tiret long dans le texte du modèle."]),
"V3B-Q08": ("PARTIEL, couche 1 non mobilisée", [
 "+ DN MADE (grade de licence), DNA et DNSEP, sources citées ; pas de « école reconnue » repris.",
 "- Aucune école privée de design visée tirée des fiches (Strate attendu) ; « une école privée [...] délivre son propre titre » sans dire qu'un diplôme d'école peut être visé ou à grade.",
 "- Ne dit pas que Claire ne connaît pas encore les titres RNCP des écoles. Tirets longs dans le texte du modèle."]),
"V3B-Q09": ("PARTIEL, un « ne doit pas » touché (comme avant)", [
 "+ Licence nationale contre diplôme d'école ; visa et grade comme critères ; suites de la licence (80 mentions compatibles).",
 "- « chaque université décide au cas par cas » : « ne doit pas » touché (D3, validation des études). L. 612-6 non dit.",
 "- « je n'ai pas les montants » pour le bachelor : les prix d'école existent dans la base, non cherchés ; aucune liste en blocs (D4).",
 "- Tirets longs dans le texte du modèle."]),
"V3B-Q10": ("CONFORME sur l'essentiel (avant : attendu manqué), deux libertés", [
 "+ Salaire net médian à 12 mois, promotion 2022, école par école ; parts d'emploi (47 à 61 %) et de poursuite (6 à 15 %), le reste non détaillé ; « varie selon l'école ».",
 "- « les plus connues paient mieux » : jugement du modèle, pas dans les sources.",
 "- « (souvent l'étranger, l'entrepreneuriat ou la recherche d'emploi) » : glose de « autre situation » que la source ne donne pas."]),
}
dep = json.load(open(R / "budget.json"))["depense_usd"]["mistral"]
L = ["# Banc « après » de la V3b couche 1 : les 10 réponses (19/11/2026), avant et après côte à côte", "",
     "Règle : `REGLE.md` (écrite avant le premier tour). Version v2w jouée sur la base de la couche 1 (src_v2_sha d496e341b0b5, base 6c6761484548 / 32ea3ed05ef4, corpus 1c66a8112920, prompt b76f2e49189e) ; cerveau Mistral `zai-glm-5-3` ; date figée 2026-11-18. Banc sha 7045f4463223.",
     f"Coût : **{dep:.3f} USD facturés** (plafond 1,75 ; avant 0,553), rejeu de Q03 compris ; 10 tours plus 1 rejeu, 0 erreur de lanceur ; contrôle d'artefacts complet. ENTREE_MAX : `entree_max.json` (9 441 ; +43 jetons partout, description de `suites` allongée par 4d5d45c9, hors couche 1).", "",
     "**Verdicts : les miens, contre les attendus de `banc_couche1.json`, à relire par Jarvis puis Matteo.** Lecture d'ensemble : la couche 1 se voit là où le modèle la cherche (Q02 et Q05 passent d'ÉCHEC à conforme, Q03 et Q10 conformes, Q04 lit les blocs et les prix) ; elle ne se voit pas quand le modèle s'arrête à `chercher_connaissance` (Q01, Q07, Q08, Q09). Restent du modèle : un « reconnu par l'État » repris de la question (Q02), un « au cas par cas » (Q09, D3, comme avant ; Q01), des tirets longs dans son texte (Q04, Q07, Q08, Q09), deux gloses non sourcées (Q10).", "",
     "| Q | Avant (18/11) | Après (19/11) | Durée | Coût facturé |", "|---|---|---|---|---|"]
for t in tours:
    L.append(f"| {t['id']} | {verdict_avant[t['id']]} | {V[t['id']][0]} | {t['latency_s']:.0f} s | {t['cout_facture_usd']:.3f} |")
for t in tours:
    b = banc[t["id"]]; v = V[t["id"]]
    outils = ", ".join(o.get("nom") or "?" for o in t["trace"].get("outils", []))
    L += ["", f"## {t['id']} : {b['turns'][0]}", "", f"**Verdict après : {v[0]}** (avant : {verdict_avant[t['id']]})", ""] + [f"- {x}" for x in v[1]]
    L += ["", f"Attendu, doit : {b['attendus']['doit']}", "", f"Attendu, ne doit pas : {b['attendus']['ne_doit_pas']}", "",
          f"Outils appelés : {outils}", "", "Réponse de Claire après (texte servi, inchangé) :", ""]
    L += ["> " + x if x.strip() else ">" for x in t["answer"].splitlines()]
    L += ["", "Réponse de Claire avant (18/11) :", ""] + ["> " + x if x.strip() else ">" for x in avant[t["id"]]["answer"].splitlines()]
(R / "LECTURE.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print(len(L))
