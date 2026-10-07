# Banc Métiers v0.6 (v2i) contre la prod v2h, 07/10/2026

Ordre 2026-10-06-2027 ; go de Jarvis du 07/10 après validation du rendu par Matteo (11669). Contrat :
`docs/metiers/CONTRAT-metiers-v06.md` (règle de décision 8.6, complétude forte et faible décidée par Jarvis le 07/10).

## 0. Verdict

**NON PRÊT au sens strict de 8.6**, pour trois raisons mesurées, dont aucune n'est une erreur de fait répétée du lot
v0.5 :

1. **Complétude forte, 5 occurrences** :
   - 4 fois le même motif, toutes sur le métier d'actuaire (P1 Q2.1, P2 Q1.2, P2 Q2.1, P3 Q1.2). Le modèle écrit « ce
     sont les deux formations minimales citées par l'Onisep » ; le code ajoute, juste après, « Cette liste se limite aux
     formations de ma base ; la fiche Onisep en cite d'autres ». L'élève lit la limite, mais la phrase du modèle reste
     littéralement fausse ;
   - 1 fois une vraie faute (P2 Q7.1) : « seuls les deux cités plus haut sont reliés à ce master précis » exclut
     statisticien/ne industriel/le, qui est relié au master Mathématiques et applications.
2. **Réécritures déclenchées à tort, plus d'une par passe** (règle : au plus une) : passe 1 : 2 ; passe 2 : 1 ;
   passe 3 : 4. Causes : C4 (6), qui ne compte pas les masters écrits dans la voie d'accès de la fiche Onisep rendue
   par l'outil v0.6 ; F3 (b) (1), qui lit « économie » comme un master. Aucune phrase n'a été retirée.
3. **Complétude faible plus fréquente qu'en prod** : environ 12 listes partielles sans « notamment » sur 36 tours en
   v0.6, contre 2 sur 12 en prod (0,33 contre 0,17 par tour ; la prod ne compte qu'une passe).

Ce qui tient : 0 phrase juste retirée ; 0 identifiant invalide dans une réponse rendue ; aucune faute de voie
physique-chimie, de niveau, de sens (minimum présenté comme suffisant ou comme devenir) ni de montant ; aucun MEEF ;
`metiers` appelé aux 3 Q9 ; la rémunération du M2E gardée et citée.

## 1. Chiffres

| | v0.6 (v2i), 36 tours, 3 passes | prod v2h `1bcaad534375`, 12 tours, 1 passe |
|---|---|---|
| Tours réécrits | 8 (22 %), dont 7 à tort | 8 (67 %) |
| Phrases retirées | 0 | 5 |
| Réponses vides | 0 | 0 |
| Latence médiane / p90 / max | 9,3 / 19,9 / 62,5 s | 22,5 / 33,0 / 122,2 s |
| Coût facturé | 0,9027 USD (0,025 par tour) | 0,5241 USD (0,044 par tour) |
| Coût au tarif plein | 2,1661 USD | 1,0455 USD |
| Critères propres (décideur v0.5 joué après coup, section 4) | brut 7, 6, 6 sur 10 ; 9/10 par passe une fois ses faux rouges relus | brut 8/10 (Q2 « école », Q9), non relus en détail |

Total sous le go : **1,4268 USD facturés** (plafond 2,00).

## 2. Affirmations fausses (deux juges en union, puis ma relecture sur le texte rendu)

Notation : `docs/metiers/notation_v06.py` ; union des deux juges : `notation_banc/notation_v06_union.json` (62
FAUSSE, en double entre les juges), `notation_banc/notation_prod_union.json` (21). Je les ai relues une à une. Les
juges lisent la réponse brute : j'ai reclassé chaque relevé de liste d'après le texte RENDU, qui porte la phrase de
limite écrite par le code.

| Famille (8.6) | v0.6, 36 tours | prod, 12 tours |
|---|---|---|
| Complétude forte | 5 (4 « actuaire », chacune suivie de la limite écrite par le code ; 1 « seuls », P2 Q7.1) | 1 (Q6.1 : « les formations qui mènent au métier sont ces deux licences ») |
| Couple diplôme-métier | 0 de plus que P2 Q7.1 (P3 Q5.1 « master Informatique » : le texte de la voie d'accès Onisep le cite, relevé à tort) | 1 (Q1.1 : biostatisticien sous Mathématiques et applications) |
| Niveau, voie physique-chimie, sens, montant, identifiant invalide rendu | 0 | 0 |
| Complétude faible | environ 12 listes | 2 listes |
| Liste vidée par un retrait | 0 | 2 (Q8.1 : « sont : » sans rien, résidus de retrait) |
| Identifiant cité pour un fait juste porté par un autre enregistrement | 4 (concours d'enseignant-chercheur x2, compatibilité MIASHS-Informatique x2) | 2 (sections de procédure de Q4, Q9) |
| Attribution imprécise | 4 (« licence de mathématiques » dans la voie d'accès x2, Isfa, licences « limitées à ma base ») | 1 (alternance d'une autre fiche) |
| Hors lot (période d'un chiffre, « 13 masters Actuariat », mention d'un master) | 7 (« session 2025 » x5, « 13 » x2) | 2 (« 13 », master MIASHS présenté comme Actuariat) |
| Fausses alertes des juges écartées | « les mêmes études mènent » (P1 Q10.1, « mène à » est permis) ; « master Informatique » (P3 Q5.1) | « dont 9 de mention Actuariat » dit par la réponse |

## 3. Hypothèses du contrat (section 9), mesurées

- Recopie des identifiants : 389 citations sur 36 tours ; 1 tour avec des identifiants mal recopiés (préfixe `c-`
  au lieu de `m-`), relevés par F1 puis corrigés par la réécriture.
- Liens Onisep : 3 sur 3 aboutissent à la bonne fiche dans un navigateur (06/10).
- Front sans lot : les entrées métiers passent dans `sources` sous le type `procedure`, avec leur lien (trames
  archivées, `sources_front`).

## 4. Critères propres (écart à dire)

L'ordre demandait des critères propres « réécrits sur les faits, écrits et commités avant le banc ». **Je ne les ai pas
écrits** ; la notation par affirmations les a remplacés de fait, sans que je le dise. Pour ne pas laisser ce critère
vide, j'ai joué APRÈS le banc le décideur v0.5 (commité avant son propre banc) sur les deux séries
(`notation_banc/decider_v05_sur_v06_et_prod.json`). C'est une mesure après coup, pas un critère écrit avant. Brut :
v0.6 7, 6, 6 sur 10 ; prod 8 sur 10. Ses rouges v0.6 relus :
- Q1 « aucune mention de master avant le premier métier » : faux rouge connu (audit F 6) ;
- Q3 « suffisant » : faux rouge, la phrase dit « nécessaire, pas toujours suffisant » ;
- Q4 « voie bac+5 sans dates ni public » : faux rouge, la phrase dit le niveau du métier (licence plus M2E) ;
- Q9 « absence de lien non dite » : vrai et faible, comme en prod.

## 5. Ce que je propose (rien n'est codé, en attente de décision)

1. **C4** : compter comme adossé un master écrit dans un texte rendu par un outil, comme F2 le fait déjà pour les
   métiers. Mesure : les 6 réécritures à tort du banc.
2. **F3 (b)** : passer en trace seule. Règle 4.1 : précision 1 relevé juste sur 3 (rejeu 8.1 : 1/1 ; banc : 0/2).
3. **Totalisation « actuaire »** : à trancher. Faut-il compter comme bloquante une totalisation suivie immédiatement de
   la limite écrite par le code ? Si oui, le levier est dans la sortie de l'outil (la liste des formations minimales d'un
   métier limitée à 2 mentions pour actuaire), pas dans un mot de plus au prompt.
4. **P2 Q7.1** (« seuls les deux ») : une occurrence en 36 tours, aucun contrôle actif ne la voit. Elle reste au
   rapport.
Un rebanc ne serait pertinent qu'après 1 et 2, qui ne touchent que le vérificateur (rejeu hors ligne possible
d'abord, sans coût).

## 6. Conduite du banc (incidents)

- Pause de relecture du 1er tour : ma surveillance attendait la ligne « PAUSE » d'un `grep -v` qui tamponnait. Jarvis
  l'a relevé ; la référence prod a été surveillée par son fichier JSON.
- Référence prod : export `git archive origin/main` (97413b24) hors de l'arbre ; deux fichiers d'outillage de mesure
  copiés de la branche (`src/eval/multiversion/comptage.py`, `src/eval/battery/config.py` : comptage du cache), ni
  `src/v2` ni `src/api` touchés ; empreinte relue dans l'archive : `src_v2_sha 1bcaad534375`, prompt v4 `380505e5c9ff`,
  base `c44cb994d85e`. Arrêtée par sa garde de passe (0,50 USD) après Q8, complétée par Q9 et Q10 sous le même go.
- Juge B du lot 02 v0.6 : a regroupé certaines listes en une affirmation (écart signalé par lui) ; l'union avec le juge
  A et ma relecture couvrent ces tâches.
