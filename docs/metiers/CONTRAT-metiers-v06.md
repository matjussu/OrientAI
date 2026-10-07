# Contrat Métiers v0.6 : des faits garantis par la donnée, des sources citées par lien

**Version 0.6 (06/10/2026, soir).** Ordre 2026-10-06-2027 (Jarvis), décision de Matteo 11638 et 11641 : on ne rajoute
pas de couche de contrainte, on prend le problème à la source. Écrit et commité AVANT tout code. Il remplace, pour la
partie métiers, les sections 6.3, 6.5, 9, 14.1 et 17 de `CONTRAT-metiers.md` (v0.5) ; le reste de ce contrat (schéma,
jointures, sources, étapes, couverture, décideur) reste en vigueur sauf mention contraire ci-dessous.

Lectures intégrales avant conception (audit du 06/10, `~/projets/_orientai-ref/metiers/audit-2026-10-06/`) :
`H-inventaire-restrictions.md` (inventaire et mesure de chaque restriction, désigné « H » ci-dessous),
`G-recherche-sources.md` (« G »), `F-banc-final.md` (« F »). Code lu : `src/v2/metiers.py`, `src/v2/pipeline.py`,
`src/v2/verificateur.py` (C1, chiffres, C5), `src/v2/outils.py`, `src/v2/prompt.py`, `src/api/forme.py`.

## 0. Cadre

### 0.1 Le diagnostic, en quatre mesures

1. **Le modèle ne connaît pas nos règles.** Le prompt de prod (`docs/cerveau/forme/prompt_conseiller_v4.txt`, sha256
   relu ce soir : `380505e5c9ff`) contient 0 fois « métier » ; témoin, même commande `grep -o -i | wc -l` : 18 fois
   « formation ». Le modèle découvre les règles après coup, par une consigne de réécriture, et chaque faux positif a
   engendré une règle de plus : R2 seule mobilise 11 mécanismes (H, section 3, total).
2. **Les contrôles de formulation n'ont corrigé aucune erreur de fait.** Banc final (36 tours) : 0 réécriture sur 14
   déclenchée par une vraie erreur de fait ; 14 des 16 phrases retirées étaient justes ; réécritures environ 35 % du
   coût facturé (0,39 USD sur 1,13, estimation par la part des jetons, H 4.3, limite 2) ; 18 affirmations fausses de fait
   dans les réponses finales, dont 5 créées par les restrictions elles-mêmes, et 0 sur 18 vue par un contrôle (H 7.2).
3. **Les règles de mots sont plus strictes que la source.** L'export Onisep du 15/09/2026 emploie « débouché » 264 fois,
   dont « Le CAP débouche sur un poste d'ouvrier spécialisé » dans `acces_metier` (G 4.1, comptage sur le XML). Sur 9
   formes interdites relues contre les sorties d'outil, 1 seule rend l'information fausse pour un lycéen : « ce diplôme
   suffit » (H 5.2). La seule vraie erreur de sens est de faire passer le minimum requis par l'Onisep pour le devenir
   observé des diplômés.
4. **Le patron qui marche est la citation par identifiant.** Les fournisseurs qui font de l'attribution à grande échelle
   font citer la source par identifiant ; le code rend le libellé et le lien ; la vérification porte sur l'identifiant
   (G 1.1 à 1.5). OrientAI le fait déjà pour les procédures (`[[id]]`, contrôle C1, `verificateur.py:335` et `:414`, rendu
   `rendre_citations`, `:474`), avec GLM 5.3 en prod.

### 0.2 Ce qui change, en une phrase

L'outil `metiers` rend des **enregistrements** (un par lien ou par fait, chacun avec un identifiant stable, une relation
fixe, une source et une URL) ; le prompt dit au modèle **ce que sont ces données et pourquoi** ; le modèle cite
`[[id]]` ; **le code** rend la source, la relation et le lien cliquable ; le vérificateur ne garde que des contrôles de
**fait**, vérifiables par l'identifiant ou par la donnée.

### 0.3 Ce qui ne change pas

- **Base inchangée : `c44cb994d85e`.** Mesure de ce soir sur la copie persistante
  (`base_prod_c44cb994d85e.sqlite`, ouverte en `mode=ro`) : tout ce que les enregistrements demandent est déjà dans les
  vues relues (URL Onisep par métier dans `metier_lu.url_onisep` ; URL de chaque source dans `source.url` ; clé
  primaire `(de, vers, nature)` de chaque lien ; identité d'un fait par `(portee, indicateur, origine)`, 98 faits, 98
  triplets distincts). URL des 3 pages devenirenseignant.gouv.fr et de l'article Légifrance : lues dans
  `data/reference/metiers/sources/releves.json` (versionné, relu ce soir : URL canoniques, égales au `link
  rel="canonical"` de chaque page HTML enregistrée), jamais tapées.
- **Prod inchangée** : v2h, code `1bcaad534375`, jusqu'au go de Matteo (procédure F4). La v0.6 est une version neuve,
  **v2i**, déclarée à côté de v2h dans le lanceur ; v2h reste rejouable à l'identique.
- Aucun appel payant sans le go de Jarvis, estimation pingée avant.

## 1. Ce que le modèle sait avant d'écrire

### 1.1 Section métiers du prompt (texte complet proposé)

Le prompt v4 est figé par son sha (`src/v2/prompt.py`, `VALIDES`) et validé mot pour mot par Matteo (11080). La v0.6
crée un **prompt v5 = le v4 à l'octet, plus la section ci-dessous**, insérée après la section « Quand tu ne trouves pas »
(à relire et valider mot pour mot par Matteo ; son sha est figé après validation, comme le v4). Conséquences tenues par
le lot : `CHEMINS` et `VALIDES` de `prompt.py`, ligne `COPY` du `Dockerfile`, ligne `!chemin` du `.dockerignore`,
`tests/api/test_image_prompts.py` (incident du 01/10, 9 min 18 s, CLAUDE.md du dépôt, section 4).

```
Métiers
- Pour toute question sur un métier (comment y accéder, quel diplôme il demande) ou sur les métiers qu'ouvre un diplôme, appelle metiers, même si le métier te semble hors de ta base : l'outil dit lui-même ce qui est relié et ce qui ne l'est pas. Tu ne nommes un métier que s'il figure dans un résultat de metiers de cette conversation.
- Ce que metiers rend, ce sont les conditions d'accès à un métier, pas le devenir des diplômés. Chaque fait porte sa relation :
  - « formation minimale » : la formation que l'Onisep indique comme le minimum pour exercer le métier. Elle est nécessaire, pas forcément suffisante : la fiche demande parfois en plus une expérience, un concours ou une spécialisation ;
  - « étape » : un concours ou une formation qu'un texte officiel place sur le chemin du métier, dans l'ordre où l'outil les donne ;
  - « compatible » : la licence est l'une de celles que le ministère juge compatibles avec ce master ; elle permet d'y candidater, elle ne garantit pas l'admission ;
  - le niveau d'accès et la voie d'accès sont ceux de la fiche Onisep du métier.
- Ta base ne dit pas ce que font les diplômés d'une formation, métier par métier. Tu peux écrire qu'un diplôme mène à un métier ou y donne accès, au sens de ce chemin. Ce que tu ne peux pas écrire, faute de donnée : qu'un diplôme suffit pour exercer, que les diplômés deviennent tel métier, ou une part de diplômés qui l'exercent.
- Termine chaque phrase qui donne un fait rendu par metiers par l'identifiant de ce fait entre doubles crochets, tel que l'outil l'écrit, par exemple [[m-3f2a91c0]]. L'élève verra à la place la source et un lien vers la page officielle : inutile d'écrire « selon l'Onisep ». Ne cite que des identifiants rendus par l'outil.
- Nomme les diplômes, les concours et les métiers comme l'outil les nomme : un nom approché peut désigner une formation qui n'existe pas.
- Quand l'outil dit qu'une liste est limitée à ta base, ou qu'une seule voie d'un métier est reliée, dis-le avec la liste ou la voie : sans cette précision, l'élève croit qu'il n'y a rien d'autre.
- Les seuls montants en euros que rend metiers sont la rémunération d'une formation (par exemple le master M2E). Cite-les avec leur identifiant, comme une rémunération pendant la formation, jamais comme le salaire du métier : tu n'as aucun chiffre de salaire de métier.
```

Pourquoi cette forme (règle par règle) :

| Règle | Défaut qu'elle traite à la source | Mesure |
|---|---|---|
| Appeler metiers pour tout métier | Q9 : `metiers` jamais appelé en 3 passes | F, Q9.1 des 3 passes ; décideur, Q9 propre rouge x3 |
| Conditions d'accès, pas devenir, et pourquoi | la seule vraie erreur de sens (minimum présenté comme devenir) | H 5.2 ; G 4.1 |
| « mène à » permis, 3 formes interdites dites avec leur raison | 2 réécritures et 1 retrait juste causés par « mène à » et « débouché » ; « suffit » créé par une réécriture | H 6.1, 7.1 (P1 Q1.1, P2 Q10.1, P3 Q8.1) |
| Citer `[[id]]`, inutile d'écrire la source | 23 vérifications d'attribution, 17 ajouts de source et 15 de sens par le code, 7 orphelins dont 3 faux | H 4.1, lignes V7, V8, A6, A7 |
| Nommer comme l'outil nomme | « MEEF Professorat du second degré » (mention inexistante) | F, P1 Q1.1 (b) |
| Dire la limite d'une liste ou d'une voie | liste limitée dite complète (3 tours), voie physique-chimie perdue 2 fois sur 3 | F 3.1, M1 et M3 ; H 4.4 dernière ligne |
| Rémunération du M2E citée, pas un salaire | montants justes du M2E perdus dans les 3 Q4 | H 6.4 ; F, Q4.1 des 3 passes |

Ce sont des règles générales, sur la nature des données ; aucune ne nomme un cas du banc. Formulation positive avec la
raison, sans langage d'alarme : recommandation de la documentation Anthropic (G 3.1), écrite pour Claude et transposée
à GLM par prudence (**non mesuré sur GLM** ; la mesure sera le banc).

### 1.2 Description de l'outil `metiers` (texte complet proposé)

> Conditions d'accès aux métiers, lues dans des données officielles (Onisep, ministères) : d'un diplôme vers les
> métiers dont il est la formation minimale requise selon l'Onisep (pour une licence, aussi par les masters
> compatibles), ou d'un métier vers ses formations minimales, ses étapes (concours, master M2E, doctorat) et son niveau
> d'accès. Chaque fait porte un identifiant à citer entre doubles crochets. Ce n'est pas un relevé du devenir des
> diplômés. Donne UNE entrée : l'identifiant d'une fiche, OU une mention avec son niveau (« master Actuariat »), OU un
> métier (« actuaire »).

Les paramètres (`id`, `mention`, `metier`) ne changent pas.

## 2. Sortie de l'outil : un enregistrement par lien ou par fait

### 2.1 Identifiants

Un identifiant est **dérivé de la clé de la donnée**, donc stable d'une construction de la base à l'autre tant que la
donnée ne change pas : préfixe de relation, tiret, 8 premiers caractères hexadécimaux du sha256 de la clé.

| Préfixe | Enregistrement | Clé hachée | Nombre sur `c44cb994d85e` |
|---|---|---|---|
| `m-` | lien diplôme ou étape vers métier (`metier_lu`) | `de|vers|accessible_avec` | 82 |
| `e-` | étape (`etape_lue`, nature `poursuite_possible`) | `de|vers|poursuite_possible` | 24 |
| `c-` | compatibilité licence vers master (`lien_lu`, `compatible_reglementaire`) | `de|vers|compatible_reglementaire` | 768 |
| `f-` | fait d'un métier ou d'une étape (`fait_metier_lu`) | `portee|indicateur|origine` | 98 |

Mesure de ce soir (script en ligne, base en `mode=ro`) : 972 clés, 972 distinctes ; 972 identifiants à 8 caractères,
972 distincts (et déjà 972 à 6). Une collision n'est donc pas possible sur cette base ; elle reste possible sur une base
future : **contrôle bloquant** au chargement de l'outil (deux clés, un même identifiant : refus de démarrer), avec son
témoin (levier `metiers_ids_collision` : identifiants tronqués à 1 caractère, le chargement doit échouer).

Les identifiants passent tels quels dans la regex de C1 (`CITATION`, `[A-Za-z0-9][A-Za-z0-9_.-]*`) et ne rencontrent pas
celle des formations (`designation._ID`, préfixes `psup:`, `psup_app:`, `mm:`), lu ce soir.

**Hypothèse non établie** : GLM recopie un identifiant haché sans faute aussi bien qu'un identifiant lisible
(`psup-voeux-01`). Mesure au prototype (section 8.2) : nombre de `[[id]]` cités, nombre invalides (C1). Si le taux
d'invalides dépasse celui des procédures au banc E6, on passe à des identifiants lisibles dérivés des noeuds, sans
changer le reste.

### 2.2 Champs d'un enregistrement (dans `meta.enregistrements`, lu par le code ; jamais montré tel quel à l'élève)

| Champ | Contenu | Exemple |
|---|---|---|
| `id` | identifiant (2.1) | `m-…` |
| `relation` | `formation_minimale` (Onisep, champ `formations_min_requise`) ; `acces_par_etape` (lien d'une étape vers le métier, extrait relu) ; `etape` ; `compatible` ; `niveau_acces` ; `voie_acces` ; `condition`, `modalite`, `duree`, `remuneration`, `transition` (faits d'étape) | `formation_minimale` |
| `diplome` | noeud, niveau, libellé du diplôme ou de l'étape de départ | `dn:master:SCIENCE DES DONNEES`, master, « Science des données » |
| `metier` | noeud et libellé Onisep du métier (si la relation en a un) | `met:MET.512`, « data scientist » |
| `niveau` | niveau d'accès de la fiche Onisep du métier | « bac + 5 » |
| `source` | `source_id`, libellé et licence de la table `source` | `onisep_ideo_fiches_metiers`, ODbL |
| `url` | fiche Onisep du métier (`url_onisep`) ; page relevée (`releves.json`) ; texte officiel (`source.url`) | |
| `texte` | extrait officiel quand la relation en porte un (voie d'accès, condition, extrait relu du lien) | |
| `liste_limitee` | vrai pour les formations minimales d'un métier rendues par le sens métier vers diplômes : ma base ne relie que le fil des maths | vrai |
| `voie_reliee` | disciplines de la voie reliée, quand le métier en porte d'autres (MET.85 : mathématiques ; physique-chimie non reliée) | `["mathematiques"]` |
| `valeurs` | montants structurés lus dans le texte du fait (`remuneration` du M2E) | `[{valeur: 1400, unite: eur}, {valeur: 1800, unite: eur}]` |

Les montants sont extraits du texte du fait par `src/eval/battery/numbers.py`, le même extracteur que le contrôle des
chiffres, et versés dans `Resultat.valeurs` (avec `id` = l'identifiant du fait, `cle` = `etape_remuneration`,
`source_id`) : le contrôle des chiffres les voit adossés **par construction** (H 6.4 : `metiers` ne rendait aucune valeur
structurée, `outils.py:640`, d'où les montants retirés des 3 Q4 et la règle V6).

### 2.3 Texte rendu au modèle

Une ligne par enregistrement, l'identifiant en tête, la relation dite en mots fixes ; les blocs par source de la v0.5
sont gardés (G1). Exemple de forme pour `metiers(metier="data scientist")` (identifiants fictifs, valeurs à relire sur la
sortie réelle au prototype) :

```
Métier : data scientist. [[f-…]] niveau d'accès (fiche Onisep) : bac + 5.
Formations minimales (Onisep), parmi les mentions de ma base ; liste limitée, la fiche en cite d'autres :
- [[m-…]] master « Science des données » (N formations de cette mention dans ma base)
- [[m-…]] master « Mathématiques appliquées, statistique » (…)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- [[c-…]] licence « … » vers master « Science des données »
[[f-…]] voie d'accès (texte de la fiche Onisep) : « … »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
```

Disparaissent du texte (section 5) : `PRECISION_SENS` répétée à chaque bloc, `LIBELLE_METIERS`, `BLOC_ONISEP`,
`BLOC_VOIE` (« ce n'est pas une liste de formations minimales »), « Étape possible (selon X) », les lignes « Source des
métiers cités » et « Source des étapes vers X » (la source est un champ, rendue par le code, section 3).

Restent (classe a, H 5.1) : les refus explicites (formation non reliée, nom porté par plusieurs fiches, nom non exact
avec propositions, `RAPPELER`) ; la ligne sans salaire ; la mise en garde du concours (contrat 5.2) ; le public de la
transition bac+5 et « d'après ton niveau » ; la voie non reliée ; la limite de liste ; le niveau d'accès sur chaque
ligne de métier ; la table des noms et ses formes exclues.

### 2.4 Compatibilités : un enregistrement par couple, une ligne par master

768 couples `c-` dans la base. Le texte rendu les groupe par master (une ligne : le master, puis ses licences, chacune
avec son identifiant), comme la v0.5 groupait déjà ; la taille de la sortie est mesurée au prototype contre la v0.5
(data scientist : 4 328 caractères, H 4.4) et dite dans le rapport. Si elle grossit de plus de 20 %, les licences
compatibles d'un master sont rendues en un enregistrement de groupe (`c-` haché sur `compatible|<master>`), et le
contrôle F3 lit les licences du groupe.

## 3. Citation et rendu par le code

### 3.1 Mécanique

La même que pour les procédures (`rendre_citations`, E6-4 = a, Matteo 10878), étendue aux enregistrements métiers :

1. le modèle termine une phrase par `[[id]]` ;
2. C1 vérifie que l'identifiant a été rendu dans la conversation (section 4, F1) ;
3. au rendu final, chaque groupe de marqueurs devient, une fois par phrase, la source et la relation entre parenthèses ;
4. une liste « Sources » est ajoutée en fin de réponse, une ligne par page ou fiche citée, avec son lien ;
5. le front reçoit les mêmes entrées dans `sources` (`src/api/forme.py`, fonction `sources`) : `nom`, `titre`,
   `provenance` (URL). Le composant `TextesOfficiels` du front rend déjà les entrées `source: "procedure"` avec leur
   lien (`OrientAI_Platform/src/components/chat/forme/TextesOfficiels.tsx:28`, lu ce soir). **Supposé** : les reprendre
   sous ce type suffit, sans lot front. Témoin au prototype : la trame `sources` d'un tour cité, et l'affichage local.

### 3.2 Libellés rendus (à relire par Matteo, comme les libellés du contrat 9)

**Remplacé par le rendu léger, décision de Matteo du 06/10 (vocal 11659, relayé par Jarvis), après l'exemple du
prototype** : « on impose encore trop, c'est indigeste ». Les `[[id]]` restent dans la sortie du modèle et F1 les
vérifie ; le code les **efface** de la prose, sans aucune parenthèse pour les métiers. La source se lit dans un seul
bloc « Sources » : une ligne par source (« Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL) » ;
pour les autres, le libellé de la source dans la base), sans lien ; les liens fiche par fiche passent dans la trame
`sources` du front. La limite de liste est **une phrase après la liste** (« Cette liste se limite aux formations de ma
base ; la fiche Onisep en cite d'autres. »), omise si la réponse la dit déjà ; la voie reliée est une phrase seulement
si une autre discipline du métier est en jeu dans la question ou la réponse. Les parenthèses des sections de procédure
(E6-4, Matteo 10878) restent (confirmé par Jarvis le 06/10). Rien n'est ajouté au prompt. Témoins :
`tests/test_metiers_v06_prototype.py` (rendu léger). Le tableau ci-dessous est l'état validé en 11645, remplacé.

| Relation citée | Entre parenthèses, dans la phrase | Ligne de la liste « Sources » |
|---|---|---|
| `formation_minimale` | (Onisep, formation minimale requise) | Onisep : fiche métier « {métier} », {url} (export Idéo du 15/09/2026, licence ODbL) |
| idem, `liste_limitee` | (Onisep, formation minimale requise ; la fiche cite aussi d'autres formations) | idem |
| `niveau_acces`, `voie_acces` | (Onisep, fiche du métier) | idem |
| `acces_par_etape` avec `voie_reliee` | ({organisme} ; seule la voie {des mathématiques} est reliée, pas celle {de la physique-chimie}) | {organisme} : « {titre de la page} », {url} (relevé le {date}) |
| `etape` et faits d'étape | ({organisme}) | idem |
| `compatible` | (MESR, licences compatibles avec ce master) | MESR : arrêté du 29/06/2026, annexe des compatibilités, {url} |

La limite de liste et la voie reliée sont donc **écrites par le code** dès que le modèle cite l'enregistrement : elles
ne dépendent plus de ce que le modèle recopie (F, M1 et M3 : perdues 2 fois sur 3 et 3 fois). Garantie structurelle,
témoin : rendu d'une phrase qui cite un enregistrement `liste_limitee` sans la limite dans la prose, la limite doit
apparaître ; levier `rendu_sans_limite` (le rendu n'ajoute ni limite ni voie) : le témoin doit rougir.

### 3.3 Attribution (licence ODbL)

Le contrat 4.2 demande l'attribution de l'Onisep (statut « supposé ») ; une ligne suffit. Elle est portée par la liste
« Sources » dès qu'un enregistrement Onisep est cité. Si la réponse nomme un métier rendu sans en citer aucun, le code
ajoute la ligne Onisep à la liste « Sources » (une ligne de liste, jamais une phrase dans la prose ; levier
`source_onisep_absente`). **Plus aucune règle sur « selon l'Onisep » dans la prose**, ni contrôle d'attribution phrase par
phrase.

## 4. Le vérificateur gardé : des faits, vérifiés par l'identifiant ou par la donnée

### 4.1 Règle d'activation (écrite avant)

Un contrôle relève toujours (trace). Il **déclenche une réécriture** seulement si sa précision, mesurée sur les relevés
du banc final et du 05/10 rejoués hors ligne (section 8.1) et lus un par un contre les sorties d'outil, est d'au moins
90 % ; il **fait retirer la phrase** restée fautive seulement si elle est d'au moins 95 %. En dessous : trace seule, et
le défaut se traite par l'outil ou le prompt. Précédents : C2 passé en publication seule sur précision 0/9 (CONTRAT-etape6
6 ter.9) ; absence retirée seulement à 95 % (D5, Matteo 10808, `pipeline.py:RETIRER_ABSENCE`). Raison mesurée : un
contrôle imprécis coûte plus qu'il ne protège (H 7.3 : 14 phrases justes retirées, 0 erreur corrigée).

### 4.2 Les contrôles

| ID | Fait contrôlé | Définition | Témoin positif (doit relever) | Témoin négatif (ne doit pas relever) | Levier |
|---|---|---|---|---|---|
| F1 | identifiant cité valide | chaque `[[id]]` est une section de procédure OU un enregistrement métier rendu dans la conversation (C1 étendu) | `[[m-00000000]]` jamais rendu | un identifiant rendu au tour précédent | `citation_laisse_passer` (existant) |
| F2 | métier nommé adossé | un métier du lexique (table des noms, inchangée) nommé dans la réponse est un métier d'un enregistrement rendu, **ou** un nom qu'un outil, quel qu'il soit, a lui-même écrit dans un résultat de la conversation (propositions, candidats, texte d'une voie d'accès rendue ; aligné sur le code le 07/10 : restreint à `metiers`, aucun relevé ne change sur les trois corpus, `mesures/rejeu_banc_0710.md` section 5) | « géomètre » jamais rendu | « data analyst » cité dans le texte Onisep de data scientist (P3 Q5) ; noms listés par `metiers(metier="ingénieur")` (P1 et P2 Q8) | `metier_laisse_passer` (existant) ; `metiers_rendu_etroit` (neuf : la définition v0.5 ; les 27 relevés à tort de H 4.1 doivent revenir) |
| F3 | couple diplôme-métier | (a) une phrase qui cite des enregistrements et nomme un métier du lexique : ce métier est celui d'un enregistrement cité, et un diplôme du lexique nommé dans la phrase est le diplôme de l'un d'eux (ou une licence compatible d'un master cité) ; (b) une phrase sans citation qui nomme un diplôme et un métier : le couple est dans un enregistrement rendu (direct, par compatibilité, ou par étape). Le niveau d'un diplôme n'est plus hérité d'une intro de liste avant « : » (cause supposée des 4 relevés de P3 Q5, H 4.1, V10, à vérifier au rejeu) | P3 Q5.1 phrase 2 (« Mathématiques » après MIASHS) ; « master Mathématiques : data scientist [[m- du master MAS]] » | P2 Q5.1 (les 5 masters Onisep de MET.512, juste) | `couple_laisse_passer` (existant) |
| F4 | niveau | un « bac+N » dit pour un métier est le niveau de son enregistrement ; il se rattache au dernier métier nommé avant lui dans la phrase (à défaut au premier après), pas à tous (rejeu 8.1 : « le plus proche en mots » laissait P3 Q5.1 relevé à tort) | « data scientist, accessible à bac + 3 » | P3 Q5.1 phrase 1 (bac + 5 de data scientist, data analyst plus loin) | `couple_laisse_passer` (existant) |
| F5 | chiffres | contrôle des chiffres inchangé (étape 3) ; les montants des faits `remuneration` sont des valeurs rendues (2.2) | « environ 1 600 € » | « environ 1 400 € nets par mois en M1 » (P1 à P3 Q4) | `verificateur_laisse_passer` (existant) ; `metiers_sans_valeurs` (neuf : l'outil ne rend plus de valeurs, les 3 Q4 doivent revenir non adossées) |
| F6 | sens, 3 formes | dans une réponse qui nomme un métier : « suffit / suffisant(e) » dit d'un diplôme ou d'une formation (dont « ce diplôme suffit », que la v0.5 ne voyait pas, H 5.2) ; « les diplômés (de X) deviennent » ; « N % des diplômés » dans la phrase d'un métier. Négation lue par proposition (mécanisme v0.5 gardé) | P1 Q1.1 finale (« ce diplôme suffit ») | « formation minimale ne veut pas dire formation suffisante » (passe 1 du matin) ; « le doctorat mène au métier d'enseignant-chercheur » (permis) | `r2_laisse_passer` (neuf) |
| F7 | voie et discipline | une phrase qui nomme un métier à `voie_reliee` et une autre discipline (son libellé compris), avec l'étape qui porte la discipline de la voie (concours, section), sans dire la limite dans la phrase ou la suivante (généralise V12, lu sur le champ et non sur un nom ; rejeu 8.1 : 5 vrais sur 5, la v0.5 n'en voyait aucun) | P2 et P3 Q1.1 (« maths ou de physique-chimie » avec le CAPES section maths) | la même phrase avec « seule la voie des mathématiques est reliée » | `voie_toutes_disciplines` (existant) |
| C4 | suite nommée | inchangé depuis la v0.5 (G2 : un master rendu par `metiers` est adossé) | contrat 14 | contrat 14 | `suite_laisse_passer`, `c4_ignore_metiers` (existants) |
| F8 | temps de l'élève | V14 inchangé (transition bac+5 sans dates ni public ; M2E avant le CAPES ; M2E et MonMaster) ; **trace seule** après le rejeu 8.1 (3 vrais sur 4, sous 90 %) | contrat 14, M7 | 3 Q4 justes du banc final | `temps_eleve_ignore` (existant) |

Mis en **trace seule** dès maintenant, par leur précision mesurée :
- F3 (a), le couple lu par l'identifiant cité (`F3_cite`) : 0 relevé juste sur 5 sur les sorties v2i réelles du 06/10
  (prototype Q5 x2 : un diplôme nommé en contexte, une négation juste) ; F3 (b) reste en réécriture ;
- V5 `fausses_absences` : 1 relevé au banc final, à tort (P2 Q10.2, l'outil disait exactement « pas encore relié »,
  H 4.1) ;
- mention inconnue (candidat neuf, pour « MEEF Professorat du second degré ») : une tête de puce en gras, dans un bloc
  qui parle de masters, qui n'est aucune mention de la base. Relevé tracé ; activé selon 4.1 si sa précision le
  permet (section 6.2).

La garantie publiée `garantie_metiers` devient : aucun relevé F1 à F8 actif ne reste dans la réponse finale (H 4.1,
A10 : l'ancienne était vraie 36 fois sur 36 pour 13 réponses fausses ; la nouvelle ne prétend pas couvrir ce qu'aucun
contrôle ne voit, le rapport le dira).

### 4.3 Ce que ces contrôles ne voient pas (limite écrite)

Une paraphrase fausse sans nom de métier ni de diplôme du lexique (« Cybersécurité : sécurité informatique », P1 Q1.1 :
« sécurité informatique » n'est le nom d'aucune fiche) ; un commentaire faux autour d'une citation juste (G 1.1, « ne
garantit pas »). Ils se mesurent par la notation (section 8.4), et se corrigent par l'outil ou le prompt, pas par une
règle de mots de plus.

## 5. Ce qu'on retire, avec la mesure qui le justifie

| Retiré | Ce que c'était | Mesure (H) |
|---|---|---|
| R2 vocabulaire : `r2_v05` (« débouché » partout, « mène à / vers » dans la phrase d'un métier, « mène à ce métier »), `_MENE`, `_MENE_METIER`, `_marque_affirmative` des « débouchés » niés | règle de mots | V3+V4 : 6 relevés, 0 fait faux ; 4 justes en substance, 2 hors du sens de R2 (H 4.1) ; 1 forme sur 9 fausse pour un lycéen (« suffit », gardée en F6) (H 5.2) ; l'Onisep écrit « débouche sur » (G 4.1) |
| Table de substitutions R2 (T1, T2) et l'ajout A8 | réécriture par le code de « débouchés » | 2 substitutions, justes, mais qui n'existent que pour R2 (H 4.1, A9) |
| V7 `sans_attribution` et A6 (ajout de la ligne de source dans la prose) | attribution phrase par phrase | 23 vérifications, 17 ajouts, doublons (H 4.1) ; 47 relevés sur 47 faux avant la règle d'intro (H 4.4) ; remplacé par la liste « Sources » du code (3.3) |
| V8 `sans_sens` et A7 (phrase de sens ajoutée par le code) | phrase « formation minimale » imposée | 15 ajouts, 7 orphelins, dont 3 faux par lecture naturelle (Q8 x3, « ce diplôme » = la MPSI) (H 4.1) ; remplacé par la relation rendue (3.2) et le prompt (1.1) |
| V9 `attribution_fautive` (provenance terme par terme, « formation minimale » hors lien Onisep) | sens technique du champ Onisep | 4 relevés, 0 fait faux, 2 à tort, 2 retraits (H 4.1) ; la provenance est désormais un champ, rendu par le code |
| `PRECISION_SENS`, `LIBELLE_METIERS`, `BLOC_ONISEP`, `BLOC_VOIE`, `SUITES_PAR_SOURCE` (forme), « Étape possible (selon X) », « Accès par étapes, selon X », lignes `ATTRIBUTION` et `ATTRIBUTION_ETAPES` | phrases imposées par l'outil | O1, O2, O7, O10, O14, O6 classées (b) ou (c) (H 3.2, 5.1) ; la consigne a injecté « formation minimale » au mauvais endroit (H 2, P2 Q10.1) |
| V6 `absence_remuneration` | règle née d'un faux positif | H 6.4 : n'existe que parce que V15 ne lisait pas les montants de `metiers` ; réglé à la source (2.2) |
| V13 `exhaustivite` (regex « seul / uniquement ») | liste dite complète | 0 relevé au banc final pour 3 fautes réelles (F 3.1, M3 ; H 7.3) ; remplacé par la limite rendue par le code (3.2) |
| A4 `titres_orphelins` | retrait d'un sous-titre resté seul | 1 déclenchement, à tort (P1 Q2.1, H 4.1) ; n'existe qu'à cause des retraits (H 6.5) |
| Leviers des mécanismes retirés : `attribution_partout`, `source_generale`, `r2_partielle`, `r2_sans_substitution`, `residus_gardes` (partie A4) | | retirés avec leur mécanisme ; un levier sans mécanisme ne prouve rien |

Gardé de la chaîne des retraits : A2 (retrait après réécriture) et A3 (phrase dépendante), seulement pour les
contrôles actifs selon 4.1 ; A5 (`REPONSE_VIDE`) inchangé.

## 6. Les vraies lacunes de fait

### 6.1 Voie physique-chimie (décision de Matteo 11579)

Sa propre voie viendra au chantier sciences ; d'ici là, dire clairement que seule la voie maths est reliée. Trois
appuis, du plus sûr au moins sûr :
1. **rendu par le code** : tout enregistrement `acces_par_etape` de MET.85 porte `voie_reliee = ["mathematiques"]`, et
   sa citation affiche « seule la voie des mathématiques est reliée, pas celle de la physique-chimie » (3.2) ;
2. **contrôle F7**, sur le champ (4.2) ;
3. **prompt** : « quand une seule voie d'un métier est reliée, dis-le » (1.1).
Ce que cela ne fait pas : décrire la voie physique-chimie (chantier sciences). Mesure : les 3 Q1 du banc v0.6.

### 6.2 Mention MEEF inexistante citée (F, P1 Q1.1 (b))

Cause lue : la liste `suites` rendait « Enseignement et éducation Professorat du second degré » et « MEEF, pratique et
ingénierie de la formation », toutes deux « aucun master dans ma base » ; le modèle a fabriqué « MEEF Professorat du
second degré » et l'a placé en tête de la voie. Appuis : l'enregistrement d'étape du M2E nomme exactement la formation
(« master M2E », mention « Professeur du second degré », libellé de la page relevée) ; prompt « nomme les diplômes comme
l'outil les nomme » (1.1) ; contrôle candidat « mention inconnue », en trace seule tant que sa précision n'est pas
mesurée (4.2). **Non garanti** par construction : dit tel quel au rapport.

### 6.3 Liste limitée au fil présentée comme complète (F, M3 : P2 Q2.1, P3 Q1.2, P3 Q2.1)

`liste_limitee` est un champ de l'enregistrement ; la limite est écrite par le code dans la citation (3.2), et dite au
modèle (1.1). Garantie structurelle pour toute phrase qui cite ; une phrase qui ne cite pas ne la porte pas, et la
notation la verra.

### 6.4 Hors de ce lot (mesurés, au backlog avec leur preuve)

- « 13 masters Actuariat » (4 ont une autre mention, F 3.2) : `chercher_masters`, pas `metiers` ;
- « 25 places [...] campagne précédente (session 2025) » (F, P2 Q7.1) : période d'un chiffre, contrôle général ;
- V16 (absences générales) relève « je ne trouve aucune licence intitulée « actuariat » dans ma base », forme demandée par
  le prompt l.39 (H 4.1) : contrôle de l'étape 4, hors métiers.

## 7. Ce qu'on garde de la v0.5

- **Sortie par source** (G1) : les licences compatibles du MESR ne se lisent jamais comme des masters Onisep ; devenu
  le champ `relation` et des blocs séparés (2.3), levier `sortie_melangee` gardé.
- **Correction de C4** (G2) : un master rendu par `metiers` est une suite adossée (C4 effaçait des réponses justes :
  28 tours sur 57 au 05/10, 7 phrases justes retirées, H 4.4).
- **Compteur de couverture et registre des passerelles** (contrat 15) : `couverture.py --verifier` rejoué à chaque lot
  qui touche la base ; ce lot ne la touche pas, la garde est rejouée quand même (témoin : la base inchangée passe).
- **Décideur indépendant** (contrat 16.2) : gardé comme garde-fou mécanique ; son critère lexical (c5 : « débouché »,
  « mène à ») est retiré avec R2 et remplacé par les 3 formes de F6 ; la notation de fond passe à la section 8.4.
- **Coût facturé avec le cache** et garde du joueur (`jouer.py`, `deja_facture_usd`).
- La table des noms, ses formes exclues (M5), les refus explicites, la mise en garde du concours (M2), le public de la
  transition (M7), la voie non reliée (M1), `noter_resultat` comme seul chemin de mise à jour de l'état.

## 8. Suite du lot (après validation de ce contrat)

### 8.1 Mesure hors ligne avant tout appel (aucun coût)

**Fait le 06/10** : `docs/metiers/mesures/rejeu_v06.md` (lecture) et `rejeu_v06.json`. Banc final : 14 réécritures en
v0.5, 5 en v0.6 (dont 3 vraies fautes de voie) ; 41 phrases retirables en v0.5, 3 en v0.6, toutes fautives. Modes
fixés par la précision lue : F2 à F7 et C4 en réécriture, retrait pour F6 et F7, F3 sans retrait tant que n < 5, F8 et
les deux candidats en trace seule.


Le vérificateur v0.6 rejoué sur les **36 réponses du banc final**, les **82 réponses du 05/10** et les **1 005 réponses
historiques**, avec leurs sorties d'outil archivées quand elles existent : relevés par contrôle, réécritures qu'ils
auraient déclenchées, phrases qu'ils auraient retirées, `REPONSE_VIDE`, avant (v0.5) et après (v0.6). Précision de
chaque contrôle lue un par un sur le banc final (classement de F et de H comme référence) : elle décide de son mode
(4.1). Limite dite : ces réponses ne citent aucun enregistrement `[[m-…]]` ; F1 et F3 (a) ne s'y exercent pas.

### 8.2 Prototype et 3 tours réels

Prototype minimal (outil, rendu, C1 étendu, prompt v5 en version v2i), tests hors ligne verts, puis 3 tours : licence
maths (Q1), data scientist (Q5), prof de maths (Q4). **Estimation : 0,10 USD facturés** (banc final : 1,131 USD pour 36
tours, soit 0,031 USD par tour, F 7 ; 3 tours sans baisse supposée des réécritures : 0,094). Pingée à Jarvis avant ;
aucun appel sans son go. Livré : les 3 réponses telles que l'élève les lit (liens compris), la trace, le nombre de
citations et d'invalides, la taille des sorties d'outil.

### 8.3 Construction complète et tests

Chaque contrôle gardé avec ses témoins positif et négatif et son levier (4.2) ; les leviers neufs
(`metiers_ids_collision`, `rendu_sans_limite`, `source_onisep_absente`, `metiers_rendu_etroit`, `metiers_sans_valeurs`,
`r2_laisse_passer`) vus rougir. Témoins des sources jouées : identifiants rendus, URL lues dans `releves.json` et dans la
base, jamais tapées ; `releves.json` lu au démarrage, donc ajouté au `Dockerfile` et au `.dockerignore` et couvert par le
test d'image (CLAUDE.md du dépôt, section 4). Mesure 8.1 rejouée sur le code final.

### 8.4 Notation (écrite et commitée avant le banc)

**Témoins joués le 06/10** (`results/demo/2026-10-06-metiers-v06/notation_temoins/LECTURE.md`) : un juge seul retrouve
11, 16 puis 14 des 18 affirmations fausses selon la rubrique et le passage ; l'**union de deux juges indépendants**
(même rubrique) en retrouve **17 sur 18**, et aucune phrase juste retirée n'est notée fausse : témoin vert au seuil écrit.
Protocole du banc : deux juges par tâche (`notation_v06.py fusionner`), union des FAUSSE, relecture de chacune.

Un décideur qui **décompose chaque réponse en affirmations** et vérifie chacune contre les sorties d'outil archivées et la
base, sans lexique : JUSTE (preuve : identifiant d'enregistrement ou requête sur la base), FAUSSE (preuve contraire),
NON SOURCÉE. La décomposition est une tâche de langage : proposée en juge `claude -p` sans clé API (comme
`src/eval/juge_d.py`), **soumise au go de Matteo** (règle du dépôt : aucun juge sans go). Témoins avant le banc : sur les
36 réponses du banc final, il doit retrouver les 18 affirmations fausses de H 7.2 (seuil proposé : 17 sur 18) et classer
justes les 14 phrases justes retirées (F 5). Critères propres Q1 à Q10 réécrits sur les faits (contrat 16.2 sans le
critère lexical).

### 8.5 Banc Q1 à Q10 x 3

Sur le code candidat final, hors prod, base `c44cb994d85e`. **Estimation à pinger** : 36 tours ; 1,131 USD au banc final
dont 0,39 de réécritures (H 4.3) ; si les réécritures tombent comme le prédit H 7.1 (régime A2 : 0), environ 0,75 USD
facturés, plafond proposé 1,50 USD. En option, une passe de référence du code de prod v2h `1bcaad534375` (12 tours,
environ 0,40 USD) pour une comparaison sur le même joueur. Rapport : verdict, affirmations fausses lues, réécritures,
latence, coût, comparés à la prod v2h.

### 8.6 Règle de décision (écrite avant)

**Complétude, décision de Jarvis du 07/10 (motif : Matteo 11638 et 11659, ne pas sur-contraindre), écrite avant le
banc** : « liste dite complète » se lit en deux formes.
- **Forte**, bloquante : la réponse totalise une liste que la sortie dit limitée ou plus longue (« les formations
  minimales sont X ou Y », « seuls », « uniquement », « ce sont les »).
- **Faible**, non bloquante seule : une liste partielle sans « notamment », sans totalisation. Elle est comptée,
  rapportée et comparée à la référence prod ; elle bloque seulement si la v0.6 en produit plus que la prod sur le même
  nombre de tours.
La notation (8.4) relève les deux sous la famille « liste » ; je classe chaque relevé forte ou faible à la relecture, en
citant les mots qui totalisent.

**PRÊT** si, sur les 3 passes : 0 affirmation fausse d'une famille que ce lot traite (couple, niveau, liste dite
complète sous sa forme forte, voie physique-chimie, minimum présenté comme suffisant ou comme devenir, montant non sourcé, identifiant
invalide rendu à l'élève) lue par la notation ET par ma relecture ; au plus 1 réécriture déclenchée à tort par passe ;
0 phrase juste retirée ; au moins 9 critères propres sur 10 par passe. Une affirmation fausse de fait d'une autre
famille se liste et se compare à la prod ; elle ne bloque pas seule, sauf si la v0.6 la crée.

**Résultat du banc du 07/10** (`results/demo/2026-10-06-metiers-v06/RAPPORT-banc-v06.md`) : **NON PRÊT** au sens strict.
Complétude forte 5 fois (4 « actuaire » suivies de la limite écrite par le code, 1 vraie faute « seuls ») ; réécritures à
tort 2, 1 et 4 par passe (C4 sur la voie d'accès Onisep, F3 (b)) ; complétude faible plus fréquente qu'en prod. Aucune
faute de voie, de niveau, de sens ni de montant ; 0 phrase retirée ; 22 % de tours réécrits contre 67 % en prod ; latence
médiane 9,3 s contre 22,5 s ; 0,025 USD facturés par tour contre 0,044.

### 8.7 Livraison

Backlog du dépôt, `REPRISE.md` et ce contrat à jour dans le lot ; PR hors prod ; merge = déploiement, seulement après la
validation de Jarvis et le go de Matteo (procédure F4).

### 8.8 Correctif hors ligne du 07/10 : critères écrits avant le code

Ordre `2026-10-07-1423-claudette-orientai-metiers-v06-correctif-elargi` (Jarvis, go de Matteo 11726), après la
contre-vérification J (`~/projets/_orientai-ref/metiers/audit-2026-10-06/J-contre-verification-2026-10-07.md`). Écrit
le 07/10 avant toute ligne de code, envoyé à Jarvis avant de coder. Ma leçon du banc du 07/10 : un critère s'écrit avant
la mesure qu'il juge.

**Règle d'activation, n minimum (complète 4.1, qui ne l'écrivait pas).** Unité comptée : une phrase distincte relevée
par un contrôle dans un tour (une même phrase revue dans le brouillon suivant du même tour compte une fois). Corpus : les
relevés du rejeu 8.1 (banc final du 06/10 et bancs du 05/10) et ceux du banc du 07/10 (44 brouillons archivés : 36
premiers, 8 réécrits), rejoués avec le code final, chacun lu contre les sorties d'outil du tour et classé juste ou à
tort, phrase citée.
- réécriture : précision d'au moins 90 % **et au moins 5 relevés lus** ;
- retrait : précision d'au moins 95 % **et au moins 10 relevés lus** ;
- en dessous : trace seule, quel que soit le taux (un contrôle sans relevé, comme F4 aujourd'hui, est en trace).
Écart à dire : je fixe ces seuils en connaissant les comptes du rejeu 8.1 (F6 3 sur 3, F7 5 sur 5) ; je ne connais pas
encore le compte combiné. Le mode de chaque contrôle sort du tableau, jamais d'un ajustement après lecture.

**Critères du rejeu hors ligne (aucun appel payant, réseau coupé par `unshare -rn`).**
1. Témoin d'identité : les sorties `metiers` et `suites` rejouées avec le code de départ (25e9f408) sont identiques à
   l'archive. Avec le code final, chaque sortie qui change est listée et rattachée à un point de l'ordre (liste
   limitée, phrase de limite, voie d'accès) ; aucun écart sans cause.
2. 0 réécriture à tort par passe sur les 36 premiers brouillons. À tort : tous les relevés actifs qui l'auraient
   déclenchée sont classés à tort. Les brouillons réécrits sont rejoués aussi, à titre d'information.
3. Aucun vrai relevé perdu : chaque relevé classé juste au rejeu 8.1 ou au banc du 07/10 (dont les 5 F7, les 3 F6, les
   9 F2 vrais, le tour aux identifiants mal recopiés vu par F1) reste relevé, au moins en trace, et déclenche encore la
   réécriture si son contrôle est actif. Toute perte est dite avec sa phrase.
4. Tableau avant/après par contrôle (F1 à F8, C4, candidats) : relevés, justes, à tort, précision, n, mode.
5. P3 Q1.1 : plus de relevé F3 (b) ni de `garantie_metiers=False` publié à tort. `garantie_metiers` rejouée tour par
   tour, et chaque `False` restant justifié par un relevé juste.
6. Suite complète verte réseau coupé, nombre de tests dit ; chaque contrôle modifié a un témoin positif, un témoin
   négatif et un levier vu rougir (règle 9 du dépôt).
7. B1 : voir ci-dessous ; témoins écrits avec la décision de Jarvis.

**B1, ce qui est mesurable.** `src_v2_sha` est le sha256 de tous les fichiers `.py` et `.json` de `src/v2`
(`src/api/v2.py:143`, même calcul que le lanceur). Un arbre dont `src/v2` diffère de celui de `main` ne peut donc pas
produire `1bcaad534375`, sous aucun nom de version. Ce qui se garantit : aucune version servable par ce code n'a le
comportement v0.5 sous le nom v2h. Proposition, à valider par Jarvis avant de coder ce point : la bascule est dans la
PR (point 11, défaut v2i) ; `ORIENTIA_V2_VERSION=v2h` sur ce code exige `1bcaad534375` et refuse donc de démarrer
au lieu de servir la v0.5 ; le retour à la v2h reste le revert du merge (image de 97413b24). Témoins : le sha recalculé
de `git archive origin/main` vaut `1bcaad534375` ; sur ce code, v2h refuse de démarrer ; v2i a pour défaut les
empreintes que le canary exige.

**Critères du futur rebanc (sur go de Matteo, environ 0,9 USD).** Règle 8.6 inchangée, plus :
- les critères propres Q1 à Q10, réécrits sur les faits, sont écrits et commités **avant** la demande de go (absents au
  banc du 07/10, section 4 du rapport) ;
- totalisation « actuaire » suivie de la limite écrite par le code : l'ordre ne la corrige pas (la limite est déjà dans
  l'enregistrement). Lue au sens strict de 8.6, elle reste **forte** et bloquante ; si elle revient au rebanc, le
  verdict sera NON PRÊT pour elle seule. À trancher par Jarvis avant le rebanc, pas après.

**Résultat du rejeu hors ligne (07/10, `mesures/rejeu_banc_0710.md`).** Critères 1 à 6 tenus : 91 appels rejoués, 64
identiques, 27 écarts tous rattachés aux points 5 et 5bis, 0 sans cause ; réécritures 1, 0, 0 par passe, la seule restante
juste (F1, P1 Q1.1), contre 3, 1, 4 au banc ; rejeu 8.1 identique à l'octet (aucun vrai relevé perdu, C4 106 sur
l'historique) ; P3 Q1.1 publie `garantie_metiers=True` ; suite complète verte réseau coupé (fumée verte avec la boucle
locale). Modes fixés par la règle ci-dessus : **réécriture F2 (14/15) et F7 (5/5), aucun retrait** ; trace pour F3 (a)
et (b), F4, F6 (3/3, n < 5), F8 et les candidats ; F1 et C4 inchangés. F6 et F4 ne déclenchent donc plus de réécriture :
c'est la conséquence de la règle, dite au rapport. B1 : la v2h refuse de démarrer sur ce code, la v2i est servie par
défaut ; merger = mettre la v0.6 en prod. Prompt de la v2i : **v6** (`docs/cerveau/metiers/prompt_conseiller_v6.txt`,
sha `733f41e451a5`), le v5 dont les lignes 3, 17 et 51 changent, textes validés mot pour mot par Matteo (11746).

## 9. Ce qui n'est pas établi

- La recopie fidèle des identifiants hachés par GLM (2.1) : mesurée au prototype.
- L'affichage des entrées métiers par le front sous le type `procedure` sans lot front (3.1) : témoin au prototype.
- Que les URL `https://www.onisep.fr/http/redirection/metier/slug/MET.n` de l'export aboutissent à la fiche : lues dans
  l'export, pas ouvertes (G 4.1 : WebFetch 403 sur le site). Témoin au prototype : ouverture de 3 de ces URL dans un
  navigateur, capture de la page d'arrivée ; si elles n'aboutissent pas, l'URL rendue devient celle de la page de
  l'export Onisep (`source.url`) et le rapport le dit.
- L'effet de la section métiers du prompt sur GLM (1.1) : seule mesure possible, le banc.
- La cause des 4 relevés `couples_non_rendus` de P3 Q5 (niveau hérité avant « : ») : déduite du code par H, à vérifier
  au rejeu 8.1 avant d'écrire le correctif de F3.
- Le statut juridique de l'attribution ODbL (contrat 4.2, « supposé ») : inchangé.

## 10. À valider

**Validé par Matteo le 06/10 (message 11645, relayé par Jarvis)** : (1) le texte de la section Métiers du prompt
(1.1), mot pour mot, qui devient le prompt v5 figé par son sha ; (2) les libellés rendus (3.2) ; (3) le juge de notation
en `claude -p` (8.4) ; (4) la passe de référence v2h (8.5, 12 tours, environ 0,40 USD). Jarvis a validé le contrat le
06/10 (commit 40ea090e). Go de coût de Jarvis : prototype et 3 tours, plafond 0,20 USD facturés ; passe de référence
v2h, plafond 0,60 USD ; le banc complet attend son go après l'exemple.

Liste d'origine :

1. Le texte de la section métiers du prompt (1.1), mot pour mot, par Matteo : il devient le prompt v5, figé par son sha.
2. Les libellés rendus (3.2), par Matteo.
3. La règle d'activation des contrôles par précision mesurée (4.1), la liste des contrôles gardés (4.2) et retirés (5).
4. Le juge de la notation (8.4) : go de Matteo nécessaire.
5. La passe de référence v2h en option (8.5).
