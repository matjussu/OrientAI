# Lecture des 36 réponses de l'éclaireur A

Claudette 2, 02/11/2026. Grille : `GRILLE-lecture.md`, écrite avant d'ouvrir les réponses. Lecture figée et commitée
**avant** d'avoir lancé le filtre B. Un seul lecteur, qui a écrit le prototype.

## 1. Répond-elle à la question ?

| Question | prod | A avec réflexion (a1) | A sans réflexion (a2) |
|---|---|---|---|
| V-INF-01.0 | oui | oui | oui |
| V-SAN-03.0 | oui | **non** : secours, 7 fiches de chiffres bruts, aucun classement | **en partie** : classe les IFSI, mais pas pour une élève de ST2S (part de bacs techno non lue, proposée en relance) |
| V-INF-17.0 | oui | oui | oui |
| V-INF-08.0 | oui | oui | oui |
| V-MAT-15.0 | **non** : secours, chiffres bruts dont le PASS, pas d'explication | oui | oui |
| V-SAN-07.0 | oui | **non** : secours, 3 DTS seulement, ni différence DE/DTS ni comparaison | oui |
| V-INF-20.0 | oui | **non** : secours, une seule fiche (BUT d'Amiens), hors sujet pour la question | oui (tour en partie servi par Mistral) |
| V-INF-06.0 | **non** : secours, chiffres bruts, rien sur Parcoursup ni la réorientation | oui | oui |
| V-SAN-20.0 | oui | oui | oui |
| V-MAT-14.0 | oui | oui | oui |
| V-INF-05.0 | oui (brouillon rendu à l'échéance) | oui | oui |
| V-MAT-09.0 | oui | oui | oui |
| **Total** | **10 oui, 2 non** | **9 oui, 3 non** | **11 oui, 1 en partie, 0 non** |

Tous les « non » sont des réponses de secours à l'échéance de 120 s. Aucun autre n'a été relevé.

**Point dur 5 de la règle** (aucun « non » en a2 là où la prod répond « oui ») : tenu. Il y a un « en partie » en a2 là où
la prod répond « oui » : V-SAN-03.0.

## 2. Fautes de fond vues à la lecture (hors de la note, section 2 de la grille)

La grille ne les note pas, mais elles comptent. C'est la principale réserve de cette lecture. Chaque point marqué
« vérifié » a été recherché dans les textes rendus par les outils du tour (`trace.outils`). La vérification a ciblé ce
qui m'a paru douteux, **elle n'est pas exhaustive et n'a pas été la même pour tous les chiffres** : les chiffres sont
l'affaire du vérificateur et du filtre B.

### A sans réflexion (a2) : du savoir hors de nos données

| Tour | Ce qui est écrit | Vérifié contre les outils du tour |
|---|---|---|
| V-SAN-20.0 | « Les diplômes d'État paramédicaux (infirmier, kiné, manipulateur radio, etc.) se préparent dans des instituts publics rattachés à l'université : les droits d'inscription sont ceux de l'université, par exemple 178 € », **avec une citation de Service-public** | **Non adossé.** La section donne le tarif de la licence ; elle ne parle ni de kiné ni d'instituts rattachés. La prod et a1 disent au contraire ne pas avoir le montant pour les IFSI. **La plus grave des fautes vues : l'élève peut croire que tout le paramédical coûte 178 €.** |
| V-SAN-20.0 | « Le taux réduit (118 €) s'applique si tu bénéficies d'une bourse », avec citation | **Non adossé.** La section donne le tableau des taux, sans condition de bourse (0 occurrence de « boursier »). |
| V-INF-17.0 | « jusqu'à 20 formations », « dès décembre », « entre décembre et janvier », « jusqu'en mars », **avec citation de Service-public** | **Absent** des outils du tour. La prod, sur ses sections, écrit 10 vœux, et 10 de plus en apprentissage, et que le calendrier 2027 n'est pas publié. |
| V-INF-05.0 | coût « plusieurs milliers d'euros par an », « taux d'échec important en L1 », « ambiance prépa intégrée » | Absent (sans citation). |
| V-MAT-15.0 | « Beaucoup de candidats postulent [...] en vœu de sécurité, souvent derrière un PASS » | Absent, présenté comme un fait (la prod ne l'a pas écrit ; a1 écrit une déduction voisine, voir plus bas). |
| V-SAN-07.0 | « Globalement, les DTS affichent souvent des taux d'accès un peu plus élevés que les DE » | Non établi : aucune comparaison nationale n'a été rendue. La prod dit l'inverse : « ça dépend de l'établissement, pas du diplôme ». |
| V-SAN-07.0 | Rockefeller « gratuit pour l'apprenti » | Absent. |
| V-INF-01.0 | Master après un BUT « sur dossier, souvent [...] », poursuites « souvent en école d'ingénieurs ou en master » | Aucune recherche de procédure dans ce tour, aucune source affichée. La prod et a1 ont cherché et citent MonMaster. |

**Défauts de forme en a2 :**
- V-SAN-03.0 : « 19 places... pardon, D.E Infirmier » (une auto-correction visible par l'élève) ; une liste annoncée « du
  plus accessible au moins accessible » qui ne l'est pas (68, 65, 68, 67, 30), et Croix-Rouge présenté comme le plus
  accessible alors que la même réponse cite ensuite Angoulême à 72 % ;
- V-SAN-07.0 : nom de fiche collé dans la phrase (« HCL secteur Est D.E manipulateur/trice ») ;
- V-INF-20.0 : « ma limite de recherches pour ce message est atteinte » (le prompt interdit ces mots) ; « BTS CIELA / CIELB ».

**Ce qui est bon en a2 :** réponses complètes et directes sur V-MAT-15.0, V-INF-06.0, V-INF-08.0 et V-MAT-09.0, où la
prod tombe parfois à l'échéance. L'absence de donnée est souvent dite (V-MAT-09.0, V-INF-08.0, V-INF-05.0).

### A avec réflexion (a1)

- V-MAT-15.0 : « presque tous l'ont refusée », « elle a été parcourue jusqu'au 378e » : déductions à partir de la fiche
  (378 pouvant recevoir une proposition, 15 ont intégré), pas des faits rendus tels quels. Raisonnables, non sourcées.
- V-INF-17.0 : BUT « alternance à partir de la 2e année » : non vérifié.
- V-INF-05.0 : coquille « évental ».
- Aucune faute du niveau de V-SAN-20.0 a2 relevée.

### Prod

- V-INF-08.0 : l'ouverture a perdu sa phrase, le texte commence par « Sur ses admis de 2025 : 9 sur 10... », sans dire si
  le master est accessible : effet probable de la réécriture ou du retrait de phrases, non vérifié.
- Aucune faute de fond du niveau de V-SAN-20.0 a2 relevée, **mais je l'ai moins cherchée** : la prod répond dans mes
  mêmes réponses de référence, et j'ai comparé a2 à elle plus qu'elle à a2.

## 3. Ce que cette lecture ne dit pas

- Elle ne juge pas les paires chiffre-formation : c'est le filtre B, lancé ensuite.
- Un seul lecteur, une passe, 36 réponses, et il a écrit le prototype.
- Elle ne compte pas à la même profondeur dans les trois bras (voir ci-dessus). Un juge indépendant, sur go, la
  recouperait.
