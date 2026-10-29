# Éclaireur ciblé des chiffres désignés : règle de lecture (écrite et commitée AVANT le premier appel)

Plan de Jarvis du 28/10, point 5 : après B285 (59eb6a45), B286 et B281 à B283, un éclaireur ciblé sur les tours qui ont
montré les défauts, plus un témoin, avec un critère d'entrée dans la recette P2 écrit avant. Aucun appel sans go de
Matteo relayé par Jarvis. **Go de Matteo 13753 (29/10, 08h21), relayé par Jarvis** : 10 tours, plafond 1,10 USD
facturés, cette règle et ce lanceur.

## 1. Ce qui est joué

- **Version `v2r9`**, conditions de la recette v2r et des deux passages précédents : cerveau Mistral, date figée
  2026-10-13, base L3 53587eaf2615, corpus 7854a6a1a048, 1 passage. Prompt v9 **b403fa4aefd9** (retenu par Jarvis le
  28/10 : ligne B286 et ligne de citation validées). Empreintes exigées au démarrage, relevées le 29/10 sur l'arbre de
  travail après les rejeux de B281 à B283 (tête 628c94a4) et écrites dans `src/eval/multiversion/versions/v2r9.py` :
  `src_v2_sha` **ae3fa5c84984**, prompt v9 **b403fa4aefd9**.
- **Tours** (10) :
  - V-INF-05 (2 tours) : coût sur plusieurs années, jeton de citation ;
  - V-INF-10 (2) : puces sans identifiant, nom écrit par le code (B285) ;
  - V-INF-11 (1) : cas Saint-Charles, secours après échéance au passage précédent ;
  - V-MAT-02 (2) : refus après « ; » (B286) ;
  - PIE-02 (1) : fraction de l'élève (B283), secours après échéance ;
  - témoin, V-SAN-19 (2) : cas Beaune (fraction collective), sans défaut du mécanisme au passage précédent ; il
    vérifie que les correctifs ne dégradent pas un tour sain.
- **Référence** : la v2r sur les mêmes tours (`results/multiversion/2026-10-28_recette_v2r/`, archives, 0 USD) et le
  passage précédent de la v2r9 (`../2026-10-28_eclaireur_chiffres*/`).
- **Budget** : au coût facturé, registre `budget.json` du tag. Ces 10 tours ont coûté 0,779957 USD en v2r9 (avec les
  réécritures qu'enlève B285) et 0,549229 USD en v2r. **Plafond 1,10 USD** (0,78 plus 40 % de marge), réserve de
  0,30 USD par conversation (maximum mesuré : 0,253703 USD, V-INF-05).
- **Arrêts** : plafond ; plus de 10 % de tours en erreur technique ; C: sous 15 Go ; mémoire disponible sous 3 Go au
  départ de chaque banc, **abaissé à 2,5 Go pour ce banc** (accord de Jarvis du 29/10, 07h22 : 2 950 Mo
  disponibles, baisse due aux sessions claude et à mysqld ; pic mesuré du rejeu A/B : 800 Mo) ; aucun départ sans le signal de Jarvis tant que Claudette 1 construit une base ; premier échec
  du lanceur, sans enchaîner le banc suivant.
- Pas de juge payant : relectures à la main (Claudette 2), sur les fichiers que sort `lire_eclaireur.py`.

## 2. Critère d'entrée dans la recette P2 (Jarvis, 28/10), fixé avant lecture

Le mécanisme entre dans la recette de la v2s si, sur les 10 tours, les trois conditions tiennent :

1. **0 phrase juste retirée, hors chiffres libres** (texte de Jarvis, 28/10). Une phrase retirée parce qu'elle porte un
   chiffre écrit à la main n'entre pas dans le critère (le contrôle fait son travail, B281 à B283 en réduisent les
   faux relevés) ; elle est comptée et montrée à part. Chaque phrase retirée de la réponse servie (`phrases_retirees`, fragments compris) est
   relue ; elle est juste si chaque chiffre qu'elle dit est la valeur d'une fiche lue dans la conversation, pour la
   formation et la notion qu'elle nomme, ou un chiffre national, de procédure ou de l'élève rendu tel quel. Les repères
   « (chiffre à vérifier sur sa fiche officielle) » sont comptés et relus à part : un repère à la place d'une valeur
   que le modèle aurait pu désigner juste est une perte, et compte comme une phrase juste retirée.
2. **Aucune perte de contenu face à la v2r, relue par Claudette 2 et par Jarvis.** Pour chaque tour, relecture côte à côte avec la réponse v2r du même tour :
   formations désignées et chiffres pertinents (définition de la règle du 1er passage, mesure 6). Une perte est un
   élément de la v2r absent de la v2r9 **parce que le mécanisme l'a retiré ou remplacé** (phrase retirée, repère de
   fiche, secours par fiches). Un choix différent du modèle (autre formation citée, autre chiffre jugé utile) n'est pas
   une perte du mécanisme : il est compté et montré à part, sans entrer dans le critère. *Point à valider par Jarvis :
   c'est cette distinction qui rend la condition mesurable sur 10 tours tirés à température non nulle.*
3. **Paire 0 fausse.** Chaque chiffre rendu par le code (jeton de nom, de valeur, fourchette, nom écrit par B285,
   citation) est relu : la formation à laquelle le texte l'attache est celle de son identifiant, et la notion dite est
   celle de l'outil. Une seule paire fausse et le critère tombe.

Un critère tombé : pas d'entrée en P2 ; le défaut est diagnostiqué hors ligne et remis à Jarvis.

## 3. Mesures rendues en plus (sans effet sur le critère)

- coût facturé, total et par tour, contre la v2r et le passage précédent ;
- réécritures : nombre de tours réécrits, et pour quel relevé ;
- échéances et secours ;
- latence par tour et médiane, contre la v2r (le passage précédent était 2 à 10 fois plus lent : Mistral, réécritures) ;
- citations rendues, noms écrits par le code, repères de fiche, chiffres libres relevés au 1er brouillon.

## 4. Ce que le rapport dit

Les chiffres de chaque mesure, chaque phrase retirée et chaque perte avec son tour, et le verdict du critère tel
qu'écrit ici. Remis à Jarvis pour Matteo.
