# Forme des réponses : faisabilité du lot 1 (ordre 2026-10-01-1630, 01/10/2026)

Phase de faisabilité, sans code de prod : 0 appel API (ni Mistral, ni juge, ni sous-agent), prod lue seulement, prompt
et `src/` non touchés. Toutes les mesures se rejouent hors ligne :

```bash
python docs/forme/mesures/regle_forme.py      # comptes -> docs/forme/mesures/regle_forme.json
python docs/forme/mesures/page_rendu.py       # page   -> docs/forme/rendu/rendu-forme.html (+ apercu.html)
python docs/forme/mesures/controle_page.py    # chaque chiffre et lien de la page contre la base (exit 1 sinon)
node docs/forme/verify/rendu.verif.mjs        # interactions (verify-kit v2)
```

## 0. En bref

- **Le flux porte déjà les étapes** : la trame `etape` existe de bout en bout. Le back l'émet à chaque appel d'outil
  (`src/v2/pipeline.py:245-248`, phrase de `phrase_etape`, `:102`), le front l'affiche dans le loader
  (`src/app/home-chat.tsx:149`, `ThinkingLoader`). L'animation A est un travail de front. La liste des étapes pour le
  repli « Vérifié » se joint à la fin du tour depuis la trace, sans toucher `src/v2`.
- **Les composants `structured` du front ne sont pas branchés sur la v2** : le back v2 n'émet aucune trame
  `structured` (0 occurrence dans `src/api/v2.py`, et le contrat le dit, section 3). Leur schéma est construit pour un
  texte découpé, pas pour des fiches : pas d'identifiant de formation, des valeurs en chaînes, un tableau avec les
  options en colonnes, sans tri. Les composants de liste, de tableau et de fiche sont à écrire ; le style et le
  `SourceChip` se reprennent.
- **Liens** : Parcoursup a un lien dans la base pour 2 937 formations sur 2 939 (`psup`) et 516 sur 526 (`psup_app`). Le
  lien MonMaster est établi : `https://monmaster.gouv.fr/formation/{uai}/{ifc}/detail` (480 masters sur 480 ont leur
  `uai`), vérifié au navigateur. Rien de ça n'arrive au front aujourd'hui.
- **Règle rejouée sur v2e5 (le cerveau servi en prod), 85 réponses hors court-circuit**, critère (c) : texte seul 16,
  liste 38, tableau 31. La classe ne dépend pas de l'attribution pour 69 réponses sur 85. Pour les 16 autres, elle
  dépend de la façon de compter les formations.
- **Le critère « ids des porteurs » surcompte** : 39 % des chiffres adossés en v2e6 (708/1 823) ont plusieurs porteurs.
  En v2e5, 20 réponses sur 85 changent de classe entre (a) et (b).
- **Attribuer les formations à partir du texte est fragile** : en v2e5, 403 chiffres ont plusieurs porteurs de portée
  formation, et le nom écrit dans la ligne n'en départage que 52. C'est le choix structurant du lot 1 : le code
  déduit (prompt intact), ou le modèle désigne (re-banc). Les deux voies sont chiffrées en section 6.

## 1. Flux v2

### 1.1 Ce que `/v2/answer/stream` émet aujourd'hui

Contrat `docs/prod/CONTRAT-interface-v2.md` v1.0, vecteurs `docs/prod/vecteurs_sse_v2.json` (V1 à V5), code
`src/api/v2.py:257-315` :

```
etape*  ->  sources  ->  token  ->  done        |        etape*  ->  error
```

| Trame | Contenu réel |
|---|---|
| `etape` | `texte` : phrase de `phrase_etape(nom, args)`, émise **avant** l'exécution de l'outil (`pipeline.py:245-248`) |
| `sources` | une entrée par couple (formation, source) des porteurs adossés (`pipeline.py:417-420`), plus une par source de procédure (`v2.py:203-213`) |
| `token` | la réponse entière, une seule fois |
| `done` | `latency_ms`, `conversation_id`, `version: "v2e5"`, `secours`, `court_circuit` |

### 1.2 Points d'accroche

| Besoin | Où | Touche `src/v2` ? |
|---|---|---|
| étapes en direct, texte actuel | déjà fait (`lancer.on_etape`, `v2.py:234`) | non |
| liste des étapes lisibles pour « Vérifié » (outil, arguments, nombre trouvé, erreur) | fin du tour, `r["trace"]["outils"]` dans `flux` (`v2.py:299`), jointe à `done` ou dans une trame dédiée | non |
| étapes lisibles **en direct** avec le nombre trouvé | `_boucle` (`pipeline.py:210-264`) : passer `(nom, args)` au rappel avant l'outil, et `(nombre, erreur)` après | **oui** : `src_v2_sha` change, donc `ATTENDU` (`v2.py:38`) et les empreintes du canary |

`src_v2_sha` couvre tous les `.py` et `.json` de `src/v2/` (`v2.py:67-74`). Un changement limité au rappel ne modifie
pas les réponses ; on peut le prouver par un test qui compare `repondre` avec et sans rappel. Est-ce que ça dispense
d'un re-banc ? **Décision de Matteo**, non tranchée ici.

### 1.3 Les étapes sur deux traces réelles

Les deux traces sont rendues dans la page (section « Pendant l'attente ») : F-R10 tour 0 (6 outils, 36,9 s) et G5-06
tour 0 (6 outils, 50,1 s). Défauts mesurés dans les phrases servies aujourd'hui, sur les 86 réponses v2e5 :

- `je lis la fiche None` (F-R02) : `lire_fiche` appelé sans id valide ;
- codes bruts : `IFSI diplome_sante`, `dans le département 63`, `les valeurs possibles de secteur_master` ;
- question du modèle recopiée en entier pour `chercher_connaissance` (jusqu'à 150 caractères) ;
- étapes identiques répétées (`je cherche les masters MIAGE` 3 fois, F-R07) ;
- un outil en erreur s'affiche comme une recherche normale (F-R10 : le premier `chercher_formations` rend
  `filtre_invalide`). La phrase proposée le dit (« recherche refusée, je la reformule ») ;
- le nom des départements est vide dans la base (`lieu.departement` NULL pour 59 et 63) : la phrase proposée garde le
  code plutôt que d'inventer un nom.

### 1.4 Ce que ça change au contrat et aux vecteurs

Proposition pour un CONTRAT-interface-v2 v1.1, à écrire avant le code :

- une trame `formations` entre `sources` et `token` : par formation, `id`, `espace`, nom officiel, `specialite`,
  établissement, commune, `lien`, et ses chiffres `{champ, libelle, session, valeur, unite, source: {id, libelle, url}}` ;
- `done.verification` : étapes structurées, nombre de chiffres vérifiés, fiches porteuses, fiches consultées ;
- `sources` corrigée (section 3) ;
- ordre garanti : `etape* -> sources -> formations? -> token -> done`. Un front qui ignore `formations` reste correct,
  car le client saute toute trame inconnue (`orientia-stream-client.ts:313-321`). La bascule reste réversible ;
- vecteurs à ajouter : V6 liste, V7 tableau à deux plateformes, V8 étape en erreur, et pour chaque garantie un levier
  qui la casse (règle 9).

## 2. Front

- **Branchement** : `home-chat.tsx:197-208` traite un `structured` qui n'arrive jamais de la v2. Témoins :
  `grep -c structured src/api/v2.py` = 0 ; contrat v1.0 section 3 (« Pas d'événement `faithfulness` ni
  `structured` »). Seuls tests : `orientia-stream-client.test.ts:165` (trame simulée) et `conversations.test.ts:198`
  (stockage), tous deux sur un mock du mode récit.
- **Réutilisable ?**
  - `ComparisonTable` : options en colonnes, critères en lignes, valeurs en chaînes, aucun tri. Un tableau de 6 à
    34 formations demande l'inverse (formations en lignes, tri numérique).
  - `FormationCard` : une « piste » du mode récit (titre, pourquoi, sources `S1..SN`), sans chiffres.
  - `SourceChip` et `source-resolver` : la logique « lien ou puce non cliquable » se reprend.
- **Écart de schéma** : `NarrativeResponse` n'a ni identifiant de formation, ni valeur numérique, ni lien d'un chiffre à
  sa source. Le schéma de la trame `formations` (1.4) est nouveau. L'état React (`MessageData`) et le stockage local
  (`StoredMessageSchema`) doivent le porter, avec rétrocompatibilité.
- **Loader** : `ThinkingLoader.tsx` affiche déjà la dernière `etape`. Le reflet, le glissement et le repli en
  « Vérifié » sont du front seul.

## 3. Sources : ce qui arrive au front

- **Formations** : `{source, id, nom, etablissement, ville}`, une entrée par couple (formation, source). Les puces sont
  donc en double ou en triple : Q1 de la recette, BUT Informatique de Carquefou en 3 puces (2025, 2024, fiche
  publique). Il n'y a ni lien, ni `uai`, ni `specialite`.
- **Procédures** : `{source: "procedure", id, provenance}`. Le front n'a pas de nom à afficher et retombe sur
  `source.source` : 5 puces « procedure » sur Q12. Une section de procédure portée par un chiffre arrive comme puce
  brute (« esr-lp-but-86602 » sur Q2). Mesure : transcription de la recette, 23 réponses (section 4.4).
- **Nom cliquable** : faisable pour 100 % des masters et 99,6 % des formations Parcoursup, avec ce que la base contient
  déjà (`lien_officiel`, `uai` + `identifiant_source`). Le back doit l'envoyer.
- **Relier chaque chiffre à sa source** : rien ne le permet aujourd'hui côté front (`sources` est une liste à plat).
  Côté back, tout est disponible à la fin du tour : `verification_finale.adosses` donne la ligne, la valeur et les
  porteurs `{id, cle, source_id}`, et la base donne la source avec son URL. La page le fait pour 224 chiffres, contrôlés
  un par un contre la base.
- **Lien MonMaster** :
  - `curl` rend la même page pour un vrai ifc et un faux (application Angular), ce n'est donc pas un témoin ;
  - au navigateur headless (Playwright du verify-kit), `/formation/{ifc}` rend « Page non trouvée » pour tous ;
  - `/formation/0931238R/0900828A12M7/detail` et `/formation/0931238R/0900830CUA2R/detail` affichent leur formation ;
  - un ifc inventé avec le même `uai` rend « Page non trouvée ».

## 4. Règle rejouée hors ligne

Règle : 0 formation citée, texte seul ; 1 à 5, liste compacte ; 6 et plus, tableau. Les court-circuits sont hors
règle. Script `docs/forme/mesures/regle_forme.py`, sortie `regle_forme.json` (une ligne par réponse, avec ses raisons).

### 4.1 Corpus

- **v2e5, référence** (le cerveau servi en prod : `VERSION = "v2e5"`, `src/api/v2.py:33`) : 86 réponses, à savoir
  `v2e5__g5` 45, `v2e5__gatef` 32, `v2e5__lot0` 8, `v2e5__vertical` 1. Le palier 0 (9 tours de mise au point) est
  exclu.
- **v2e6, comparaison** : les 213 réponses de Jarvis. Son comptage est reproduit à l'identique : 0 formation 98 dont
  2 court-circuits, 1-5 64, 6+ 51.
- **v2e6_g5** : les 45 mêmes tours G5 joués en v2e6, appariés à `v2e5__g5`.

### 4.2 Trois façons de compter les formations citées

- **(a)** tous les porteurs des chiffres adossés (critère de Jarvis).
- **(b)** porteurs de portée « formation » (table `valeur`). Pour un chiffre à plusieurs porteurs, seulement ceux dont
  la formation est nommée dans la ligne. La borne haute garde tous les candidats d'un chiffre non départagé.
- **(c)** (b) plus les formations rendues par les outils de la conversation, nommées dans une ligne sans chiffre
  (« en passant »).

| corpus | critère | texte | liste | tableau |
|---|---|---|---|---|
| v2e5 (85 hors court-circuit) | (a) | 17 | 19 | 49 |
| | (b) | 19 | 35 | 31 |
| | (b) borne haute | 18 | 21 | 46 |
| | **(c)** | **16** | **38** | **31** |
| v2e6 (211) | (a) | 96 | 64 | 51 |
| | (b) | 108 | 75 | 28 |
| | (c) | 102 | 74 | 35 |
| v2e6_g5 (44) | (c) | 15 | 15 | 14 |

- Classe identique en (b) et en borne haute : 69 réponses v2e5 sur 85, 194 v2e6 sur 211.
- Banc apparié G5 : même classe (b) sur 32 tours sur 44. Les 12 écarts viennent surtout des secours de v2e6 (8 contre
  3 en v2e5) : un secours est rendu en texte.

### 4.3 Les trous, comptés (v2e5 ; v2e6 entre parenthèses)

| trou | v2e5 | v2e6 | remarque |
|---|---|---|---|
| formation unique, (c) = 1 | 7 | 18 | une fiche |
| formations « en passant » (au moins 1) | 5 | 25 | change la classe : 3 (12) |
| Parcoursup et MonMaster mêlés | 1 | 1 | **non reproduit** : 20 dans l'ordre ; 1 avec (a), (c) et le champ `sources` des réponses. Critère de Jarvis à demander |
| très longue liste, (c) ≥ 20 | 0 | 2 | E02 27 et G6-SAN-06 23 |
| absence affirmée (lexique `vf.absences` de la prod) | 8 | 14 | le lexique attrape aussi « aucun taux publié » (E23) : à resserrer si on s'en sert pour ouvrir « Vérifié » |
| tableau markdown écrit par le modèle | 16 | 22 | le prompt v3 n'a **aucune** consigne de tableau (grep `tableau` sur `prompt_conseiller_v3.txt` : 0) |
| secours | 3 | 14 | rendu sans bloc ou avec les fiches lues |

### 4.4 Les 30 tours réels R3

- **7 perdus** : le texte d'une réponse n'est jamais journalisé (contrat d'interface, section 6), les journaux Vercel
  Hobby ne le portent pas, et l'historique du front vit dans le navigateur de l'élève.
- **23 classés** sur la transcription de la recette de Matteo (vault, `OrientAI-Transcription-23-reponses-2026-10-01.md`,
  lecture seule), par les noms distincts des puces de formation :
  - texte seul 11 (Q4, Q5, Q7, Q10 à Q15, Q19, Q23) ;
  - liste 8 (Q1, Q2, Q3, Q8, Q16, Q18, Q21, Q22) ;
  - tableau 4 (Q6, Q9, Q17, Q20).
- **Limite** : une puce porte seulement le nom et la ville, donc des homonymes ne font qu'une. Q21 (13 PASS de Paris, dont 11 du même
  nom) sort en liste à 1 nom au lieu d'un tableau, et Q22 sort à 4 noms. La base compte 475 formations sur 3 945 qui
  ont un homonyme exact (intitulé, établissement, commune, apprentissage). Le champ `specialite` en départage 416 ; il
  en reste 59.
- Q10 (absence fausse) sort en texte seul parce que la réponse n'a cité aucune formation. Le bloc ne corrige pas une
  recherche ratée.

### 4.5 Réponses non classables ou mal classées

64 réponses v2e5 sur 86 ont au moins une raison, listée dans `regle_forme.json` (`a_revoir`). Les raisons, sur les 86
réponses v2e5 :

- 56 réponses ont au moins un chiffre à plusieurs porteurs dont aucun n'est nommé dans la ligne (16 changent de
  classe) ;
- 20 changent de classe entre (a) et (b) ;
- 8 ont un tableau markdown pour moins de 6 formations ;
- 8 affirment une absence ;
- 3 ont des formations en passant qui changent la classe ;
- 3 sont des secours ;
- 1 est un court-circuit ;
- 1 mêle Parcoursup et MonMaster.

### 4.6 Précision de la correspondance de noms (contrôle manuel)

- 1er tirage, 25 couples (formation en passant, ligne) avec « un mot distinctif sur N + commune ou mot
  d'établissement » : **3 à 6 justes**. Erreurs : même ville et même spécialité mais autre établissement, phrases
  génériques (« les études d'infirmier durent 3 ans en IFSI »).
- Corrigé : un mot propre à l'établissement hors noms de communes, au moins 60 % des mots distinctifs, et la mention
  de l'apprentissage doit concorder.
- 2e et 3e tirages (30 couples, puis 9 en v2e5) : environ 16 justes sur 30, puis 6 à 7 sur 9. Restent faux les « IFSI
  autour de Toulouse » (ensemble, pas une formation).
- Désambiguïsation des chiffres par le nom : **52 sur 403** en v2e5. Les échecs sont structurels :
  - lignes de tableau sans type (« Physique, chimie | 54 % ») ;
  - homonymes exacts dans la base (deux « Portail Mathématiques et applications » à Rennes) ;
  - type écrit sur la puce parente (« CFA Saint Félix … : 16 places » sous « BTS SIO ») ;
  - même valeur partagée par des formations sans rapport.

  Conclusion : le texte seul ne suffit pas à dire quelles formations la réponse cite. Voir 6.
- Cas F-R08 (relevé par Jarvis) : la réponse nomme 16 formations, (b) en garde 10. Les 6 perdues sont toutes nommées
  dans des lignes de tableau dont le type est dans l'en-tête (« | Mathématiques | 40 | 26 % | » sous un en-tête PASS).
  Ici, la borne haute (16) tombe juste. Lire l'en-tête du tableau rattraperait ce cas, mais ce serait une heuristique
  de plus, non mesurée.

## 5. Page de rendu et vérification

`docs/forme/rendu/rendu-forme.html` est la page à publier : sans squelette, l'outil d'artifact l'ajoute.
`apercu.html` est la même page dans un squelette, pour l'ouvrir en local. La page montre 12 réponses réelles, une par
cas ou plus :
- texte seul : F-QSAN-18, L12 ;
- liste : F-R16, F-NINF-07, F-R09 ;
- tableau : G5-08, F-R08 ;
- fiche : F-HSAN-21 ;
- tableau écrit par le modèle : F-HSAN-02 ;
- Parcoursup et MonMaster mêlés : V-INF-01 ;
- très longue liste : E02 (v2e6) ;
- absence affirmée : G5-09.

S'y ajoutent l'animation A sur les étapes de F-R10, et les étapes de deux traces.

- **Rien d'inventé** : `controle_page.py` vérifie 224 chiffres et 84 liens contre la base, 0 écart.
  - Falsification : avec `FORME_SABOTAGE=chiffre_invente`, 224 écarts et exit 1.
  - Une page sans chiffre contrôlé rougit aussi.
- **verify-kit v2** :
  - gate statique : `node --check` du script de la page et de la vérif ; `py_compile` des 3 scripts. Pas de ruff
    dans le venv du dépôt, rien installé.
  - harness `docs/forme/verify/rendu.verif.mjs` : vert en ordinateur clair et en téléphone sombre, 0 erreur console.
    Il couvre le tri croissant et décroissant, « voir plus », l'ouverture d'office de « Vérifié » sur les absences et
    seulement là, les liens, l'absence de défilement horizontal et le fond de thème.
  - régression visuelle : 12 baselines dans `docs/forme/verify/__baselines__/`, rejouées vertes.
  - Piège rencontré : `--update-snapshots` n'a pas réécrit une baseline dont seul le texte des étapes avait changé
    (sous le seuil de 1 %). Les baselines ont été supprimées puis régénérées.

## 6. Estimation du lot 1 et ce qui touche au prompt

Deux voies pour savoir quelles formations afficher. Matteo choisit (Jarvis, 01/10 : « retraits seulement » était la
contrainte de cette phase, pas une règle de Matteo ; un mécanisme structurel passe par un re-banc et par son go).

| | Voie A : le code déduit | Voie B : le modèle désigne |
|---|---|---|
| mécanisme | (b) ou (c), depuis la trace et le texte | marqueur d'id dans le texte, ou outil `montrer_formations(ids)` |
| prompt et `src/v2` | intacts (tout dans `src/api/v2.py` et le front) | ajout au prompt ou au catalogue : `src_v2_sha` et le sha du prompt changent |
| justesse mesurée | classe stable 69/85 ; chiffres ambigus départagés 52/403 | **non mesurée** : obéissance du modèle et effet sur les réponses à mesurer au banc |
| re-banc | aucun ; fumée de prod plafonnée, comme au lot 2 (0,70 USD) | G5 (45 tours) + gate F (32) + palier 0 : environ 5,4 USD d'après les postes de l'étape 5 (2,71 + 2,22 + 0,48), sans juge ; supposé transposable |
| latence | inchangée | un outil de plus : un aller-retour modèle de plus par tour (supposé, non mesuré) |

Travail, en jours d'agent (estimation, pas une mesure) :

| poste | voie A | voie B |
|---|---|---|
| contrat v1.1 + vecteurs + levier par garantie | 1 | 1 |
| back : trames `formations` et `verification`, sources corrigées, tests | 2 | 2 + 0,5 (marqueur ou outil, retrait du marqueur du texte) |
| front : animation A + repli, liste, fiche, tableau triable, groupement, deux plateformes, stockage | 3 | 3 |
| vérif (verify-kit, recette téléphone) | 0,5 | 0,5 |
| banc et rapport | 0 | 1 |
| **total** | **6,5** | **8** |

Prompt :
- Voie A : **aucun** changement.
- Pas de consigne de tableau à retirer : elle n'existe pas. Les 16 tableaux sur 85 sont spontanés.
- Retrait candidat, seulement en voie B : la ligne 58 du prompt v3, « Quand tu cites une formation, donne son
  intitulé, son établissement et sa ville », devient redondante si le code affiche le nom officiel. Tout octet changé
  impose un re-banc (`prompt_fichier_sha`).
- À trancher dans les deux voies : faut-il masquer le tableau markdown du modèle quand le bloc du code est affiché ?
  Le texte peut y renvoyer (« voici le tableau »). La page le montre masqué, avec le texte d'origine conservé.

## 7. Non établi (supposé)

- Le coût du re-banc de la voie B : postes de l'étape 5 transposés, pas mesuré.
- L'effet d'un outil `montrer_formations` sur la latence et sur la qualité des réponses.
- Le confort de l'animation A au-delà de 30 s : jugé sur maquette, pas sur un élève.
- La précision de la correspondance de noms au-delà des 64 couples contrôlés à la main.
- Le critère qui donnait 20 réponses Parcoursup et MonMaster mêlées.
