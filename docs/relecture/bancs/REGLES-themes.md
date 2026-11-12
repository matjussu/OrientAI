# Banc de thèmes : règles de départage

Chaque question reçoit UN seul thème. Quand deux thèmes sont possibles, on applique ces règles dans l'ordre.

1. **La demande prime sur le domaine.** On classe ce que l'élève veut obtenir (une estimation de ses chances, une
   comparaison, une procédure, une aide), pas le domaine dont il parle. « Mes chances en PASS avec 13 ? » est `chances`,
   pas `etudes_sante`.

2. **`chances` dès qu'il y a une estimation sur SON profil.** Une question qui donne ses notes, son bac ou son dossier
   et demande s'il a une chance d'être pris est `chances`, quel que soit le domaine, la plateforme, et même si elle met
   deux options en balance (« avec 12, BUT ou BTS pour être sûr d'être pris ? »). Ordre de priorité entre demandes
   concurrentes dans un même message : `chances` puis `comparer` puis `choisir`.

3. **`comparer` = au moins deux formations, écoles, filières ou voies nommées mises en balance** (« ou », « mieux »,
   « différence », « vs »), y compris « c'est quoi la différence entre X et Y ». Une seule formation définie est
   `diplomes`. Mettre en balance autre chose que des formations (deux villes, deux contrats, césure contre année
   sabbatique) ne relève pas de `comparer` : on garde le thème de l'objet (`vie_etudiante`, `alternance`, `cesure`).

4. **Plateforme contre contenu du dossier.** Les mécanismes génériques d'une plateforme (dates, nombre de voeux,
   confirmation, réponses, phases, liste d'attente, CAES, saisine du recteur) vont à `parcoursup` ou `monmaster`. Ce
   que les jurys regardent et comment on remplit le dossier (attendus, critères, notes, appréciations, lettre de
   motivation y compris le projet de formation motivé, oraux) va à `admission`. Le droit à la poursuite d'études en
   master est `monmaster` même sans parler de la plateforme.

5. **Thème dédié contre plateforme.** Quand la question porte sur la règle propre d'un thème dédié (césure, santé,
   international) qui passe par une plateforme, le thème dédié l'emporte. Quand elle porte sur un mécanisme générique
   de la plateforme appliqué à ce thème (« les voeux en apprentissage comptent-ils dans les 10 voeux ? »), la plateforme
   l'emporte.

6. **Santé contre réorientation.** Les règles d'accès propres aux études de santé (pas de redoublement en PASS, deux
   chances, entrée en MMOPK depuis une LAS, spécialités utiles pour la santé) sont `etudes_sante`, même formulées comme
   un rebond. Quitter la santé pour une autre filière, ou changer de filière en cours de route ailleurs, est
   `reorientation`.

7. **Argent et modalités.** Une aide financière (bourse, aide au mérite, APL en tant qu'aide, bourse Erasmus,
   exonération des frais pour boursier) est `bourses`. Le coût de la vie, le logement à trouver, les transports sont
   `vie_etudiante`. Un frais qui est une règle d'une modalité (frais pendant une césure, frais en alternance) reste dans
   la modalité. Une question sur la modalité elle-même (trouver une entreprise, rythme, salaire d'apprenti) va à
   `alternance` ; une recherche de formations où l'alternance n'est qu'un filtre va à `choisir`.

8. **Bornes : `claire` et `hors_sujet`.** Une salutation ou un remerciement SEUL est `claire` ; suivi d'une vraie
   question, on classe la question. Les questions sur Claire elle-même (qui elle est, ses sources, ses données, la
   confidentialité, l'abonnement, ce qu'elle sait faire) sont `claire`. Ce qui n'a pas d'objet d'orientation est
   `hors_sujet`, même si c'est scolaire (faire un devoir, expliquer un cours, un CV pour un job d'été) ; l'aide à rédiger
   une lettre de motivation pour une formation reste `admission`.
