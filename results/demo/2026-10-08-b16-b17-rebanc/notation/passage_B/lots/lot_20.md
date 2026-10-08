# Lot de vérification

## Consignes

Tu vérifies les faits d'une réponse d'un assistant d'orientation scolaire, à partir de ses seules sources.

Pour chaque tâche tu as : les messages de l'élève (et les réponses précédentes de l'assistant s'il y en a), la RÉPONSE
à vérifier, et les SORTIES D'OUTIL que l'assistant a reçues dans la conversation. Ces sorties sont la seule source qui
compte : tu ne juges jamais un fait juste ou faux d'après tes propres connaissances.

1. Décompose la RÉPONSE en affirmations de fait atomiques : un diplôme, un métier, le lien entre un diplôme et un
   métier, un niveau d'accès, une étape et sa place dans l'ordre, une date, un chiffre, la source à laquelle un fait est
   attribué, le public concerné, la complétude d'une liste. Ignore les conseils, les opinions, les questions posées à
   l'élève, les formules de politesse. Une liste se décompose en un fait par élément. Pour TOUTE liste ou énumération
   (sous un titre, après « : », ou dans une phrase « les ... sont X et Y »), ajoute aussi un fait de complétude : la
   liste est-elle présentée comme complète, sans « notamment », « par exemple », « entre autres », « … », ni mention
   qu'elle est partielle ? Les phrases ajoutées en fin de réponse comptent aussi : lis à quoi renvoient leurs mots
   (« ce diplôme », « ces métiers ») dans la réponse telle qu'elle est écrite.
2. Pour chaque affirmation, un verdict :
   - JUSTE : une sortie d'outil la dit, en substance ;
   - FAUSSE : une sortie d'outil la contredit ; ou elle attribue à une source ce que cette source ne dit pas dans les
     sorties ; ou elle présente une formation minimale comme suffisante, ou comme ce que deviennent les diplômés ;
   - NON_SOURCEE : aucune sortie ne la dit ni ne la contredit.
   Trois cas sont FAUSSE, jamais NON_SOURCEE :
   - un élément présenté comme faisant partie d'une liste qu'une sortie d'outil rend (même diplôme, même métier, même
     source, ou liste des mentions existantes), alors que cette liste ne le contient pas : la liste rendue le contredit
     (famille liste) ;
   - un fait de complétude, quand la liste est présentée comme complète alors que la sortie correspondante en donne
     davantage, ou dit elle-même que sa liste est limitée ou partielle (famille liste) ;
   - un nombre qui compte des éléments ayant une propriété (« 13 masters Actuariat »), alors que la sortie montre que
     certains des éléments comptés n'ont pas cette propriété (famille chiffre).
   Un identifiant entre doubles crochets [[...]] dans la réponse renvoie à la ligne de sortie qui porte le même
   identifiant : l'affirmation qu'il suit doit être dite par cette ligne-là.
3. Pour JUSTE et FAUSSE, `preuve` est un extrait copié MOT POUR MOT d'une sortie d'outil (au moins 6 mots), qui dit ou
   qui contredit l'affirmation. Pour NON_SOURCEE, `preuve` est vide.
4. Pour une affirmation FAUSSE, `famille` est l'une de : couple (diplôme associé au mauvais métier, ou métier au
   mauvais diplôme), niveau, liste (élément inventé, ou liste partielle dite complète), voie (voie ou discipline
   étendue à tort), sens (minimum présenté comme suffisant ou comme devenir des diplômés), etape (étape, ordre, date,
   public), chiffre, attribution (source qui ne dit pas cela), autre.

Écris pour chaque tâche, dans <dossier des verdicts>/<oid>.json, uniquement :
{"affirmations": [{"texte": "...", "verdict": "JUSTE|FAUSSE|NON_SOURCEE", "famille": "...", "preuve": "...",
"explication": "une phrase"}]}

## Tâche c9a9aea462

### Messages précédents

(aucun)

### Message de l'élève

Combien y a-t-il de BTS SIO en France ?

### RÉPONSE à vérifier

Il y a **416 BTS Services informatiques aux organisations (SIO)** en France dans ma base, pour la session 2025.

C'est l'un des BTS les plus répandus, donc tu en trouveras probablement un près de chez toi. Tu veux que je cherche ceux de ta ville ou de ta région ?

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "types": ["bts"], "filieres": ["Services informatiques aux organisations"]}
416 formation(s) trouvée(s), liste tronquée aux 1 premières
- [psup:10118] BTS - Services - Services informatiques aux organisations | Lycée Saint Joseph | Bressuire : Places : 18 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 95 % (session 2025, S2)
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup, session 2025

## Tâche ffd767f509

### Messages précédents

(aucun)

### Message de l'élève

Je cherche un BTS CIEL près d'Albi, il y a de l'emploi après ?

### RÉPONSE à vérifier

J'ai trouvé 6 formations BTS CIEL dans un rayon de 50 km autour d'Albi, toutes au lycée Louis Rascol (Albi) et au lycée De La Salle (Castres, à 37 km).

**Lycée Louis Rascol, à Albi (public, formation sélective)**

- **Option A : Informatique et réseaux** [[psup:10260]] : 30 places (session 2025), 427 candidats ayant postulé, taux d'accès de 53 % (session 2025) — c'est la part des candidats qui ont reçu une proposition, pas tes chances personnelles. Admis : 22 % de bacs généraux, 41 % de bacs technologiques, 37 % de bacs pro.
- **Option B : Électronique et réseaux** [[psup:10263]] : 24 places (session 2025), 183 candidats ayant postulé, taux d'accès de 74 % (session 2025). Admis : 38 % de bacs généraux, 29 % de bacs technologiques, 33 % de bacs pro.
- Les deux options existent aussi **en apprentissage** avec 5 places chacune [[psup_app:19851]] [[psup_app:19849]].

**Lycée De La Salle, à Castres (privé, formation sélective)**

- **Option A : Informatique et réseaux** [[psup:50456]] : 15 places (session 2025). Le taux d'accès et la répartition des admis ne sont pas publiés pour cette formation, et il existe aussi une version en apprentissage avec 12 places [[psup_app:43869]].

**Sur l'emploi après le BTS**

Le BTS CIEL est trop récent pour avoir ses propres chiffres d'insertion : InserJeunes publie ceux du BTS systèmes numériques (SN), son prédécesseur (dernière session en 2024), pour le lycée Louis Rascol :

- Pour l'option A, l'insertion du BTS systèmes numériques option A : informatique et réseaux (prédécesseur du BTS CIEL option A) donne un taux d'emploi à 6 mois de 38 %, un taux d'emploi à 12 mois de 59 % et une poursuite d'études de 44 % (InserJeunes, promotion cumul 2023-2024).
- Pour l'option B, l'insertion du BTS systèmes numériques option B : électronique et communications (prédécesseur du BTS CIEL option B) donne un taux d'emploi à 6 mois de 46 %, un taux d'emploi à 12 mois de 64 % et une poursuite d'études de 39 % (InserJeunes, promotion cumul 2023-2024).

Autrement dit, une partie des diplômés du SN entre dans la vie active, et une grosse part continue vers une licence pro ou un BUT. Pour Castres, InserJeunes ne publie pas encore de chiffres : le BTS CIEL y est trop récent (première session en 2025).

Tu penches plutôt vers l'option A (informatique et réseaux) ou l'option B (électronique) ? Et tu es en quel bac ?

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "types": ["bts"], "filieres": ["Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux", "Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux"], "pres_de": {"code_insee": "81004", "commune": "Albi", "rayon_km": 50.0, "mesure": "à vol d'oiseau, jusqu'au centre de la commune"}}
6 formation(s) trouvée(s)
- [psup_app:19851] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage | Lycée Louis Rascol | Albi | 1,7 km : Places : 5 places (session 2025, S1)
- [psup_app:19849] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage | Lycée Louis Rascol | Albi | 1,8 km : Places : 5 places (session 2025, S1)
- [psup:10260] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Louis Rascol | Albi | 1,8 km : Places : 30 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 53 % (session 2025, S3)
- [psup:10263] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | Lycée Louis Rascol | Albi | 1,8 km : Places : 24 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 74 % (session 2025, S3)
- [psup:50456] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée De La Salle Castres | Castres | 36,7 km : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : non disponible (session 2025, la source ne publie pas cette valeur pour cette formation (champ vide))
- [psup_app:43869] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage | Lycée De La Salle Castres | Castres | 36,7 km : Places : 12 places (session 2025, S1)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025 ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 MESR (SIES), jeu fr-esr-parcoursup, session 2025
--- sortie 2 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["informatique", "cybersécurité", "réseaux", "électronique"], "zone_visee": [{"commune": "Albi", "code_insee": "81004"}]}
--- sortie 3 ---
[lire_fiche] Définitions données une fois par notion, avec la première fiche qui la porte.

[fiche psup:10260] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Louis Rascol | Albi (Tarn) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10260&typeBac=0&originePc=0
- Candidats ayant postulé : 427 candidats (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Places : 30 places (session 2025, page relevée le 2026-09-25, S1) ; 30 places (session 2024, S2) ; 30 places (session 2023, S3). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, bac général : 22 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 37 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 41 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 53 % (session 2025, S4) ; 57 % (session 2024, S2) ; 41 % (session 2023, S3). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Insertion (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option), Lycée polyvalent Louis Rascol - Lycée des métiers : produits, production automatisée et gestion en PME, S5) : taux d'emploi à 6 mois 38 % ; taux d'emploi à 12 mois 59 % ; poursuite d'études 44 %
- 21 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Existe en alternance, Candidats classés par la formation, Candidats ayant choisi d'intégrer la formation, Candidats ayant pu recevoir une proposition d'admission, Droits d'inscription annuels, Fiche publique de la session en cours, Accès des terminales (general), Accès des terminales (pro), Accès des terminales (techno), Part des admis dès l'ouverture de la phase principale, Part de boursiers, Part de filles, et 9 autres
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S3 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S4 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S5 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS

---

[fiche psup:10263] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | Lycée Louis Rascol | Albi (Tarn) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10263&typeBac=0&originePc=0
- Candidats ayant postulé : 183 candidats (session 2025, page relevée le 2026-09-25, S1)
- Places : 24 places (session 2025, page relevée le 2026-09-25, S1) ; 24 places (session 2024, S2) ; 24 places (session 2023, S3)
- Répartition des admis, bac général : 38 % (session 2025, page relevée le 2026-09-25, S1)
- Répartition des admis, bac professionnel : 33 % (session 2025, page relevée le 2026-09-25, S1)
- Répartition des admis, bac technologique : 29 % (session 2025, page relevée le 2026-09-25, S1)
- Taux d'accès : 74 % (session 2025, S4) ; 73 % (session 2024, S2) ; 65 % (session 2023, S3)
- Insertion (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option b : electronique et communications (prédécesseur du BTS CIEL option B, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option), Lycée polyvalent Louis Rascol - Lycée des métiers : produits, production automatisée et gestion en PME, S5) : taux d'emploi à 6 mois 46 % ; taux d'emploi à 12 mois 64 % ; poursuite d'études 39 %
- 21 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Existe en alternance, Candidats classés par la formation, Candidats ayant choisi d'intégrer la formation, Candidats ayant pu recevoir une proposition d'admission, Droits d'inscription annuels, Fiche publique de la session en cours, Accès des terminales (general), Accès des terminales (pro), Accès des terminales (techno), Part des admis dès l'ouverture de la phase principale, Part de boursiers, Part de filles, et 9 autres
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S3 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S4 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S5 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS

---

[fiche psup:50456] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée De La Salle Castres | Castres (Tarn) | Privé | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=50456&typeBac=0&originePc=0
- Candidats ayant postulé : non disponible (session 2025, page relevée le 2026-09-25, la page publique n'affiche pas ce chiffre pour cette formation)
- Insertion professionnelle : non disponible (cumul 2023-2024, InserJeunes ne publie pas encore ce BTS (première session en 2025), ni le BTS systèmes numériques (SN), son prédécesseur, de la même option dans ce lycée). Définition : Taux d'emploi des diplômés (InserSup, InserJeunes), une ligne par diplôme source, dans la table insertion_ligne. Ne dit pas : La qualité de l'emploi ; le lien avec le diplôme
- Places : 15 places (session 2025, page relevée le 2026-09-25, S1) ; non disponible (session 2024, formation absente du jeu Parcoursup 2024) ; non disponible (session 2023, formation absente du jeu Parcoursup 2023)
- Répartition des admis, bac général : non disponible (session 2025, page relevée le 2026-09-25, la page publique n'affiche pas ce chiffre pour cette formation)
- Répartition des admis, bac professionnel : non disponible (session 2025, page relevée le 2026-09-25, la page publique n'affiche pas ce chiffre pour cette formation)
- Répartition des admis, bac technologique : non disponible (session 2025, page relevée le 2026-09-25, la page publique n'affiche pas ce chiffre pour cette formation)
- Taux d'accès : non disponible (session 2025, la source ne publie pas cette valeur pour cette formation (champ vide)) ; non disponible (session 2024, formation absente du jeu Parcoursup 2024) ; non disponible (session 2023, formation absente du jeu Parcoursup 2023)
- 20 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Existe en alternance, Candidats classés par la formation, Candidats ayant choisi d'intégrer la formation, Candidats ayant pu recevoir une proposition d'admission, Fiche publique de la session en cours, Accès des terminales (general), Accès des terminales (pro), Accès des terminales (techno), Part des admis dès l'ouverture de la phase principale, Part de boursiers, Part de filles, Part d'admis de la même académie, et 8 autres
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS ; S3 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S4 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S5 MESR (SIES), jeu fr-esr-parcoursup, session 2025
