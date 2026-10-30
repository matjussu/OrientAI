# B307 : les frais des formations paramédicales (IFSI) dans la base de connaissance (dossier, 30/10)

Chantier vitesse, L3 (`CONCEPTION-L3.md`, section 2). Claudette 2. 0 USD. **Aucune section écrite ni ajoutée au
corpus** : le texte d'une section est un extrait mot pour mot d'une page officielle relevée en copie datée (méthode des
96 sources de `data/procedures/sources.json`, relevées par Jarvis). Ce dossier dit ce qui manque et où le prendre ;
l'entrée au corpus se fait au recalcul de l'index du gel de la v2t, sur accord de Jarvis.

## 1. Correction d'une mesure du 30/10

J'avais écrit (BACKLOG B307, rapport de phase 0, section 9) que la recherche « coût des formations paramédicales
(IFSI…) » de V-SAN-20.0 avait rendu 0 section. **C'est faux** : elle en a rendu 4 en prod (mode mixte) :
`clairiere-reperes-03` (bourses des formations sanitaires et sociales, attribuées par les Régions),
`sp-inscription-boursier-f36520-0-01` (boursiers exonérés des droits), `esr-pass-las-04`,
`sp-inscription-cas-general-f36520-2-02` (droits de licence 2026-2027). Mon contrôle ne regardait que les sections de la
réforme et de l'IFMK. Rejouée en lexical le 30/10, la même requête rend 4 sections, dont les deux premières.

Ce qui reste vrai : aucune de ces sections ne dit **ce que coûte un IFSI**.

## 2. Ce que le corpus a déjà (relevé le 30/10 sur `data/procedures/sections.jsonl`)

| Sujet | Section | Contenu |
|---|---|---|
| CVEC | `sp-inscription-cas-general-f36520-2-01` | ce qu'est la CVEC |
| Droits de licence 2026-2027 | `sp-inscription-cas-general-f36520-2-02` | montants de l'université |
| Droits des études de santé 2026-2027 | `sp-inscription-cas-general-f36520-2-03` | DFGSM et autres, sage-femme, IPA, et en paramédical : certificat d'orthoptiste 346 € / 231 €, diplôme d'État d'audioprothésiste 488 € / 326 €, certificat d'orthophoniste 565 € / 376 € (taux normal / réduit) |
| Exonération des boursiers | `sp-inscription-boursier-f36520-0-01` | boursiers exonérés des droits |
| Bourses sanitaires et sociales | `clairiere-reperes-03` | attribuées par les Régions, sans barème national |

## 3. Ce qui manque, et où le prendre

| Manque | Ce qu'on sait, et d'où | Source à relever (copie datée, mot pour mot) |
|---|---|---|
| **Droits d'inscription du diplôme d'État d'infirmier** (absent de la table de la section `-03`, qui ne donne que l'infirmier en pratique avancée) | Arrêté du 10 septembre 2019 relatif aux droits d'inscription de diplômes de santé et du diplôme d'État d'infirmier (JORFTEXT000039110391) : 170 € au taux plein, 113 € au taux réduit, à partir de 2019-2020 ; Légifrance affiche la version initiale, les montants étant indexés depuis : **le montant 2026-2027 n'est pas établi ici** | la version en vigueur de cet arrêté, ou l'arrêté annuel des droits de 2026-2027 s'il nomme le diplôme d'État d'infirmier (Légifrance) |
| **Où l'élève paie** (l'université de rattachement de l'IFSI) | page Parcoursup « J'ai accepté une proposition d'admission : comment m'inscrire dans ma formation ? » (vue dans un résultat de recherche le 30/10 ; la page m'a répondu 403) | cette page Parcoursup |
| **Frais de scolarité des IFSI privés et des formations hors université** (Croix-Rouge, instituts privés, écoles d'ergothérapie ou de psychomotricité privées) | aucune source nationale connue : frais fixés par chaque institut | pas de section nationale ; le coût d'une formation privée se lit sur sa fiche quand la base le porte |
| **Ergothérapie, psychomotricité, pédicurie-podologie, manipulateur radio, kinésithérapie** (droits en institut public) | non relevé | à chercher : une table officielle des droits de ces diplômes d'État, s'il en existe une |

## 4. Récupération, à faire en même temps

La table des droits des études de santé (section `-03`, qui porte orthophonie, orthoptie, audioprothèse) n'est pas
remontée pour la question « coût des formations paramédicales » : son titre dit « études de santé ». C'est un défaut de
recherche, pas de donnée. Deux pistes, à mesurer au recalcul : le mot « paramédical » dans le titre de la future section
de l'IFSI, et la règle de M1 étendue aux questions de coût du paramédical (B310).

## 5. Demande à Jarvis

Relever en copie datée, par ta méthode habituelle : (1) la version en vigueur de l'arrêté du 10 septembre 2019 ou
l'arrêté annuel 2026-2027 qui donne les droits du diplôme d'État d'infirmier ; (2) la page Parcoursup citée. Je prépare
ensuite les sections (extraits mot pour mot, thème T7, statut, date de revérification) et le contrôle manuel de 3 à 5
échantillons contre la source (ADR-026), pour le recalcul du gel de la v2t.
