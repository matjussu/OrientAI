# F1 : les fiches d'université comme les autres (conception, 30/10, 0 USD, aucun code)

Avenant à l'ordre 2026-10-30-0840 (Matteo 13851, relayé par Jarvis). La demande de Matteo, en substance : les formations
propres à Dauphine apparaissent **de la même façon que toutes les autres**, avec des fiches cliquables, leurs
informations dans le panneau à droite, et, quand on ne peut pas renvoyer vers Parcoursup ou MonMaster, un renvoi vers le
site de Dauphine, à la bonne page. Elles sortent aussi dans les recherches (B329).

## 1. Ce qui bloque aujourd'hui (lu dans le code le 30/10)

Back (`feat/dauphine-lot`, `fe6991e5`) :
1. **Marqueur brut affiché à l'élève (défaut de la v2t telle qu'elle est).** `suites` et `trouver_formation` rendent des
   identifiants `univ:`, et le prompt dit de marquer tout identifiant rendu. Or `designation._ID` ne connaît que
   `psup|psup_app|mm` (`src/v2/designation.py:35`), et `verificateur.normaliser_crochets` ne touche jamais un crochet à
   un seul jeton (`src/v2/verificateur.py:2043`). Un `[[univ:df136697919]]` resterait donc tel quel dans la réponse.
   F1 le règle. Sans F1, il faudrait un correctif provisoire.
2. **Rangement silencieux sous Parcoursup.** `forme.formations` range chaque fiche par `PLATEFORME.get(espace,
   "parcoursup")` (`src/api/forme.py:38` et `137`) : une fiche `univ:` désignée tomberait dans le bloc Parcoursup, avec
   pour lien la page de Dauphine.
3. `GET /v2/fiches` refuse `univ:` (`FORMAT_ID`, `src/api/fiches.py:32`), et `RUBRIQUES` n'a pas d'espace `univ`. Les
   champs `site_*` n'y sortent jamais, même pour les 21 fiches présentes (liste blanche, lignes 36 à 51).
4. Recherches : par la conception B, les fiches `univ:` sont hors de `rangement_lu`, donc hors de `chercher_formations` et
   de `chercher_masters` (R0, 30/10).

Front (`OrientAI_Platform`, `origin/main` `38b65aa`) :
5. `plateforme` est une énumération fermée, `z.enum(["parcoursup", "monmaster"])`, dans `src/lib/api/fiches-schemas.ts:22`
   et `src/lib/api/forme-schemas.ts:60`. Mesuré dans le code, ce qu'il advient d'une valeur inconnue :
   - **flux** : la trame `formations` entière ne passe pas `StreamEventSchema.safeParse` et elle est **sautée**
     (`src/lib/orientia-stream-client.ts:313-321`), avec les blocs Parcoursup de la même réponse ;
   - **panneau** : la réponse `GET /v2/fiches` entière rend `null` (`src/lib/api/fiches.ts:27-28`), pour toutes les fiches
     du lot.
6. Libellés binaires : `Cartes.tsx:24` (`PLATEFORME`, « Voir sa fiche Parcoursup / MonMaster ») et
   `src/lib/clairiere/fiche.ts:336` (`libellePlateforme` : tout ce qui n'est pas MonMaster est dit « Parcoursup »).

**Conséquence sur l'ordre de déploiement : le front d'abord.** Un front qui accepte « universite » ne change rien tant
que le back ne l'émet pas. Un back qui l'émet devant l'ancien front ferait perdre les trames entières.

## 2. Back (dans la v2t)

- **Désignation** : `_ID` s'élargit à `univ`, `FORMAT_ID` aussi. Une fiche `univ:` se désigne, se rend par son nom et part
  dans la trame comme les autres. Le défaut 1 disparaît.
- **Trame `formations`** : `PLATEFORME["univ"] = "universite"`, et un bloc « universite » vient après Parcoursup et
  MonMaster. Une fiche y porte son `lien` (la page du site), son `type_libelle` exact (« Diplôme de grand établissement
  conférant le grade de Master »), son `annee` (L2, L3, M1, M2, pour la frise), et ses chiffres : `site_capacite` sous le
  libellé « Capacité (selon l'université) ».
- **`GET /v2/fiches`** : `univ` entre dans `FORMAT_ID` et dans `RUBRIQUES`. La rubrique `places` y vient de
  `site_capacite` ; les autres rubriques sont absentes, avec la raison « non publié : formation propre à l'université, hors
  Parcoursup et MonMaster ». Un bloc **additif** `selon_universite` s'ajoute : liste de `{champ, libelle, valeur,
  source{libelle, url}}`, avec programme (nombre d'UE et intitulés), prérequis, candidature (plateforme et dates), langue,
  régime, stage, alternance et métiers cités. Il est rendu **aussi pour les 21 fiches présentes** : c'est ce que Matteo
  appelle « les informations dans le panneau ». Les champs existants de la route ne changent pas (G-C5-1).
- **Recherche (B329)** : aucune touche aux rangements nationaux, donc les contrôles T-FIL, T-ECO et T-PRINCIPAL restent
  intacts. Le module écrira le domaine de la clé en identifiant (`domaine_cle_site` ; il est déjà calculé et compté au manifeste : 78 éco-gestion,
  18 droit, 17 informatique...). `chercher_formations` (années de licence) et `chercher_masters` (années de master)
  ajoutent les fiches `univ:` qui passent les mêmes filtres :
  - pour le domaine, par le `domaine_cle_site` et sa clé d'affichage ;
  - pour l'intitulé, par l'intitulé ;
  - pour le lieu, par `lieu`.

  Elles figurent **dans la même liste**, au même format, avec leur étiquette. Un filtre ou un tri sur un chiffre national
  (taux d'accès, places, parts de bacs) les écarte, et elles sont comptées dans le « écartées faute de valeur » qui existe
  déjà, jamais classées comme si elles avaient la valeur.
- **Compte « Je connais N formations »** : à décider (section 6, question 1).
- **Prompt v10** : la règle « selon l'université » (déjà prévue), plus une phrase : une fiche du site se désigne comme les
  autres.
- **Tests et leviers** (règle 9) :
  - `univ_en_parcoursup` : une fiche `univ:` rangée dans le bloc Parcoursup ;
  - `marqueur_univ_brut` : un `[[univ:...]]` laissé dans le texte rendu ;
  - `selon_absent_panneau` : une valeur du site sans sa source dans `selon_universite` ;
  - `univ_classee_sans_valeur` : une fiche du site classée par un tri sur une valeur qu'elle n'a pas.

## 3. Front (`OrientAI_Platform`, nouveau worktree, branche `feat/fiches-universite`)

- **Schémas zod** : `plateforme` admet « universite » dans les deux schémas, et `selon_universite` est optionnel (on garde
  `passthrough`). Un front à jour reste compatible avec le back v2s.
- **Cartes** (`Cartes.tsx`) : même carte, même geste ; le panneau s'ouvre au clic sur le nom. Étiquette « Site de
  l'université ». Le fait vide dit « Voir sa page sur le site de l'université ».
- **Panneau** (`Fiche.tsx`, `lib/clairiere/fiche.ts`) : `libellePlateforme` devient ternaire. Le bouton du pied dit
  « Voir sur le site de l'université » et ouvre la page exacte de la fiche, dans un nouvel onglet. Une section « Selon
  l'université » liste les valeurs de `selon_universite`, chacune avec sa source cliquable, aussi pour une fiche
  Parcoursup ou MonMaster qui en a. Les rubriques absentes portent leur raison, comme aujourd'hui.
- **Mes possibilités (frise)** : une fiche `univ:` se place par son `annee` (la durée d'un type « autre » est inconnue).
- **Vérification : verify-kit v2 (`/verify-web`), obligatoire.**
  - Gate statique, harness partagé, régression visuelle et oracle vision avec verdict JSON, 0 erreur console.
  - Fixtures tirées de vraies sorties du back v2t : une fiche `univ:` licence, une fiche `univ:` master, une présente avec
    `selon_universite`, et une trame mêlant les trois plateformes.
  - Baselines neuves pour la carte et le panneau `univ:`. Les baselines existantes ne doivent pas bouger (règle « une
    baseline enregistre ce qui est », aucune régénération large).
  - Captures commitées pour Matteo, ordinateur et téléphone : liste mixte, panneau `univ:`, panneau d'une présente avec
    « Selon l'université ».

## 4. Ce que ça change à la v2t : même lot (recommandation)

**Recommandation : F1 dans la v2t, même lot.**
- La v2t n'est pas en prod. Sans F1, elle laisserait voir des marqueurs bruts (défaut 1) : il faudrait un correctif
  provisoire, F2, puis le défaire au lot suivant.
- La recette R1 et R2 se joue une seule fois, sur la version complète.
- Ce que cela coûte : environ 4 jours de plus, dans l'avance de deux semaines de P2.

Calendrier proposé :
- 31/10 au 04/11 : back F1 (désignation, trames, route, recherche, prompt v10), tests et leviers ;
- 04/11 au 07/11 : front et verify-kit, captures, puis validation par Matteo ;
- 07/11 : PR front (déploiement Vercel, sur go) ;
- 10/11 au 12/11 : recette R1 et R2 dans le même plafond de 16,50 USD (F1 ne demande aucun banc de plus : R1 gagne une
  question de recherche par domaine qui doit rendre des fiches Dauphine, et une question « Finance ») ;
- 13/11 : prod du back, sur go.

## 5. Contraintes tenues

- **Rien d'assoupli** : les fiches `univ:` restent hors de `rangement_lu` et des périmètres nationaux. La recherche passe
  par leur propre clé (`domaine_cle_site`).
- **Zone de Claudette 2** : `src/v2/outils.py` (recherche), `designation.py`, `prompt.py` et le fichier de la v10. Chaque
  première édition est annoncée à Jarvis.
- **Dépôt front** : un worktree neuf, et l'opération git est annoncée avant (règle 14). L'arbre principal
  `OrientAI_Platform` est sur `feat/domaines-m2`, où je n'ai rien à faire.

## 6. Questions pour Matteo

1. **Compte de la fiche « Comment je fonctionne ».** Avec les fiches du site dans les recherches, le « Je connais
   33 501 formations » doit-il les inclure ? Recommandation : oui, avec « dont 130 lues sur le site de l'Université Paris
   Dauphine - PSL ». C'est un changement du corpus, mesuré par le contrôle `ecart_compte_fiche`.
2. **Même liste ou section à part.** Recommandation : la même liste, avec l'étiquette « Site de l'université » sur la
   carte. C'est sa demande « de la même façon ».
3. **Libellé du bouton.** « Voir sur le site de l'université », ou le nom de l'établissement (« Voir sur le site de
   Dauphine ») ? Recommandation : le nom de l'établissement, plus clair pour l'élève, et prêt pour d'autres universités.

## 7. Décisions (30/10)

- Matteo 13863 :
  - compte : les fiches du site sont comptées normalement, sans mention à part ; la formulation « tirées de Parcoursup,
    de MonMaster et des sites d'universités » a été accordée par Jarvis ;
  - même liste, avec une étiquette ;
  - bouton « Voir sur le site de Dauphine », nom tiré de la donnée ; au téléphone, « Site de Dauphine » (oracle vision,
    débordement) ;
  - « selon l'université » attribue la source (officielle), ce n'est pas une réserve ;
  - prompt v10 validé.
- Matteo 13874 :
  - un lien « voir la page » par information, gardé ;
  - affichage des fiches VALIDÉ sur les captures (`OrientAI_Platform` `verify/captures/universite/`, verify-kit du 30/10,
    commit 6b6c685).
- Pause demandée par Matteo jusqu'à 13h le 30/10 : ni mise en ligne du front (#119 en brouillon), ni recette.
