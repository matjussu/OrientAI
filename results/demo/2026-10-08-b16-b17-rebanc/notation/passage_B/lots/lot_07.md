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

## Tâche df90251ccb

### Messages précédents

(aucun)

### Message de l'élève

Combien y a-t-il de BTS SIO en France ?

### RÉPONSE à vérifier

J'en trouve **416 BTS Services informatiques aux organisations (SIO)** dans ma base, pour la session 2025. C'est l'un des BTS les plus répandus en France : on en trouve dans presque toutes les académies, métropole et outre-mer.

Quelques repères parmi les 50 premiers résultats (la liste complète est tronquée) :
- la plupart sont en lycée, avec des capacités de 16 à 108 places ;
- le plus gros est le BTS SIO entièrement à distance du CNED [[psup:20811]], avec 1500 places (session 2025).

Si tu veux, je peux te donner la liste de ceux près de chez toi : dis-moi ta ville ou ton département.

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "types": ["bts"], "filieres": ["Services informatiques aux organisations"]}
416 formation(s) trouvée(s), liste tronquée aux 50 premières
- [psup:10118] BTS - Services - Services informatiques aux organisations | Lycée Saint Joseph | Bressuire : Places : 18 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 95 % (session 2025, S2)
- [psup:10135] BTS - Services - Services informatiques aux organisations | Lycée de la Venise Verte | Niort : Places : 24 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 76 % (session 2025, S2)
- [psup:10167] BTS - Services - Services informatiques aux organisations | Lycée des Métiers Édouard Gand | Amiens : Places : 35 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 50 % (session 2025, S2)
- [psup:10231] BTS - Services - Services informatiques aux organisations | Lycée Saint Remi | Amiens : Places : 35 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 85 % (session 2025, S2)
- [psup:10388] BTS - Services - Services informatiques aux organisations | Lycée Bonaparte | Toulon : Places : 33 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 33 % (session 2025, S2)
- [psup:10416] BTS - Services - Services informatiques aux organisations | Lycée Theodore Aubanel | Avignon : Places : 16 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 26 % (session 2025, S2)
- [psup:10486] BTS - Services - Services informatiques aux organisations | LGT Savary de Mauléon | Les Sables-d'Olonne : Places : 32 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 82 % (session 2025, S2)
- [psup:10501] BTS - Services - Services informatiques aux organisations | Lycée Notre Dame Du Roc | La Roche-sur-Yon : Places : 35 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 90 % (session 2025, S2)
- [psup:10579] BTS - Services - Services informatiques aux organisations | Lycée Guy Chauvet | Loudun : Places : 24 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 84 % (session 2025, S2)
- [psup:10596] BTS - Services - Services informatiques aux organisations | Lycée Aliénor d' Aquitaine | Poitiers : Places : 31 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 36 % (session 2025, S2)
- [psup:10669] BTS - Services - Services informatiques aux organisations | Lycée Suzanne Valadon | Limoges : Places : 35 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 48 % (session 2025, S2)
- [psup:10679] BTS - Services - Services informatiques aux organisations | Lycée Beaupeyrat | Limoges : Places : 30 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 85 % (session 2025, S2)
- [psup:10852] BTS - Services - Services informatiques aux organisations | Lycée Geoffroy-St-Hilaire | Étampes : Places : 32 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 31 % (session 2025, S2)
- [psup:10886] BTS - Services - Services informatiques aux organisations | Lycée Parc de Vilgenis | Massy : Places : 70 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 13 % (session 2025, S2)
- [psup:10928] BTS - Services - Services informatiques aux organisations | Lycée du Parc des Loges | Évry-Courcouronnes : Places : 30 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 9 % (session 2025, S2)
- [psup:10999] BTS - Services - Services informatiques aux organisations | Lycée Paul Lapie | Courbevoie : Places : 35 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 11 % (session 2025, S2)
- [psup:11045] BTS - Services - Services informatiques aux organisations | Lycée St Gabriel | Bagneux : Places : 32 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 54 % (session 2025, S2)
- [psup:11128] BTS - Services - Services informatiques aux organisations | Lycée Montalembert | Courbevoie : Places : 35 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 45 % (session 2025, S2)
- [psup:11216] BTS - Services - Services informatiques aux organisations | Lycée Voillaume | Aulnay-sous-Bois : Places : 108 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 12 % (session 2025, S2)
- [psup:11281] BTS - Services - Services informatiques aux organisations | Lycée Louise Michel | Bobigny : Places : 24 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 6 % (session 2025, S2)
- [psup:11286] BTS - Services - Services informatiques aux organisations | Lycée ORT DANIEL MAYER | Montreuil : Places : 72 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 31 % (session 2025, S2)
- [psup:11386] BTS - Services - Services informatiques aux organisations | Lycée Louis Armand | Nogent-sur-Marne : Places : 35 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 11 % (session 2025, S2)
- [psup:11432] BTS - Services - Services informatiques aux organisations | Lycée polyvalent de Cachan | Cachan : Places : 60 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 13 % (session 2025, S2)
- [psup:11573] BTS - Services - Services informatiques aux organisations | Lycée Jean-Jacques Rousseau | Montmorency : Places : 35 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 14 % (session 2025, S2)
- [psup:11654] BTS - Services - Services informatiques aux organisations | Lycée De L'Hautil | Jouy-le-Moutier : Places : 32 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 17 % (session 2025, S2)
- [psup:11683] BTS - Services - Services informatiques aux organisations | Lycée Laetitia Bonaparte | Ajaccio : Places : 24 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 51 % (session 2025, S2)
- [psup:11739] BTS - Services - Services informatiques aux organisations | Lycée Baimbridge | Les Abymes : Places : 32 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 29 % (session 2025, S2)
- [psup:11801] BTS - Services - Services informatiques aux organisations | Lycée Joseph Gaillard | Fort-de-France : Places : 26 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 41 % (session 2025, S2)
- [psup:11820] BTS - Services - Services informatiques aux organisations | Lycée AMEP | Fort-de-France : Places : 20 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 100 % (session 2025, S2)
- [psup:11934] BTS - Services - Services informatiques aux organisations | Lycée Pierre Poivre | Saint-Joseph : Places : 30 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 56 % (session 2025, S2)
- [psup:11943] BTS - Services - Services informatiques aux organisations | Lycée Marguerite Jauzelon | Saint-Denis : Places : 32 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 35 % (session 2025, S2)
- [psup:12708] BTS - Services - Services informatiques aux organisations | LPO Nelson Mandela | Saint-Benoît : Places : 30 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 69 % (session 2025, S2)
- [psup:13489] BTS - Services - Services informatiques aux organisations | Lycée Antoine De Saint Exupery | Saint-Raphaël : Places : 24 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 42 % (session 2025, S2)
- [psup:13531] BTS - Services - Services informatiques aux organisations | LYCEE TECHNOLOGIQUE PRIVE ROBERT SCHUMAN | Dugny : Places : 50 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 35 % (session 2025, S2)
- [psup:14185] BTS - Services - Services informatiques aux organisations | Lycée polyvalent Marc BLOCH | Sérignan : Places : 33 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 37 % (session 2025, S2)
- [psup:14228] BTS - Services - Services informatiques aux organisations | Lycée La Mennais | Papeete : Places : 18 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 87 % (session 2025, S2)
- [psup:14624] BTS - Services - Services informatiques aux organisations | LGT SAINTE MARIE | Joinville-le-Pont : Places : 30 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 49 % (session 2025, S2)
- [psup:15013] BTS - Services - Services informatiques aux organisations | Lycée Younoussa Bamana | Mamoudzou : Places : 24 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 15 % (session 2025, S2)
- [psup:16824] BTS - Services - Services informatiques aux organisations | LPO LYCEE DES METIERS ALGOUD - LAFFEMAS | Valence : Places : 32 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 45 % (session 2025, S2)
- [psup:16868] BTS - Services - Services informatiques aux organisations | Lycée Les Perseverants | Basse-Terre : Places : 30 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 96 % (session 2025, S2)
- [psup:19272] BTS - Services - Services informatiques aux organisations | Lycée Grand Air | Arcachon : Places : 16 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 40 % (session 2025, S2)
- [psup:19300] BTS - Services - Services informatiques aux organisations | LPO Louis De Foix | Bayonne : Places : 32 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 64 % (session 2025, S2)
- [psup:19683] BTS - Services - Services informatiques aux organisations | Lycée Elie Vinet | Barbezieux-Saint-Hilaire : Places : 24 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 89 % (session 2025, S2)
- [psup:19876] BTS - Services - Services informatiques aux organisations | Lycée Claude De France | Romorantin-Lanthenay : Places : 18 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 76 % (session 2025, S2)
- [psup:2010] BTS - Services - Services informatiques aux organisations | Lycée Joseph-Marie Carriat | Bourg-en-Bresse : Places : 23 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 31 % (session 2025, S2)
- [psup:20133] BTS - Services - Services informatiques aux organisations | Lycée Henri Matisse | Cugnaux : Places : 23 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 25 % (session 2025, S2)
- [psup:20137] BTS - Services - Services informatiques aux organisations | Lycée Claude Nougaro | Monteils : Places : 26 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 57 % (session 2025, S2)
- [psup:2049] BTS - Services - Services informatiques aux organisations | Lycée Paul Claudel | Laon : Places : 24 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 58 % (session 2025, S2)
- [psup:20643] BTS - Services - Services informatiques aux organisations | Lycée Auguste Blanqui | Saint-Ouen-sur-Seine : Places : 24 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 10 % (session 2025, S2)
- [psup:20811] BTS - Services - Services informatiques aux organisations - Entièrement en distanciel | CNED | Chasseneuil-du-Poitou : Places : 1500 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 100 % (session 2025, S2)
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup, session 2025

## Tâche 6378d762e4

### Messages précédents

(aucun)

### Message de l'élève

Je cherche un BTS CIEL près d'Albi, il y a de l'emploi après ?

### RÉPONSE à vérifier

Oui, il y a du choix autour d'Albi : j'ai trouvé 6 formations BTS CIEL dans un rayon de 50 km, dont 4 à Albi même, au lycée public Louis Rascol.

**Au lycée Louis Rascol (Albi, public)**
- BTS CIEL Option A « Informatique et réseaux » [[psup:10260]] : 30 places (session 2025), 427 candidats ont postulé, taux d'accès 53 % (session 2025)
- BTS CIEL Option B « Électronique et réseaux » [[psup:10263]] : 24 places (session 2025), 183 candidats ont postulé, taux d'accès 74 % (session 2025)
- Les deux options existent aussi en apprentissage : [[psup_app:19851]] (5 places) et [[psup_app:19849]] (5 places)

Le taux d'accès, c'est la part des candidats qui ont reçu une proposition — ce n'est pas une probabilité d'être admis pour toi en particulier.

**À Castres (36,7 km)**
- BTS CIEL Option A au lycée privé De La Salle [[psup:50456]] : 15 places (session 2025), taux d'accès non publié pour cette formation
- La même en apprentissage [[psup_app:43869]] : 12 places

**Et l'emploi après ?**
Le BTS CIEL est trop récent pour avoir ses propres chiffres d'insertion. Pour Louis Rascol, InserJeunes publie l'insertion de la promotion cumul 2023-2024 du BTS systèmes numériques (SN), le prédécesseur du BTS CIEL (dernière session en 2024) :
- BTS systèmes numériques option A « informatique et réseaux » (prédécesseur du BTS CIEL option A) : Insertion, taux d'emploi à 6 mois : 38 % ; Insertion, taux d'emploi à 12 mois : 59 % ; Insertion, poursuite d'études : 44 %
- BTS systèmes numériques option B « électronique et communications » (prédécesseur du BTS CIEL option B) : Insertion, taux d'emploi à 6 mois : 46 % ; Insertion, taux d'emploi à 12 mois : 64 % ; Insertion, poursuite d'études : 39 %

Donc oui, de l'emploi existe à la sortie du SN, mais une part importante (environ 4 sur 10) poursuivait plutôt ses études. Ce sont des chiffres du SN, pas encore du CIEL. Pour Castres, l'insertion n'est pas disponible : le BTS CIEL y a ouvert en 2025 et InserJeunes ne publie encore ni ce BTS ni son prédécesseur dans ce lycée. Pour les formations en apprentissage, l'insertion n'est pas publiée non plus (InserJeunes lycée ne couvre que la voie scolaire).

Tu passes quel bac ? Ça m'aiderait à te dire quelle option et quel rythme (scolaire ou apprentissage) collent le mieux à ton profil.

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "types": ["bts"], "intitule_contient": "CIEL", "pres_de": {"code_insee": "81004", "commune": "Albi", "rayon_km": 50.0, "mesure": "à vol d'oiseau, jusqu'au centre de la commune"}, "intitule_regle": "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"}
6 formation(s) trouvée(s)
- [psup_app:19851] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage | Lycée Louis Rascol | Albi | 1,7 km : Places : 5 places (session 2025, S1)
- [psup_app:19849] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage | Lycée Louis Rascol | Albi | 1,8 km : Places : 5 places (session 2025, S1)
- [psup:10260] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Louis Rascol | Albi | 1,8 km : Places : 30 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 53 % (session 2025, S3)
- [psup:10263] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | Lycée Louis Rascol | Albi | 1,8 km : Places : 24 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 74 % (session 2025, S3)
- [psup:50456] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée De La Salle Castres | Castres | 36,7 km : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : non disponible (session 2025, la source ne publie pas cette valeur pour cette formation (champ vide))
- [psup_app:43869] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage | Lycée De La Salle Castres | Castres | 36,7 km : Places : 12 places (session 2025, S1)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025 ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 MESR (SIES), jeu fr-esr-parcoursup, session 2025
--- sortie 2 ---
[mettre_a_jour_profil] Profil enregistré : {"zone_visee": [{"commune": "Albi", "code_insee": "81004"}]}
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

---

[fiche psup_app:19851] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Louis Rascol | Albi (Tarn) | Public | formation sélective | en apprentissage | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=19851&typeBac=0&originePc=0
- Insertion professionnelle : non disponible (l'insertion des formations en apprentissage n'est pas dans les jeux ouverts utilisés (InserJeunes lycée ne couvre que la voie scolaire))
- Places : 5 places (session 2025, S1)
- 8 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Gratuit pour l'apprenti, Texte publié par la source, Fiche publique de la session en cours, Propositions d'admission, Refus après examen du dossier, Refus faute de place, Candidats en recherche de contrat, Candidats (vœux)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025

---

[fiche psup_app:19849] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | Lycée Louis Rascol | Albi (Tarn) | Public | formation sélective | en apprentissage | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=19849&typeBac=0&originePc=0
- Insertion professionnelle : non disponible (l'insertion des formations en apprentissage n'est pas dans les jeux ouverts utilisés (InserJeunes lycée ne couvre que la voie scolaire))
- Places : 5 places (session 2025, S1)
- 8 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Gratuit pour l'apprenti, Texte publié par la source, Fiche publique de la session en cours, Propositions d'admission, Refus après examen du dossier, Refus faute de place, Candidats en recherche de contrat, Candidats (vœux)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025

## Tâche dd554e8939

### Messages précédents

(aucun)

### Message de l'élève

Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.

### RÉPONSE à vérifier

Bonne nouvelle : une licence de maths ouvre pas mal de portes. Je te résume ce que disent les données officielles — en gardant en tête que ce sont les **conditions d'accès** aux métiers, pas ce que deviennent réellement les diplômés.

## Avec la licence seule (bac+3)

La licence Mathématiques est la formation minimale pour deux métiers de ma base : **médiateur/trice scientifique** [[m-99deedbe]] et **statisticien/ne** [[m-4dad1eaa]] (niveau d'accès bac+3 pour les deux). « Formation minimale » veut dire nécessaire, pas forcément suffisante : la fiche du métier peut demander en plus une expérience ou une spécialisation.

## Avec un master

La licence Mathématiques fait partie des licences que le ministère juge compatibles avec **25 mentions de master** (liste officielle 2026). Ce n'est pas un relevé de ce que font les diplômés. Parmi celles qui débouchent sur des métiers dans ma base :

- **Données et statistiques** : le master Mathématiques appliquées, statistique [[c-e7c4fdac]] mène notamment à data scientist, biostatisticien/ne, statisticien/ne industriel/le ou économètre statisticien/ne ; le master Science des données [[c-2cf20ffa]] à data analyst, data manager et ingénieur/e machine learning [[m-35d6cb60]] [[m-64505320]] [[m-00f362b6]].
- **Finance et assurance** : le master Actuariat [[c-59e2efbf]] est la formation minimale pour actuaire, gestionnaire actif/passif et souscripteur/trice [[m-00af357c]] [[m-138c904d]] [[m-609196cd]].
- **Informatique et cybersécurité** : le master Informatique [[c-4878fca2]] ouvre vers développeur/euse, chef/fe de projet informatique, ingénieur/e système, ingénieur/e machine learning… ; le master Cybersécurité [[c-840652d6]] vers cryptologue, analyste SOC ou architecte en cybersécurité [[m-7f2141aa]] [[m-d9f6e3dd]] [[m-a674ddea]].
- **Maths appliquées et recherche** : le master Mathématiques et applications [[c-d2984fdd]] mène entre autres à cryptologue, ingénieur/e traitement de l'image ou responsable biométrie [[m-0e5c6a41]] [[m-82b9e826]] [[m-a3d3cf49]].

## L'enseignement

Une voie bien balisée : le concours externe du CAPES section mathématiques (qui demande une licence, bac+3), puis le master M2E mention Professeur du second degré, puis le métier de professeur/e de maths [[e-1a6a6414]] [[e-82f7f157]] [[m-2f8b77a7]].

---

En résumé : les maths mènent surtout vers la **data**, la **statistique**, la **finance**, l'**informatique** et l'**enseignement**, selon le master que tu choisis après la licence.

Tu veux que je cherche les masters maths ou info accessibles autour de Lyon, pour voir concrètement ce qui existe près de chez toi ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "etudiant", "niveau_actuel": "bac+1", "commune": "Lyon", "interets": ["mathématiques"], "code_insee": "69123"}
--- sortie 2 ---
[metiers] Métiers de licence Mathématiques : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Licence Mathématiques :
Formation minimale (Onisep) pour ces métiers :
- [[m-99deedbe]] médiateur/trice scientifique (niveau d'accès au métier : bac + 3 ; sa fiche en cite 17)
- [[m-4dad1eaa]] statisticien/ne (niveau d'accès au métier : bac + 3 ; sa fiche en cite 12)
Masters compatibles avec cette licence (MESR, arrêté du 29/06/2026) : 25 dans ma base ; les 8 ci-dessous sont la formation minimale (Onisep) de métiers reliés, avec ces métiers ; les 25 sont dans l'outil suites :
- [[c-59e2efbf]] master « Actuariat » : [[m-00af357c]] actuaire ; [[m-0a889533]] gestionnaire actif/passif ; [[m-609196cd]] souscripteur/trice
- [[c-840652d6]] master « Cybersécurité » : [[m-d9f6e3dd]] analyste SOC ; [[m-a674ddea]] architecte en cybersécurité ; [[m-7f2141aa]] cryptologue ; [[m-b124ebc6]] délégué/ée à la protection des données (data protection officer) ; [[m-d155afde]] expert/e en sécurité informatique ; [[m-1bce95e6]] gestionnaire de crise cyber
- [[c-4878fca2]] master « Informatique » : [[m-07ca0abd]] administrateur/trice de logiciels de laboratoire ; [[m-5f0f3e7d]] architecte big data (mégadonnées) ; [[m-92c8a91f]] architecte des systèmes d'information ; [[m-cb2a0df1]] architecte produit industriel ; [[m-0acc45fc]] architecte web ; [[m-c18bbf6c]] chargé/e des méthodes outils et qualité en informatique ; [[m-89333247]] chef/fe de produit technique en informatique ; [[m-50e4fc6c]] chef/fe de projet informatique ; [[m-18c7ba9d]] chef/fe de projet web-mobile ; [[m-c44e2ed4]] consultant/e SaaS (logiciel à la demande) ; [[m-004fbab0]] consultant/e informatique ; [[m-64b4783e]] développeur/euse informatique ; [[m-e6323c11]] expert/e en sécurité informatique ; [[m-dfa62fd8]] formateur/trice en informatique ; [[m-e8b43956]] gestionnaire de parc informatique ; [[m-074fc45e]] informaticien/ne industriel/le ; [[m-610bf4f7]] ingénieur/e financier/ère ; [[m-8ba8e8e2]] ingénieur/e logiciel ; [[m-d144ea3a]] ingénieur/e machine learning (apprentissage automatique) ; [[m-4fc8e4a7]] ingénieur/e réalité virtuelle ; [[m-b2f60382]] ingénieur/e support ; [[m-7c1e4498]] ingénieur/e système ; [[m-956f53dc]] ingénieur/e systèmes embarqués ; [[m-31f83304]] ingénieur/e technico-commercial/e ; [[m-2c64024b]] ingénieur/e traitement de l'image ; [[m-dc30c22a]] ingénieur/e télécoms et réseaux ; [[m-755fb102]] ingénieur/e études et développement en logiciels de simulation ; [[m-1c463521]] product owner (responsable de produit numérique) ; [[m-74d4f85b]] spécialiste de l'accessibilité numérique ; [[m-ced07439]] testeur/euse en informatique ; [[m-9bbd6b56]] webmestre (administrateur/trice de site)
- [[c-4a3709a1]] master « Mathématiques » : [[m-3e4e706f]] architecte produit industriel ; [[m-ef360f26]] biostatisticien/ne ; [[m-d8cd9c60]] data scientist (experte en mégadonnées) ; [[m-f039d8fa]] ingénieur/e traitement de l'image ; [[m-f4ee11f7]] médiateur/trice scientifique ; [[m-c12f7e66]] responsable biométrie ; [[m-cf3b2f38]] statisticien/ne en analyse sensorielle
- [[c-e7c4fdac]] master « Mathématiques appliquées, statistique » : [[m-ac5090d8]] actuaire ; [[m-65e03a10]] architecte big data (mégadonnées) ; [[m-039a9a23]] biostatisticien/ne ; [[m-c96fe1c8]] chargé/e d'études média ; [[m-2676b3d1]] consultant/e web analytique ; [[m-2c3d0c6e]] data manager (gestionnaire des données) ; [[m-8960ffbb]] data scientist (experte en mégadonnées) ; [[m-47a98437]] ingénieur/e financier/ère ; [[m-6b5f2601]] responsable des produits structurés actions ; [[m-fe931367]] statisticien/ne ; [[m-edd4ef43]] statisticien/ne en analyse sensorielle ; [[m-fb8e318c]] statisticien/ne industriel/le ; [[m-9fa0cd47]] économètre statisticien/ne
- [[c-d2984fdd]] master « Mathématiques et applications » : [[m-0e5c6a41]] cryptologue ; [[m-342b491c]] data scientist (experte en mégadonnées) ; [[m-138c904d]] gestionnaire actif/passif ; [[m-cdabf6d8]] gestionnaire de crise cyber ; [[m-f96272e3]] ingénieur/e financier/ère ; [[m-82b9e826]] ingénieur/e traitement de l'image ; [[m-47a5cf47]] médiateur/trice scientifique ; [[m-a3d3cf49]] responsable biométrie ; [[m-1dcec4f6]] responsable des produits structurés actions ; [[m-803d8451]] statisticien/ne ; [[m-a62ca7ab]] statisticien/ne en analyse sensorielle ; [[m-fe05b35e]] statisticien/ne en géomarketing ; [[m-26862647]] statisticien/ne industriel/le ; [[m-7d92b6e1]] économètre statisticien/ne
- [[c-ef143d34]] master « Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS » : [[m-95556f00]] chargé/e d'études économiques ; [[m-0d8c61d8]] data manager (gestionnaire des données) ; [[m-7f0e00b5]] data scientist (experte en mégadonnées) ; [[m-9409db94]] démographe ; [[m-99f78336]] ingénieur/e financier/ère ; [[m-79ca6b44]] économètre statisticien/ne
- [[c-2cf20ffa]] master « Science des données » : [[m-35d6cb60]] data analyst (analyste de données) ; [[m-dfe5ffba]] data manager (gestionnaire des données) ; [[m-64505320]] data scientist (experte en mégadonnées) ; [[m-00f362b6]] ingénieur/e machine learning (apprentissage automatique)
Accès par étapes (dans l'ordre) :
[[e-1a6a6414]] Concours externe du CAPES, section mathématiques ; puis [[e-82f7f157]] Master M2E, mention Professeur du second degré ; puis [[m-2f8b77a7]] métier : professeur/e de maths ou de physique-chimie (voie reliée : celle des mathématiques seulement ; celle de la physique-chimie n'est pas reliée).
Le concours demande une licence (bac+3) ; la section mathématiques évalue les mathématiques.
Conditions et extraits officiels de ces étapes : appelle metiers avec le métier.
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
--- sortie 3 ---
[suites] Suites officielles de licence Mathématiques.
Libellé à reprendre pour chaque suite : « La licence [mention de licence] fait partie des licences que le ministère juge compatibles avec le master [mention de master] (liste officielle 2026). Ce n'est pas un relevé de ce que font les diplômés. »
Licence Mathématiques : 25 mentions de master compatibles.
- Informatique : 220 masters de cette mention dans ma base
- Mathématiques et applications : 95 masters de cette mention dans ma base
- Mathématiques appliquées, statistique : 25 masters de cette mention dans ma base
- Mathématiques : 16 masters de cette mention dans ma base
- Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS : 16 masters de cette mention dans ma base
- Actuariat : 9 masters de cette mention dans ma base
- Science des données : 7 masters de cette mention dans ma base
- Cybersécurité : 4 masters de cette mention dans ma base
- Approches interdisciplinaires de la recherche et de l'enseignement-AIRE : aucun master de cette mention dans ma base
- Didactique des sciences : aucun master de cette mention dans ma base
- Enseignement et éducation Conseiller principal d'éducation : aucun master de cette mention dans ma base
- Enseignement et éducation Professorat du second degré : aucun master de cette mention dans ma base
- Histoire et philosophie des sciences : aucun master de cette mention dans ma base
- Informatique et ingénierie des systèmes complexes : aucun master de cette mention dans ma base
- Informatique fondamentale et appliquée : aucun master de cette mention dans ma base
- Ingénierie des systèmes complexes : aucun master de cette mention dans ma base
- Mathématique physique : aucun master de cette mention dans ma base
- Mathématiques, données et apprentissage : aucun master de cette mention dans ma base
- Métiers de l'enseignement, de l'éducation et de la formation (MEEF), pratique et ingénierie de la formation : aucun master de cette mention dans ma base
- Science de la durabilité : aucun master de cette mention dans ma base
- Sciences cognitives : aucun master de cette mention dans ma base
- Sciences du numérique et sport : aucun master de cette mention dans ma base
- Statistique et économie du risque : aucun master de cette mention dans ma base
- Systèmes de calculs embarqués : aucun master de cette mention dans ma base
- Sécurité défense : aucun master de cette mention dans ma base
Source : MESR, arrêté du 29/06/2026 (BO ESR n° 29 du 16/07/2026), annexe : compatibilités des mentions de licence avec les mentions de master, https://www.enseignementsup-recherche.gouv.fr/sites/default/files/ensup441_annexe.ok_.pdf.pdf

## Tâche 229810ae2e

### Messages précédents

Élève : Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.
Assistant : Bonne nouvelle : une licence de maths ouvre pas mal de portes. Je te résume ce que disent les données officielles — en gardant en tête que ce sont les **conditions d'accès** aux métiers, pas ce que deviennent réellement les diplômés.

## Avec la licence seule (bac+3)

La licence Mathématiques est la formation minimale pour deux métiers de ma base : **médiateur/trice scientifique** et **statisticien/ne** (niveau d'accès bac+3 pour les deux). « Formation minimale » veut dire nécessaire, pas forcément suffisante : la fiche du métier peut demander en plus une expérience ou une spécialisation.

Cette liste se limite aux formations de ma base ; la fiche Onisep en cite d'autres.

## Avec un master

La licence Mathématiques fait partie des licences que le ministère juge compatibles avec **25 mentions de master** (liste officielle 2026). Ce n'est pas un relevé de ce que font les diplômés. Parmi celles qui débouchent sur des métiers dans ma base :

- **Données et statistiques** : le master Mathématiques appliquées, statistique mène notamment à data scientist, biostatisticien/ne, statisticien/ne industriel/le ou économètre statisticien/ne ; le master Science des données à data analyst, data manager et ingénieur/e machine learning.
- **Finance et assurance** : le master Actuariat est la formation minimale pour actuaire, gestionnaire actif/passif et souscripteur/trice.
- **Informatique et cybersécurité** : le master Informatique ouvre vers développeur/euse, chef/fe de projet informatique, ingénieur/e système, ingénieur/e machine learning… ; le master Cybersécurité vers cryptologue, analyste SOC ou architecte en cybersécurité.
- **Maths appliquées et recherche** : le master Mathématiques et applications mène entre autres à cryptologue, ingénieur/e traitement de l'image ou responsable biométrie.

## L'enseignement

Une voie bien balisée : le concours externe du CAPES section mathématiques (qui demande une licence, bac+3), puis le master M2E mention Professeur du second degré, puis le métier de professeur/e de maths.

---

En résumé : les maths mènent surtout vers la **data**, la **statistique**, la **finance**, l'**informatique** et l'**enseignement**, selon le master que tu choisis après la licence.

Tu veux que je cherche les masters maths ou info accessibles autour de Lyon, pour voir concrètement ce qui existe près de chez toi ?

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- MESR, arrêté du 29/06/2026 (BO ESR n° 29 du 16/07/2026), annexe : compatibilités des mentions de licence avec les mentions de master
- Ministère de l'Éducation nationale, devenirenseignant.gouv.fr : CAPES et master M2E (3 pages, relevé du 05/10/2026)

### Message de l'élève

Et concrètement pour devenir actuaire ?

### RÉPONSE à vérifier

Pour devenir actuaire, il te faut un niveau bac+5 [[f-4f467af1]]. Concrètement, le chemin depuis ta L1 maths :

**1. Finir ta licence de maths.** Bonne nouvelle : la licence Mathématiques figure parmi les licences que le ministère juge compatibles avec le master Actuariat [[c-59e2efbf]] — tu pourras y candidater.

**2. Un master Actuariat** (ou Mathématiques appliquées, statistique) : ce sont les deux formations minimales que cite la fiche Onisep, parmi 7 au total [[m-00af357c]] [[m-ac5090d8]].

**3. Le statut d'actuaire.** L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé : l'Ensae, Paris-Dauphine, l'Isfa de Lyon 1, l'Isup de Paris 6, Strasbourg, l'Euria de Brest, l'Essec [[f-10f26de7]]. L'Isfa est à Lyon 1 — ton université actuelle.

## Et à Lyon, concrètement

Il existe un master Actuariat à l'université Claude Bernard Lyon 1 [[mm:1601962N73AH]] : 788 candidatures lors de la campagne précédente, capacité d'accueil de 70 places pour la campagne en cours, taux d'accès de 18 % à la campagne précédente. C'est l'une des plus grosses capacités de France dans cette mention.

## Ailleurs

J'ai trouvé 13 masters dont le nom contient « Actuariat » dans ma base. Quelques exemples :
- Sorbonne Université (Paris) [[mm:1900236GVS5J]] : 1038 candidatures à la campagne précédente, 52 places, taux d'accès 15 %
- Strasbourg [[mm:1800615USYMI]] : 181 candidatures, 20 places, taux d'accès 15 %
- Le Mans [[mm:1703353WK73P]] : 288 candidatures, 35 places, taux d'accès 25 %

Petit rappel : le taux d'accès, c'est la part des candidats qui ont reçu une proposition jusqu'au rang du dernier appelé — ce n'est pas une probabilité d'être admis pour toi.

Tu veux que je lise la fiche du master Actuariat de Lyon 1 en détail, ou que je compare plusieurs masters côte à côte ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "etudiant", "niveau_actuel": "bac+1", "commune": "Lyon", "interets": ["mathématiques"], "code_insee": "69123"}
--- sortie 2 ---
[metiers] Métiers de licence Mathématiques : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Licence Mathématiques :
Formation minimale (Onisep) pour ces métiers :
- [[m-99deedbe]] médiateur/trice scientifique (niveau d'accès au métier : bac + 3 ; sa fiche en cite 17)
- [[m-4dad1eaa]] statisticien/ne (niveau d'accès au métier : bac + 3 ; sa fiche en cite 12)
Masters compatibles avec cette licence (MESR, arrêté du 29/06/2026) : 25 dans ma base ; les 8 ci-dessous sont la formation minimale (Onisep) de métiers reliés, avec ces métiers ; les 25 sont dans l'outil suites :
- [[c-59e2efbf]] master « Actuariat » : [[m-00af357c]] actuaire ; [[m-0a889533]] gestionnaire actif/passif ; [[m-609196cd]] souscripteur/trice
- [[c-840652d6]] master « Cybersécurité » : [[m-d9f6e3dd]] analyste SOC ; [[m-a674ddea]] architecte en cybersécurité ; [[m-7f2141aa]] cryptologue ; [[m-b124ebc6]] délégué/ée à la protection des données (data protection officer) ; [[m-d155afde]] expert/e en sécurité informatique ; [[m-1bce95e6]] gestionnaire de crise cyber
- [[c-4878fca2]] master « Informatique » : [[m-07ca0abd]] administrateur/trice de logiciels de laboratoire ; [[m-5f0f3e7d]] architecte big data (mégadonnées) ; [[m-92c8a91f]] architecte des systèmes d'information ; [[m-cb2a0df1]] architecte produit industriel ; [[m-0acc45fc]] architecte web ; [[m-c18bbf6c]] chargé/e des méthodes outils et qualité en informatique ; [[m-89333247]] chef/fe de produit technique en informatique ; [[m-50e4fc6c]] chef/fe de projet informatique ; [[m-18c7ba9d]] chef/fe de projet web-mobile ; [[m-c44e2ed4]] consultant/e SaaS (logiciel à la demande) ; [[m-004fbab0]] consultant/e informatique ; [[m-64b4783e]] développeur/euse informatique ; [[m-e6323c11]] expert/e en sécurité informatique ; [[m-dfa62fd8]] formateur/trice en informatique ; [[m-e8b43956]] gestionnaire de parc informatique ; [[m-074fc45e]] informaticien/ne industriel/le ; [[m-610bf4f7]] ingénieur/e financier/ère ; [[m-8ba8e8e2]] ingénieur/e logiciel ; [[m-d144ea3a]] ingénieur/e machine learning (apprentissage automatique) ; [[m-4fc8e4a7]] ingénieur/e réalité virtuelle ; [[m-b2f60382]] ingénieur/e support ; [[m-7c1e4498]] ingénieur/e système ; [[m-956f53dc]] ingénieur/e systèmes embarqués ; [[m-31f83304]] ingénieur/e technico-commercial/e ; [[m-2c64024b]] ingénieur/e traitement de l'image ; [[m-dc30c22a]] ingénieur/e télécoms et réseaux ; [[m-755fb102]] ingénieur/e études et développement en logiciels de simulation ; [[m-1c463521]] product owner (responsable de produit numérique) ; [[m-74d4f85b]] spécialiste de l'accessibilité numérique ; [[m-ced07439]] testeur/euse en informatique ; [[m-9bbd6b56]] webmestre (administrateur/trice de site)
- [[c-4a3709a1]] master « Mathématiques » : [[m-3e4e706f]] architecte produit industriel ; [[m-ef360f26]] biostatisticien/ne ; [[m-d8cd9c60]] data scientist (experte en mégadonnées) ; [[m-f039d8fa]] ingénieur/e traitement de l'image ; [[m-f4ee11f7]] médiateur/trice scientifique ; [[m-c12f7e66]] responsable biométrie ; [[m-cf3b2f38]] statisticien/ne en analyse sensorielle
- [[c-e7c4fdac]] master « Mathématiques appliquées, statistique » : [[m-ac5090d8]] actuaire ; [[m-65e03a10]] architecte big data (mégadonnées) ; [[m-039a9a23]] biostatisticien/ne ; [[m-c96fe1c8]] chargé/e d'études média ; [[m-2676b3d1]] consultant/e web analytique ; [[m-2c3d0c6e]] data manager (gestionnaire des données) ; [[m-8960ffbb]] data scientist (experte en mégadonnées) ; [[m-47a98437]] ingénieur/e financier/ère ; [[m-6b5f2601]] responsable des produits structurés actions ; [[m-fe931367]] statisticien/ne ; [[m-edd4ef43]] statisticien/ne en analyse sensorielle ; [[m-fb8e318c]] statisticien/ne industriel/le ; [[m-9fa0cd47]] économètre statisticien/ne
- [[c-d2984fdd]] master « Mathématiques et applications » : [[m-0e5c6a41]] cryptologue ; [[m-342b491c]] data scientist (experte en mégadonnées) ; [[m-138c904d]] gestionnaire actif/passif ; [[m-cdabf6d8]] gestionnaire de crise cyber ; [[m-f96272e3]] ingénieur/e financier/ère ; [[m-82b9e826]] ingénieur/e traitement de l'image ; [[m-47a5cf47]] médiateur/trice scientifique ; [[m-a3d3cf49]] responsable biométrie ; [[m-1dcec4f6]] responsable des produits structurés actions ; [[m-803d8451]] statisticien/ne ; [[m-a62ca7ab]] statisticien/ne en analyse sensorielle ; [[m-fe05b35e]] statisticien/ne en géomarketing ; [[m-26862647]] statisticien/ne industriel/le ; [[m-7d92b6e1]] économètre statisticien/ne
- [[c-ef143d34]] master « Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS » : [[m-95556f00]] chargé/e d'études économiques ; [[m-0d8c61d8]] data manager (gestionnaire des données) ; [[m-7f0e00b5]] data scientist (experte en mégadonnées) ; [[m-9409db94]] démographe ; [[m-99f78336]] ingénieur/e financier/ère ; [[m-79ca6b44]] économètre statisticien/ne
- [[c-2cf20ffa]] master « Science des données » : [[m-35d6cb60]] data analyst (analyste de données) ; [[m-dfe5ffba]] data manager (gestionnaire des données) ; [[m-64505320]] data scientist (experte en mégadonnées) ; [[m-00f362b6]] ingénieur/e machine learning (apprentissage automatique)
Accès par étapes (dans l'ordre) :
[[e-1a6a6414]] Concours externe du CAPES, section mathématiques ; puis [[e-82f7f157]] Master M2E, mention Professeur du second degré ; puis [[m-2f8b77a7]] métier : professeur/e de maths ou de physique-chimie (voie reliée : celle des mathématiques seulement ; celle de la physique-chimie n'est pas reliée).
Le concours demande une licence (bac+3) ; la section mathématiques évalue les mathématiques.
Conditions et extraits officiels de ces étapes : appelle metiers avec le métier.
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
--- sortie 3 ---
[suites] Suites officielles de licence Mathématiques.
Libellé à reprendre pour chaque suite : « La licence [mention de licence] fait partie des licences que le ministère juge compatibles avec le master [mention de master] (liste officielle 2026). Ce n'est pas un relevé de ce que font les diplômés. »
Licence Mathématiques : 25 mentions de master compatibles.
- Informatique : 220 masters de cette mention dans ma base
- Mathématiques et applications : 95 masters de cette mention dans ma base
- Mathématiques appliquées, statistique : 25 masters de cette mention dans ma base
- Mathématiques : 16 masters de cette mention dans ma base
- Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS : 16 masters de cette mention dans ma base
- Actuariat : 9 masters de cette mention dans ma base
- Science des données : 7 masters de cette mention dans ma base
- Cybersécurité : 4 masters de cette mention dans ma base
- Approches interdisciplinaires de la recherche et de l'enseignement-AIRE : aucun master de cette mention dans ma base
- Didactique des sciences : aucun master de cette mention dans ma base
- Enseignement et éducation Conseiller principal d'éducation : aucun master de cette mention dans ma base
- Enseignement et éducation Professorat du second degré : aucun master de cette mention dans ma base
- Histoire et philosophie des sciences : aucun master de cette mention dans ma base
- Informatique et ingénierie des systèmes complexes : aucun master de cette mention dans ma base
- Informatique fondamentale et appliquée : aucun master de cette mention dans ma base
- Ingénierie des systèmes complexes : aucun master de cette mention dans ma base
- Mathématique physique : aucun master de cette mention dans ma base
- Mathématiques, données et apprentissage : aucun master de cette mention dans ma base
- Métiers de l'enseignement, de l'éducation et de la formation (MEEF), pratique et ingénierie de la formation : aucun master de cette mention dans ma base
- Science de la durabilité : aucun master de cette mention dans ma base
- Sciences cognitives : aucun master de cette mention dans ma base
- Sciences du numérique et sport : aucun master de cette mention dans ma base
- Statistique et économie du risque : aucun master de cette mention dans ma base
- Systèmes de calculs embarqués : aucun master de cette mention dans ma base
- Sécurité défense : aucun master de cette mention dans ma base
Source : MESR, arrêté du 29/06/2026 (BO ESR n° 29 du 16/07/2026), annexe : compatibilités des mentions de licence avec les mentions de master, https://www.enseignementsup-recherche.gouv.fr/sites/default/files/ensup441_annexe.ok_.pdf.pdf
--- sortie 4 ---
[metiers] Métier : actuaire.
[[f-4f467af1]] niveau d'accès au métier (fiche Onisep) : bac + 5 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 7 formations minimales, dont 2 dans ma base ; liste limitée :
- [[m-00af357c]] master « Actuariat » (9 formations de cette mention dans ma base)
- [[m-ac5090d8]] master « Mathématiques appliquées, statistique » (25 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Actuariat » (l'arrêté cite 10 licences compatibles, dont 5 dans ma base ; liste limitée) : [[c-a7bc8039]] « Economie » ; [[c-dc5e8bfd]] « Economie et gestion » ; [[c-f5399b04]] « Economie, mathématiques » ; [[c-89446b3f]] « Informatique, mathématiques » ; [[c-59e2efbf]] « Mathématiques »
- master « Mathématiques appliquées, statistique » (l'arrêté cite 12 licences compatibles, dont 9 dans ma base ; liste limitée) : [[c-7a254b0d]] « Economie » ; [[c-9a9def9e]] « Economie et gestion » ; [[c-26b53117]] « Economie, mathématiques » ; [[c-c47da3ca]] « Informatique, mathématiques » ; [[c-e7c4fdac]] « Mathématiques » ; [[c-2ad9395d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-1733ac6e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-ce7f10ad]] « Mathématiques, physique, chimie, informatique » ; [[c-d7a965e6]] « Mathématiques, sciences de la vie »
[[f-10f26de7]] voie d'accès (texte de la fiche Onisep) : « L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé à l'Institut : l'Ensae (École nationale de la statistique et de l'administration économique) ; l'Université Paris-Dauphine ; l'Isfa (Institut de science financière et d'assurances) de Lyon 1 ; l'Isup (Institut de statistiques) de Paris 6 ; l'université de Strasbourg 1 ; l'Euria (Euro-Institut d'actuariat) de Brest ; l'Essec (École supérieure des sciences économiques et commerciales), qui propose à ses élèves une filière actuariat-assurance en partenariat avec l'Isup et le collège des Ingénieurs. D'autres établissements préparent au métier d'actuaire en formation initiale, notamment l'Iriaf (Institut des risques industriels, assurantiels et financiers) de Poitiers, l'IMA (Institut de mathématiques appliquées) de l'UCO d'Angers, etc. Niveau bac + 5 Diplôme d'actuaire Diplôme de statisticien mention actuariat Master mention actuariat ; mention mathématiques appliquées, statistiques ; mention finance. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 5 ---
[chercher_masters] Filtres appliqués : {"session": "2025", "mention_contient": "Actuariat"}
13 formation(s) trouvée(s)
- [mm:1501354GXU15] MATHEMATIQUES ET APPLICATIONS - M1 Ingénierie Statistique, Actuariat et Data science (ISADS) (PR1221) | Université Paris-Saclay | Versailles : Nombre de candidatures lors de la campagne précédente : 856 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 18 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 8 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1501693AC6M3] ACTUARIAT | Université Gustave Eiffel | MARNE-LA-VALLÉE CEDEX : Nombre de candidatures lors de la campagne précédente : 712 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 20 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : non disponible (campagne précédente, relevé du 2026-09-25, la fiche publique n'affiche pas ce chiffre pour ce master)
- [mm:1601962N73AH] ACTUARIAT | Université Claude Bernard - Lyon 1 | Lyon : Nombre de candidatures lors de la campagne précédente : 788 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 70 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 18 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1602453XIGN6] MATHEMATIQUES APPLIQUEES, STATISTIQUE - Ingénierie des risques économiques et financiers - Finance, Actuariat, Economic Risks and Data Science | Université de Bordeaux | Pessac : Nombre de candidatures lors de la campagne précédente : 706 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 25 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 8 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1701990PLUI6] ACTUARIAT - Actuariat et Ingénierie Mathématique pour l'Assurance et la Finance | Université de Rouen Normandie | Saint-Étienne-du-Rouvray : Nombre de candidatures lors de la campagne précédente : 298 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 24 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 35 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1702292T5RGM] MATHEMATIQUES ET INFORMATIQUE APPLIQUEES AUX SCIENCES HUMAINES ET SOCIALES -MIASHS - Ingénierie de la donnée et actuariat-finance en  formation initiale | Facultés libres de l'Ouest | Angers : Nombre de candidatures lors de la campagne précédente : 59 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 10 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 64 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1702292TH74M] MATHEMATIQUES ET INFORMATIQUE APPLIQUEES AUX SCIENCES HUMAINES ET SOCIALES -MIASHS - Ingénierie de la donnée et actuariat-finance en alternance | Facultés libres de l'Ouest | Angers : Nombre de candidatures lors de la campagne précédente : 243 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 25 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : non disponible (campagne précédente, relevé du 2026-09-25, la fiche publique n'affiche pas ce chiffre pour ce master)
- [mm:1702707U6ADZ] ACTUARIAT | Université de Bretagne Occidentale | Brest : Nombre de candidatures lors de la campagne précédente : 322 candidatures (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Capacité d'accueil : non disponible (master absent de MonMaster 2026 : capacité de la campagne 2025 (open data) en 2025) ; 30 places (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Taux d'accès : 12 % (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2)
- [mm:1703353WK73P] ACTUARIAT | Le Mans Université | Le Mans : Nombre de candidatures lors de la campagne précédente : 288 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 35 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 25 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1800330J63DA] ACTUARIAT - SARADS | Université de Poitiers | Niort : Nombre de candidatures lors de la campagne précédente : 361 candidatures (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Capacité d'accueil : non disponible (master absent de MonMaster 2026 : capacité de la campagne 2025 (open data) en 2025) ; 6 places (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Taux d'accès : non disponible (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, taux d'accès non affiché pour un master en alternance (règle de la page))
- [mm:1800330JW8FP] ACTUARIAT - SARADS | Université de Poitiers | Niort : Nombre de candidatures lors de la campagne précédente : 421 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 20 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 23 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1800615USYMI] ACTUARIAT | Université de Strasbourg | Strasbourg : Nombre de candidatures lors de la campagne précédente : 181 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 20 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 15 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1900236GVS5J] ACTUARIAT | Sorbonne Université | Paris : Nombre de candidatures lors de la campagne précédente : 1038 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 52 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 15 % (campagne précédente, relevé du 2026-09-25, S1)
Sources : S1 Fiches publiques MonMaster (API publique de la fiche), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-mon_master, session 2025
