# Relecture groupée de la version P1 (v2r) : une séance (27/10/2026)

> **Validée par Matteo le 28/10 (13687, « go reco recette et P1 »), avec les recommandations de Jarvis, recopiées :**
> 1. Les 5 phrases de domaine : telles quelles.
> 2. « En détail » : une phrase fixe ajoutée au prompt et à la phrase d'une recherche vide, à retirer en P2 (B235) :
>    « Les écoles spécifiques (art, architecture, et d'autres écoles post-bac) ne sont pas encore toutes dans tes
>    sources. » Écart à la formulation proposée par Jarvis (« commerce post-bac ») : la base L3 porte déjà 256 écoles de
>    commerce post-bac (type « autre », compté le 28/10), d'où « d'autres écoles post-bac » et « pas encore toutes ».
> 3. Les 37 sigles BTS et BUT : validés ; STAPS gardé ; sigles à deux lectures inchangés.
> 4. Plafond du test `metiers` « licence Mathématiques » : 5 500 (B232).
> 5. Fiche 01, 02 et 05 : brouillons de la section 5, plus, en 05, ce que dit la doc officielle de Scaleway (page
>    « Understand the Generative APIs Privacy Policy », validation du 03/10/2025, dépôt officiel
>    https://raw.githubusercontent.com/scaleway/docs-content/main/pages/generative-apis/reference-content/data-privacy.mdx,
>    copie lue le 27/10) : « By default we apply a Zero Data Retention Policy » ; « Your data is not used for training,
>    retraining, or improving the base models » ; en cas d'erreur 500 ou d'abus, le contenu des requêtes peut être
>    gardé « for up to two weeks ». La doc ne dit pas « ne conserve pas » sans réserve : la phrase écrite le dit avec sa
>    réserve. Texte recopié par `recopier_fiche_13687.py`.
> 6. Dépenses autorisées : index (0,05 USD au plus ; dépensé 0,0084 USD, `mesures/index_13687.json`), puis recette
>    selon `REGLE-recette-p1.md`, plafond total 20,20 USD.

Ordre 2026-10-27-1915 (Jarvis). À relire par Matteo avant la recette ; réponses recopiées avec leur numéro. Tout ce qui
suit est déjà branché dans `src/v2` sous forme de brouillon, et peut changer sans toucher au reste : chaque ligne est une
donnée (`src/v2/perimetre.json`, `src/v2/sigles.json`).

## 1. Les phrases des 5 domaines neufs (B180, B215)

La phrase est la forme qu'a le libellé dans une phrase, article compris ; elle entre dans la phrase de périmètre du
prompt et dans celle d'une recherche vide. Une ligne par domaine :

| Clé | Libellé relu (base) | Phrase proposée |
|---|---|---|
| tourisme_hotellerie | Tourisme, hôtellerie et restauration | le tourisme, l'hôtellerie et la restauration |
| transport_logistique | Transport et logistique | le transport et la logistique |
| coiffure_esthetique | Coiffure et esthétique | la coiffure et l'esthétique |
| securite | Sécurité | la sécurité |
| enseignement | Enseignement et éducation | l'enseignement et l'éducation |

## 2. La phrase de périmètre qui en résulte (à lire en entier)

Sur la base L3, les 17 domaines d'affichage relus sont couverts ; la phrase du prompt devient (sortie réelle,
`Perimetre.depuis_base` sur la base d85f7f1d4d0c, 27/10) :

> Tes sources couvrent en détail l'informatique et le numérique, les maths, la physique-chimie, les sciences de
> l'ingénieur, les sciences de la vie, la santé, le sport, l'économie et la gestion, le droit, les lettres, les langues et
> la communication, les sciences humaines, les arts, le design et l'image, le tourisme, l'hôtellerie et la restauration,
> le transport et la logistique, la coiffure et l'esthétique, la sécurité, ainsi que l'enseignement et l'éducation.

Deux points à trancher :
- **« en détail »** : la phrase dit les 17 domaines couverts en détail, alors que P1 n'a pas les types du lot L4 (écoles
  spécifiques, DN MADE, écoles d'art : train P2). Pour les arts surtout, « en détail » est fort. Proposition : garder la
  phrase telle quelle pour P1 et la reprendre en P2, ou ajouter une phrase fixe « les écoles spécifiques (art,
  architecture, commerce post-bac) ne sont pas encore dans ma base ». Matteo choisit.
- **La note « domaine non couvert »** de la v2p (« Ma base ne couvre le droit que par... ») ne se déclenche plus : aucun
  domaine n'est non couvert. Le mécanisme reste dans le code, gardé par un test sur un périmètre construit.

## 3. Sigles des BTS et des BUT (B194)

Mesure qui fonde la table : les intitulés BTS et BUT de la base n'écrivent aucun sigle (0 sur 15 814 fiches), et ni RNCP
ni nos fichiers Onisep ne portent les sigles de spécialité ; voie (a) décidée par Jarvis le 27/10. Script :
`docs/couverture/p1/sigles_bts_but.py` (chaque lecture vérifiée contre une filière de la base, refus sinon). Source :
**onisep** = écrit « forme longue (SIGLE) » dans les fiches métiers Onisep du 15/09/2026 ; **rncp** = intitulé RNCP ;
**usage** = sigle d'usage, NON SOURCÉ dans nos données, c'est cette relecture qui l'établit.

| Sigle | Diplôme | Lecture (filière de la base) | Fiches | Source |
|---|---|---|---|---|
| MCO | BTS | Management commercial opérationnel | 1 511 | usage |
| NDRC | BTS | Négociation et digitalisation de la relation client | 1 199 | onisep |
| GPME | BTS | Gestion de la PME | 1 065 | usage |
| CG | BTS | Comptabilité et gestion | 854 | usage |
| SAM | BTS | Support à l'action managériale | 578 | usage |
| MHR | BTS | Management en hôtellerie restauration | 247 | usage |
| GTLA | BTS | Gestion des transports et logistique associée | 256 | onisep |
| MOS | BTS | Management opérationnel de la sécurité | 122 | onisep |
| ESF | BTS | Économie sociale familiale | 223 | usage |
| CPI | BTS | Conception de produits industriels | 152 | usage |
| CRSA | BTS | Conception et réalisation de systèmes automatiques | 187 | onisep |
| CIRA | BTS | Contrôle industriel et régulation automatique | 68 | usage |
| MEC | BTS | Management économique de la construction | 93 | usage |
| FED | BTS | Fluide, énergie, domotique | 256 | usage |
| ATI | BTS | Assistance technique d'ingénieur | 95 | usage |
| CPRP | BTS | Conception des processus de réalisation de produits | 211 | usage |
| CRCI | BTS | Conception et réalisation en chaudronnerie industrielle | 122 | usage |
| ACSE | BTSA | Analyse, conduite et stratégie de l'entreprise agricole | 213 | usage |
| TSMA | BTS | Techniques et services en matériels agricoles | 41 | onisep |
| GPN | BTSA | Gestion et protection de la nature | 61 | usage |
| GEMEAU | BTSA | Gestion et maîtrise de l'eau | 49 | usage |
| ANABIOTEC | BTSA | Analyses biologiques, biotechnologiques, agricoles et environnementales | 51 | rncp |
| ERPC | BTS | Études de réalisation d'un projet de communication | 53 | onisep |
| GEII | BUT | Génie électrique et informatique industrielle | 65 | usage |
| GMP | BUT | Génie mécanique et productique | 54 | usage |
| GIM | BUT | Génie industriel et maintenance | 36 | usage |
| RT | BUT | Réseaux et télécommunications | 36 | usage |
| GCCD | BUT | Génie civil, construction durable | 36 | usage |
| MMI | BUT | Métiers du multimédia et de l'internet | 34 | onisep |
| MLT | BUT | Management de la logistique et des transports | 32 | onisep |
| QLIO | BUT | Qualité, logistique industrielle et organisation | 31 | usage |
| HSE | BUT | Hygiène, sécurité, environnement | 19 | usage |
| CJ | BUT | Carrières juridiques | 17 | usage |
| SGM | BUT | Science et génie des matériaux | 15 | usage |
| GCGP | BUT | Génie chimique, génie des procédés | 12 | usage |
| PEC | BUT | Packaging, emballage et conditionnement | 6 | usage |
| GB | BUT | Génie biologique | 83 | usage |

Plus **STAPS** (licence), déjà dans la table tirée de la base de la v2p, que la régénération aurait retiré (règle d'écart :
« STAPS » écrit seul dans 172 masters) : « licence STAPS » aurait perdu les 93 licences et 41 LAS qui n'écrivent que la
forme longue. Inscrit dans la table relue, à confirmer.

Sigles qui gardent deux lectures (règle de la table : un sigle ambigu garde toutes ses lectures, la seconde tirée de la
base) : MOS (aussi « management des organisations sportives », master), ESF (aussi « économie sociale et familiale »),
MMI (aussi « management et marketing international »), HSE (aussi « hydrogéologie, sol et environnement »). Pour `metiers`,
un sigle à deux lectures n'est pas déplié : « BTS HSE » reste refusé avec la liste des diplômes proches.

Écartés par construction : un sigle qui désigne aussi un autre diplôme (« MP » : la prépa) ; un sigle qui se coupe en
plusieurs mots à la normalisation (« SP3S », « MT2E », « R&T »), que la recherche ne sait pas lire d'un bloc (limite
écrite, B233).

## 4. Deux décisions de mesure (B219)

- **Plafond de longueur de la sortie `metiers` « licence Mathématiques »** : 5 396 caractères sur la base L3 (métiers des
  masters relus en 13645), plafond de test relevé de 5 000 à 5 500, sous les 6 094 que la v0.4 jugeait trop longs.
  L'autre voie est de couper la liste, ce qui change une sortie. Proposition : relever (B232).
- **Un témoin sans équivalent sur la base L3** : « la ligne de source Onisep n'apparaît que si un lien Onisep est rendu »
  avait pour témoin négatif « licence Sciences biomédicales » ; elle est reliée à l'Onisep depuis 13645, et aucune des 659
  mentions de la base ne cite le ministère sans l'Onisep (`mesures/temoins_b219_base_l3.json`). Cette moitié du test est
  ignorée sur L3 avec sa raison et reste jouée sur la base v2p. Pour information, rien à décider.

## 5. La fiche « Comment je fonctionne » (B239, réponses de Jarvis du 27/10)

Le démarrage exige que le nombre cité par la fiche soit celui de la base servie (12283) ; sur la base L3 il refuse
(« la fiche cite 3345 formations, la base en range 4002 »). Le compte est désormais calculé sur les 17 domaines (fiches
distinctes rangées en principal ; go de Jarvis) : **29 649** sur la base L3. Textes actuels lus dans
`data/procedures/sections.jsonl` le 27/10 ; ce qui change est en gras. La fiche est une section du corpus : sa copie
(`data/procedures/copies/clairiere-fonctionnement.txt`) change avec elle, l'empreinte du corpus aussi, et l'index
sémantique se recalcule (section 6).

**01, actuel** : « Je m'appelle Claire. [...] J'aide à s'orienter après le bac dans trois domaines : les maths,
l'informatique et la santé. [...] »
**01, proposé** : « Je m'appelle Claire. Je suis une intelligence artificielle, pas une personne, sur la plateforme
Clairière. J'aide à s'orienter après le bac **: licences, BUT, BTS, prépas, masters et formations de santé, des maths et
de l'informatique à la santé, au droit, aux langues, au commerce ou au tourisme**. Je ne remplace pas un conseiller
d'orientation, et le choix reste le tien. »

**02, actuel** : « Je connais 3 345 formations de ces trois domaines, tirées de Parcoursup et de MonMaster, [...] »
**02, proposé** : « Je connais **29 649 formations**, tirées de Parcoursup et de MonMaster, avec leurs chiffres publics :
places, taux d'accès, insertion des diplômés. [suite inchangée] »

**05, actuel** : « Pour rédiger mes réponses, tes messages sont transmis au modèle par Mistral, une entreprise française,
via son point d'accès européen. Mistral ne les conserve pas et ne s'en sert pas pour entraîner ses modèles. »
Faux depuis le 20/10 : le cerveau est servi par Scaleway, Mistral n'est que le secours, le filtre de sujet et
l'embedding (`docs/prod/PROCEDURE-cerveau-scaleway.md`, section 0). Jarvis : à corriger avec P1.
**05, proposé** : « Pour rédiger mes réponses, tes messages sont transmis au modèle **hébergé par Scaleway, une
entreprise française, dans sa région de Paris. Si Scaleway ne répond pas, ils passent par Mistral, une entreprise
française, via son point d'accès européen ; Mistral sert aussi à vérifier que ta question porte sur l'orientation.** »
Ce que le brouillon ne dit pas, faute de source dans nos documents : si Scaleway conserve les messages ou s'en sert pour
entraîner des modèles. La région de Paris vient de la page de prix de Scaleway lue le 20/10 (procédure, section 0). La
phrase sur Mistral (« ne les conserve pas ») est retirée du brouillon : elle ne vaut plus pour le chemin principal, et
une phrase qui la garderait pour le secours seulement serait lue comme valant pour tout. À rétablir pour chacun si
Matteo relève leurs conditions (B239).

## 6. Le recalcul de l'index (payant, sur le go de Matteo)

- **Commande** : `python -m src.v2.connaissance indexer` (configuration « page », la servie), sous `railway run` pour la
  clé, après la recopie des textes relus dans `sections.jsonl` et la copie, et `python -m src.v2.connaissance controler`
  à 0 erreur.
- **Ce qui est envoyé** : tout le corpus, 318 sections, 263 171 caractères (mesuré le 27/10 sur le corpus actuel), en 10
  appels de 32 textes à `mistral-embed-2312`.
- **Coût** : 0,1 USD par million de jetons (docs.mistral.ai, lu le 27/09, `embedder`). Borne haute, un jeton pour 2
  caractères : 131 586 jetons, **0,013 USD** ; plafond proposé **0,05 USD**. Le tokenizer de Mistral n'est pas installé
  ici : le compte exact de jetons se lit dans la réponse de l'API.
- **Après** : `corpus_sha` relevé dans `ATTENDU_V2R` et le fichier du canary, rappel G6 rejoué (à vérifier : il
  peut demander des embeddings de questions, donc un appel), témoin `/health`.
