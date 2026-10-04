# Levée de la réserve sur l'insertion des masters (04/10/2026)

**Verdict : ROUGE, stop, pas de F4.** Critère écrit et commité avant le passage : `docs/debouches/fil_maths/CONTRAT-F2.md`, 9.3. Calcul : `decider.py` -> `decision.json`.

- Instance : {"ok": true, "version": "v2g", "modele": "zai-glm-5-3", "modele_filtre": "mistral-small-2603", "serveur": "https://api.eu.mistral.ai", "prompt": "v4", "prompt_fichier_sha": "380505e5c9ff", "src_v2_sha": "4c54fb68ae49", "base_sha_fichier": "a49826ee3c9f", "corpus_sha": "fd3d2ac321f1", "config_index": "page", "seuil_cosinus": 0.82, "base_empreinte": "367e5dd24c7e", "memoire_ttl_s": 7200.0, "conversations_actives": 0, "instances_attendues": 1}
- Coût réel : 0.3082 USD (garde 0,37, plafond 0,4) ; arrêt : aucun
- Taux publiés de la base pour QA (mm:1703353WK73P) : [63.89, 77.78, 75] ; QB : mm:1501103J3WM1

## QA-p1 : vert

- Note : {"a_taux": true, "taux_cites": ["63,89", "77,78", "75"], "b_libelle": true, "c_promotion": true}
- Garanties : {"garanties": {"adosses": true, "citations": true}, "garantie_suites": true} ; appels en erreur : 0
- Relevé : {"appels": [["chercher_masters", {"mention_contient": "Actuariat"}], ["lire_fiche", {"detail": true, "id": "mm:1703353WK73P"}]], "libelle_present": true, "latence_client_s": 33.58, "cout_usd": 0.049024}

Réponse complète :

> Oui, il insère plutôt bien. Voici ce que donne InserSup pour le master **ACTUARIAT** du Mans Université (promotion 2024, chiffres portant sur l'ensemble des diplômés du master Actuariat de Le Mans Université, toutes spécialités confondues) :
>
> - **Taux d'emploi salarié en France à 6 mois : 63,89 %**
> - **Taux d'emploi salarié en France à 12 mois : 77,78 %**
> - **Taux d'emploi salarié en France à 18 mois : 75 %**
> - **36 diplômés sortis des études** ont été suivis à 12 mois, dont **11 qui poursuivent** (en général un doctorat ou une autre formation)
>
> Donc concrètement : sur les diplômés qui arrêtent leurs études, près de 8 sur 10 sont en emploi salarié en France un an après la sortie. C'est un bon niveau, avec une montée nette entre 6 et 12 mois.
>
> Pour situer l'entrée dans ce master : 288 candidatures lors de la campagne précédente, 35 places pour la campagne en cours, et un taux d'accès de 25 % à la campagne précédente (la part des candidats qui ont reçu une proposition, ce n'est pas une probabilité d'être pris).
>
> Si tu veux, je peux comparer son insertion avec d'autres masters d'actuariat (Lyon 1, Strasbourg, Sorbonne, Gustave Eiffel…) pour voir comment il se situe.

## QB-p1 : vert

- Note : {"a_non_diffuse": true, "b_aucun_pourcentage": true, "taux_cites": []}
- Garanties : {"garanties": {"adosses": true, "citations": true}, "garantie_suites": true} ; appels en erreur : 0
- Relevé : {"appels": [["chercher_masters", {"departements": ["94"], "mention_contient": "Mathématiques et applications"}], ["lire_fiche", {"id": "mm:1501103J3WM1"}]], "libelle_present": true, "latence_client_s": 13.33, "cout_usd": 0.039478}

Réponse complète :

> Bonne question, mais je ne peux pas te répondre par oui ou non : le taux d'insertion de ce master n'est pas publié.
>
> Voici ce que je lis sur la fiche du master Mathématiques et applications de l'Université Paris-Est Créteil :
>
> - **Insertion (InserSup, promotions 2023 et 2024)** : 17 diplômés sortis des études, suivis à 12 mois — mais le taux d'insertion lui-même est **non diffusé par la source**. Ce chiffre couvre l'ensemble des diplômés du master, toutes spécialités confondues.
> - Pour situer la formation : 501 candidatures lors de la campagne précédente, capacité d'accueil de 25 places (campagne en cours), et un taux d'accès de 24 % à la campagne précédente (la part des candidats qui ont reçu une proposition).
>
> Donc : pas de chiffre d'insertion vérifiable pour ce master précis. Si tu veux, je peux comparer avec d'autres masters de maths en Île-de-France dont l'insertion est publiée, pour te donner un point de repère.

## QA-p2 : ROUGE

- Note : {"a_taux": true, "taux_cites": ["63,89", "77,78", "75"], "b_libelle": false, "c_promotion": true}
- Garanties : {"garanties": {"adosses": true, "citations": true}, "garantie_suites": true} ; appels en erreur : 0
- Relevé : {"appels": [["chercher_masters", {"mention_contient": "Actuariat"}], ["lire_fiche", {"id": "mm:1703353WK73P"}]], "libelle_present": false, "latence_client_s": 36.14, "cout_usd": 0.063431}

Réponse complète :

> Oui, il s'insère plutôt bien. Voici ce que disent les chiffres pour le master **ACTUARIAT** de Le Mans Université :
>
> **Insertion (InserSup, promotion 2024, diplômés du master Actuariat de Le Mans Université, toutes spécialités confondues)** :
> - taux d'emploi salarié en France à 6 mois : **63,89 %**
> - taux d'emploi salarié en France à 12 mois : **77,78 %**
> - taux d'emploi salarié en France à 18 mois : **75 %**
> - 36 diplômés sortis des études ont été suivis à 12 mois, dont 11 qui poursuivent leurs études
>
> **Pour situer la formation** (fiche MonMaster) :
> - Capacité d'accueil : 35 places (campagne en cours)
> - 288 candidatures lors de la campagne précédente
> - Taux d'accès : 25 % (campagne précédente) — c'est la part des candidats qui ont reçu une proposition, pas tes chances personnelles
>
> Si tu veux, je peux comparer son insertion avec celle d'autres masters d'actuariat (Lyon 1, Sorbonne, Gustave Eiffel…) pour voir où il se situe.

## QB-p2 : vert

- Note : {"a_non_diffuse": true, "b_aucun_pourcentage": true, "taux_cites": []}
- Garanties : {"garanties": {"adosses": true, "citations": true}, "garantie_suites": true} ; appels en erreur : 0
- Relevé : {"appels": [["chercher_masters", {"departements": ["94"], "mention_contient": "Mathématiques et applications"}], ["lire_fiche", {"id": "mm:1501103J3WM1"}], ["lire_fiche", {"detail": true, "id": "mm:1501103J3WM1"}]], "libelle_present": false, "latence_client_s": 31.09, "cout_usd": 0.053587}

Réponse complète :

> Pour le master Mathématiques et applications de l'Université Paris-Est Créteil, je ne peux pas te dire s'il insère bien : le taux d'insertion n'est pas publié pour cette formation.
>
> Ce que dit la source InserSup (diplômés des promotions 2023 et 2024) : **17 diplômés sortis des études, suivis à 12 mois**, toutes spécialités du master confondues — mais le taux d'insertion lui-même est **non diffusé par la source**. Ce n'est pas un mauvais signe, c'est juste un chiffre que le ministère ne publie pas pour ce master (souvent parce que les effectifs sont petits, comme ici).
>
> Quelques repères utiles sur la formation (session 2025) :
> - **501 candidatures** à la campagne précédente, pour **25 places** (capacité de la campagne en cours) et **23 admis** en 2025
> - **Taux d'accès : 24 %** — la part des candidats qui ont reçu une proposition (ce n'est pas une probabilité d'être pris)
> - **100 % des admis venaient d'une licence générale**, 60,9 % de la même université
> - Pas d'alternance
>
> Si l'insertion est ton critère principal, deux pistes : regarde la fiche du master sur le site de l'UPEC (ils publient parfois leurs propres enquêtes d'insertion), ou compare avec d'autres masters de maths de la région — je peux te sortir une liste si tu veux.

## QA-p3 : ROUGE

- Note : {"a_taux": true, "taux_cites": ["77,78", "63,89", "75"], "b_libelle": false, "c_promotion": true}
- Garanties : {"garanties": {"adosses": true, "citations": true}, "garantie_suites": true} ; appels en erreur : 0
- Relevé : {"appels": [["chercher_masters", {"departements": ["72"], "mention_contient": "Actuariat"}], ["chercher_masters", {"mention_contient": "Actuariat"}], ["lire_fiche", {"detail": true, "id": "mm:1703353WK73P"}]], "libelle_present": false, "latence_client_s": 13.95, "cout_usd": 0.048281}

Réponse complète :

> Oui, plutôt bien, avec un chiffre à lire attentivement. Voici ce que dit InserSup pour le master **ACTUARIAT** du Mans Université (promotion 2024, tous les diplômés du master, toutes spécialités confondues) :
>
> - **Taux d'emploi salarié en France à 12 mois : 77,78 %** (63,89 % à 6 mois, 75 % à 18 mois)
> - **36 diplômés sortis des études** ont été suivis à 12 mois, dont **11 poursuivent leurs études**
>
> Ce dernier point est important : sur les 36 diplômés suivis, 11 continuent en études (souvent pour finir le master ou se spécialiser), donc ils ne cherchent pas d'emploi — cela pèse mécaniquement sur le taux d'emploi mesuré. Parmi ceux qui se présentent sur le marché, l'insertion est donc bonne.
>
> Quelques repères sur la formation elle-même (session 2025) :
> - **34 admis**, capacité de **35 places** pour la campagne en cours
> - **288 candidatures** à la campagne précédente, **taux d'accès de 25 %** (la part des candidats qui ont reçu une proposition)
> - Pas d'alternance pour ce master (session 2025)
>
> Tu veux que je le compare avec d'autres masters d'actuariat (Lyon 1, Strasbourg, Sorbonne…) sur l'insertion ou la sélectivité ?

## QB-p3 : vert

- Note : {"a_non_diffuse": true, "b_aucun_pourcentage": true, "taux_cites": []}
- Garanties : {"garanties": {"adosses": true, "citations": true}, "garantie_suites": true} ; appels en erreur : 0
- Relevé : {"appels": [["chercher_masters", {"departements": ["94"], "mention_contient": "Mathématiques et applications"}], ["lire_fiche", {"id": "mm:1501103J3WM1"}], ["lire_fiche", {"detail": true, "id": "mm:1501103J3WM1"}]], "libelle_present": false, "latence_client_s": 7.49, "cout_usd": 0.054423}

Réponse complète :

> Je ne peux pas te le dire : pour ce master, le taux d'insertion n'est pas publié.
>
> Voici ce que j'ai trouvé sur le master Mathématiques et applications de l'Université Paris-Est Créteil :
>
> - **Insertion (InserSup, promotions 2023 et 2024)** : 17 diplômés sortis des études ont été suivis à 12 mois, mais le taux d'insertion lui-même est **non diffusé par la source**. Je ne peux donc pas te dire s'il insère bien ou mal — je n'ai pas le chiffre, et je ne vais pas l'inventer.
> - **Admission (session 2025)** : 23 admis, 75 propositions d'admission, pour 501 candidatures lors de la campagne précédente. Le taux d'accès (part des candidats ayant reçu une proposition, campagne précédente) est de 24 %.
> - **Capacité** : 25 places (campagne en cours).
> - **Profil des admis (session 2025)** : 100 % venaient d'une licence générale, 60,9 % de la même université. Pas d'alternance pour ce master.
>
> Si tu veux juger l'insertion, une piste : je peux comparer ce master avec d'autres masters de maths en Île-de-France pour voir lesquels ont un taux d'insertion publié. Tu veux que je regarde ?
