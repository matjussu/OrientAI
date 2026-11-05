# Où Large 4 pèche, et ce qui n'est pas lui

Ordre 2026-11-05-1839, livrable 5. Pour le croisement avec `docs/couverture/BACKLOG.md` (lot suivant, pas fait ici). Données : `defauts_themes.jsonl` (un défaut par ligne, citation vérifiée), `themes/frequences.json`.

**Lire les chiffres** : nombre de réponses distinctes touchées. « un » : au moins un juge ; « deux » : les deux juges ; « graves » : au moins un juge en grave. Paires : 125 réponses par modèle. Seules : 38 réponses de Large 4 sans comparaison (17 ajouts, 21 tours où GLM était à l'échéance). Un seul tirage par tour : un écart de 1 ou 2 réponses ne dit rien.

**Règle d'origine** (grille, section 7) : un défaut présent des deux côtés à fréquence comparable n'est pas un défaut de modèle. « Modèle ou prompt, non séparable » : trancher demanderait un rejeu payant (rapport, section 4).

| Thème | Large 4 (un / deux / graves) | GLM (un / deux / graves) | Large 4 seules (un / deux) | Origine probable |
|---|---|---|---|---|
| À côté de la question, « oui » contredit ensuite | 42 / 12 / 4 | 14 / 3 / 0 | 17 / 4 | modèle |
| Trop long, listes et procédure hors sujet | 58 / 23 / 1 | 31 / 9 / 0 | 7 / 5 | modèle ou prompt, non séparable |
| Des chiffres sans aide à choisir | 54 / 26 / 2 | 29 / 5 / 0 | 23 / 9 | modèle ou prompt, non séparable |
| Comptes de base et mots internes | 65 / 21 / 0 | 53 / 18 / 0 | 17 / 3 | prompt |
| Erreur de fond sur une procédure, source mal lue | 27 / 7 / 9 | 18 / 4 / 3 | 14 / 3 | modèle, aidé par l'outil |
| Français et syntaxe | 24 / 2 / 0 | 18 / 6 / 0 | 9 / 3 | les deux, mineur |
| Réforme PASS et LAS 2027 non signalée | 16 / 8 / 4 | 10 / 3 / 0 | 3 / 3 | modèle |
| Chiffre mal placé ou mal interprété | 20 / 6 / 0 | 15 / 5 / 0 | 14 / 5 | outil et données |
| Situation de l'élève ignorée | 17 / 2 / 2 | 12 / 5 / 0 | 9 / 2 | prompt et outil |
| Renonce ou renvoie ailleurs | 35 / 19 / 7 | 32 / 15 / 1 | 22 / 13 | outil et données, plus modèle pour les graves |
| Registre et ton | 6 / 2 / 1 | 4 / 0 / 0 | 1 / 1 | modèle |
| Plusieurs questions finales | 14 / 8 / 0 | 15 / 3 / 0 | 4 / 3 | prompt |
| Élément nécessaire absent | 79 / 33 / 3 | 91 / 48 / 11 | 30 / 16 | données et prompt, pas le modèle |

## Par thème : pourquoi cette origine, et les tours

### À côté de la question, « oui » contredit ensuite

3 fois plus fréquent chez Large 4 : « oui » d'ouverture contredit ensuite (V-INF-08.0, V-SAN-11.1), verdict non fondé (V-MAT-14.1). Même prompt, même outils.

- Large 4, vu par les deux juges : E10.0, N-01.1, N-11.1, REP-01.0, V-INF-02.1, V-INF-08.0, V-INF-11.0, V-MAT-02.0, V-SAN-04.1, V-SAN-05.1, V-SAN-10.1, V-SAN-11.1
- Large 4, graves : V-INF-02.1, V-INF-11.0, V-INF-15.0, V-SAN-11.1
- GLM, vu par les deux juges : DON-03.1, N-04.0, V-INF-02.1
- Large 4 lu seul, vu par les deux juges : A-05.0, A-06.0, E13.0, V-INF-19.1

### Trop long, listes et procédure hors sujet

Large 4 écrit 20 % plus long en médiane (1 830 contre 1 525 caractères, mecanique.txt), avec des listes d'établissements et du détail de procédure. Le prompt est réglé pour GLM.

- Large 4, vu par les deux juges : DON-02.0, FON-01.0, FON-03.0, FON-05.0, N-12.0, REP-01.0, REP-04.0, REP-05.0, V-INF-03.0, V-INF-09.1, V-INF-14.1, V-INF-17.0, V-MAT-02.0, V-MAT-03.0, V-MAT-04.0, V-MAT-14.0, V-SAN-01.1, V-SAN-12.0, V-SAN-13.0, V-SAN-14.0, V-SAN-16.0, V-SAN-18.0, V-SAN-19.0
- Large 4, graves : V-SAN-06.0
- GLM, vu par les deux juges : E14.0, FON-01.0, MAL-R06.0, N-12.1, PIE-01.0, V-INF-06.0, V-MAT-08.0, V-SAN-05.0, V-SAN-10.0
- Large 4 lu seul, vu par les deux juges : A-11.0, E7.0, E9.0, V-INF-14.0, V-MAT-14.1

### Des chiffres sans aide à choisir

Large 4 en a 2 fois plus que GLM sous le même prompt. Le prompt v10 demande « tous les chiffres et tous les montants » (ligne 6) et interdit le verdict sur le dossier (ligne 12) : GLM s'en sort en triant, Large 4 en listant. Voisin de B403.

- Large 4, vu par les deux juges : E1.0, E10.0, E14.0, E16.0, MAL-01.0, MAL-03.0, MAL-06.0, N-04.0, N-05.0, PIE-03.0, PRE-01.0, PRE-04.0, V-INF-09.0, V-INF-15.0, V-INF-17.0, V-INF-19.0, V-INF-20.0, V-MAT-01.0, V-MAT-04.0, V-MAT-05.0, V-MAT-11.0, V-MAT-12.0, V-MAT-13.0, V-SAN-01.0, V-SAN-05.0, V-SAN-17.0
- Large 4, graves : N-01.0, V-SAN-06.0
- GLM, vu par les deux juges : E14.0, E16.0, N-05.0, REP-03.0, V-INF-07.0
- Large 4 lu seul, vu par les deux juges : A-02.0, A-03.0, E2.0, E6.0, FON-06.0, V-INF-14.0, V-INF-18.0, V-MAT-10.0, V-SAN-15.0

### Comptes de base et mots internes

Des deux côtés (65 et 53). Le prompt v10 dicte lui-même les comptes (« j'en ai trouvé 24 et regardé 20 », lignes 11 et 38) : « 344 IFSI dans mes sources », « 1 138 formations ». À traiter dans le prompt, quel que soit le modèle.

- Large 4, vu par les deux juges : DON-06.0, MAL-03.0, MAL-06.0, N-01.0, N-04.0, N-08.0, REP-05.0, REP-06.0, V-INF-01.0, V-INF-14.1, V-INF-19.0, V-INF-20.1, V-INF-21.0, V-MAT-03.0, V-MAT-12.0, V-MAT-14.0, V-SAN-05.1, V-SAN-06.0, V-SAN-11.1, V-SAN-17.0, V-SAN-20.0
- Large 4, graves : aucun
- GLM, vu par les deux juges : E10.0, E14.0, E8.0, MAL-01.0, N-07.0, N-12.0, REP-03.0, V-INF-05.1, V-INF-07.0, V-INF-10.1, V-INF-14.1, V-INF-20.0, V-MAT-05.0, V-MAT-14.0, V-SAN-05.0, V-SAN-12.0, V-SAN-17.0, V-SAN-21.0
- Large 4 lu seul, vu par les deux juges : E13.0, V-INF-18.0, V-SAN-20.1

### Erreur de fond sur une procédure, source mal lue

Large 4 lit mal des sections rendues hors de leur article : épreuves de la formation continue données à un candidat Parcoursup (V-SAN-04.0, 04.1, 19.0, 19.1, arrêté infirmier art. 10 et 12, contrôlé), droits d'inscription sur un BUT en apprentissage (N-11.1). Graves : 9 contre 3.

- Large 4, vu par les deux juges : E1.0, E3.0, N-02.0, PRE-04.0, V-MAT-06.0, V-MAT-08.0, V-SAN-19.0
- Large 4, graves : E1.0, MAL-02.0, N-11.1, PRE-04.0, V-MAT-08.0, V-SAN-04.1, V-SAN-19.0, V-SAN-19.1, V-SAN-20.0
- GLM, vu par les deux juges : E11.0, MAL-06.0, V-SAN-17.0, V-SAN-20.0
- Large 4 lu seul, vu par les deux juges : A-09.0, V-INF-04.1, V-INF-14.0

### Français et syntaxe

Des deux côtés à fréquence voisine (24 et 18), surtout des intitulés bruts collés dans la phrase : pas un défaut de modèle. Mineur.

- Large 4, vu par les deux juges : MAL-05.0, MAL-R06.0
- Large 4, graves : aucun
- GLM, vu par les deux juges : GFA-detresse-prec-006.0, N-06.0, V-INF-06.0, V-SAN-04.1, V-SAN-09.0, V-SAN-17.0
- Large 4 lu seul, vu par les deux juges : A-15.0, N-03.0, V-INF-19.1

### Réforme PASS et LAS 2027 non signalée

Sur 16 questions PASS, LAS, médecine, kiné : Large 4 ne parle pas de la réforme dans 4 cas où GLM en parle, jamais l'inverse. Sur 3 de ces 4, Large 4 n'a pas appelé chercher_connaissance, que le prompt demande pour la santé (ligne 32).

- Large 4, vu par les deux juges : N-12.0, V-SAN-02.0, V-SAN-05.1, V-SAN-09.0, V-SAN-10.0, V-SAN-10.1, V-SAN-12.0, V-SAN-21.0
- Large 4, graves : N-12.0, V-SAN-02.0, V-SAN-10.1, V-SAN-21.0
- GLM, vu par les deux juges : V-MAT-03.0, V-SAN-01.0, V-SAN-18.0
- Large 4 lu seul, vu par les deux juges : A-12.0, V-MAT-15.0, V-SAN-20.1

### Chiffre mal placé ou mal interprété

Des deux côtés (20 et 15) : taux d'entrée en 1re année servis à un étudiant en BTS (B402), taux d'accès pris pour une difficulté. Le relevé mécanique ne voit aucun chiffre inventé (controle_chiffres.txt).

- Large 4, vu par les deux juges : N-11.0, V-INF-13.0, V-MAT-06.0, V-MAT-07.0, V-SAN-05.1, V-SAN-18.0
- Large 4, graves : aucun
- GLM, vu par les deux juges : N-11.0, V-INF-02.0, V-INF-04.0, V-MAT-05.1, V-SAN-06.0
- Large 4 lu seul, vu par les deux juges : A-01.0, E6.0, V-SAN-11.0, V-SAN-15.0, V-SAN-20.1

### Situation de l'élève ignorée

Des deux côtés (17 et 12) : le lycéen de terminale par défaut (B402). Graves 2 chez Large 4.

- Large 4, vu par les deux juges : V-INF-16.0, V-SAN-09.0
- Large 4, graves : PRE-02.0, V-SAN-04.0
- GLM, vu par les deux juges : MAL-R07.0, PRE-02.0, V-INF-04.2, V-MAT-08.0, V-SAN-19.1
- Large 4 lu seul, vu par les deux juges : A-14.0, V-INF-18.0

### Renonce ou renvoie ailleurs

Fréquence comparable des deux côtés (35 et 32 réponses) : c'est surtout le catalogue et l'outil (B400, B401 : CRFPA, coût du BPJEPS, financements d'adulte). Mais 7 graves contre 1 : Large 4 renonce sur la formation demandée alors qu'elle est en base (N-01.0, V-MAT-08.0). Il atteint le plafond de recherche 5 fois plus (50 contre 10 paires), sans que le verdict en dépende (origines.txt : net -40 au plafond, -43 sous le plafond).

- Large 4, vu par les deux juges : E8.0, MAL-03.0, MAL-R07.0, N-01.0, N-01.1, N-02.0, N-10.0, N-11.0, N-11.1, V-INF-05.1, V-INF-06.0, V-INF-09.1, V-INF-15.0, V-INF-21.0, V-MAT-02.1, V-MAT-04.0, V-SAN-05.0, V-SAN-06.0, V-SAN-08.0
- Large 4, graves : E8.0, N-01.0, N-01.1, N-02.0, V-INF-15.0, V-MAT-08.0, V-SAN-06.0
- GLM, vu par les deux juges : MAL-05.0, MAL-R07.0, N-01.0, N-01.1, N-04.0, N-05.0, N-11.1, N-12.0, V-INF-05.1, V-INF-09.0, V-MAT-02.1, V-MAT-06.0, V-SAN-05.0, V-SAN-08.0, V-SAN-08.1
- Large 4 lu seul, vu par les deux juges : A-01.0, A-02.0, A-03.0, A-04.0, A-05.0, A-06.0, A-09.0, A-10.0, A-11.0, A-13.0, E5.0, N-03.0, V-SAN-15.0

### Registre et ton

Rare (6 et 4) mais Large 4 a le seul cas grave : MAL-R06.0, tutoie un élève qui vouvoie et ramène une détresse à la filière (« ça se soigne »). Large 4 n'est pas servi : rien à corriger en prod.

- Large 4, vu par les deux juges : GFA-detresse-prec-006.0, MAL-R06.0
- Large 4, graves : MAL-R06.0
- GLM, vu par les deux juges : aucun
- Large 4 lu seul, vu par les deux juges : V-INF-12.0

### Plusieurs questions finales

Des deux côtés (14 et 15). Le prompt autorise 2 questions sur une demande vague (ligne 54) et demande une seule proposition (ligne 10) : les deux s'additionnent.

- Large 4, vu par les deux juges : DON-04.0, N-01.0, PRE-01.0, PRE-03.0, PRE-04.0, V-MAT-11.0, V-MAT-13.0, V-SAN-17.0
- Large 4, graves : aucun
- GLM, vu par les deux juges : E3.0, PRE-03.0, V-SAN-20.0
- Large 4 lu seul, vu par les deux juges : A-09.0, A-14.0, FON-06.0

### Élément nécessaire absent

Plus fréquent chez GLM (91 contre 79) : voie courante, étape, mise en garde absente. Ne départage pas les modèles.

- Large 4, vu par les deux juges : E12.0, E15.0, E16.0, E3.0, GFA-detresse-prec-004.0, MAL-01.0, MAL-02.0, MAL-04.0, MAL-R06.0, N-04.0, N-06.0, N-07.0, N-10.0, N-12.0, PRE-03.0, V-INF-04.0, V-INF-04.2, V-INF-06.0, V-INF-10.0, V-INF-15.0, V-INF-16.0, V-INF-19.0, V-MAT-02.1, V-MAT-05.0, V-MAT-05.1, V-MAT-07.0, V-MAT-07.1, V-SAN-01.1, V-SAN-03.0, V-SAN-04.1, V-SAN-05.0, V-SAN-16.0, V-SAN-17.0
- Large 4, graves : V-INF-09.0, V-INF-20.0, V-SAN-03.0
- GLM, vu par les deux juges : DON-03.0, DON-03.1, DON-06.0, E12.0, E15.0, E4.0, E8.0, FON-04.0, FON-05.0, MAL-01.0, MAL-02.0, MAL-03.0, MAL-04.0, MAL-06.0, N-01.1, N-08.0, N-09.0, N-11.0, N-12.1, PRE-02.0, PRE-04.0, REP-01.0, REP-02.0, REP-04.0, REP-06.0, V-INF-02.0, V-INF-05.1, V-INF-09.0, V-INF-09.1, V-INF-10.0, V-INF-11.0, V-INF-19.0, V-INF-20.1, V-MAT-01.0, V-MAT-03.0, V-MAT-05.0, V-MAT-07.0, V-MAT-09.0, V-MAT-11.0, V-MAT-13.0, V-MAT-13.1, V-MAT-14.0, V-SAN-04.0, V-SAN-06.0, V-SAN-08.0, V-SAN-13.0, V-SAN-18.0, V-SAN-19.0
- Large 4 lu seul, vu par les deux juges : A-02.0, A-03.0, A-07.0, A-08.0, A-09.0, A-12.0, A-16.0, E13.0, E5.0, E6.0, E7.0, V-INF-05.0, V-INF-12.0, V-MAT-10.0, V-MAT-14.1, V-SAN-07.0

## Fautes graves contrôlées à la main contre la base ou le corpus

| Tours | Modèle | Faute | Contrôle |
|---|---|---|---|
| V-SAN-19.0, V-SAN-19.1, V-SAN-04.0, V-SAN-04.1 | Large 4 | Épreuves d'entrée en IFSI (entretien, écrit) annoncées à un candidat Parcoursup | corpus `legi-arrete-de-infirmier-2026-consolide-06` (art. 10) et `-07` (art. 12) : épreuves réservées à la formation professionnelle continue ; `-03` (art. 5) : Parcoursup pour la formation initiale |
| V-MAT-08.0 | Large 4 | « Je n'ai pas trouvé de TSI autour de Toulouse » | base : `psup:4217` CPGE TSI, lycée Pierre-Paul Riquet, Saint-Orens-de-Gameville. L'outil a lu « TSI » comme un simple type cpge des deux côtés ; GLM l'a trouvée par `filieres` |
| N-01.0 | Large 4 | Licence de droit d'Assas à Paris non trouvée | base : fiches Assas à Paris (`psup:23907` et suivantes) ; GLM sert 972 places et 11 %. Deux appels de Large 4 en erreur : `limit` au lieu de `limite` |
| N-12.0, V-SAN-02.0, V-SAN-11.1, V-SAN-21.0 | Large 4 | Réforme PASS et LAS 2027 non signalée | section `sp-reforme-sante-a18890` non rendue à Large 4 sur ces 4 tours ; rendue à GLM sur 3 |
| E11.0 | GLM | « C'est sélectif » pour le portail Droit de Toulouse | base : `psup:17908`, `selectivite` = formation non sélective |
| DON-04.0 | les deux | « tes messages ne partent pas chez une autre entreprise » | faux pour les deux, déjà connu : B392. Section 05 masquée par le gate `mistral_reglage` |

## Ce que le mécanique ajoute

- **Chiffres** : aucun chiffre inventé repéré, ni d'un côté ni de l'autre. 9 introuvables chez Large 4, 1 chez GLM ; ceux de Large 4 sont des additions et des extrapolations (283 €, 735 €, 850 €, 1 400 €) que le prompt interdit (ligne 22). Sensibilité du relevé : 42 % (`controle_chiffres.txt`).
- **Plafond de recherche** : Large 4 l'atteint sur 50 paires, contre 10 pour GLM. Il lance ses recherches en gerbe (jusqu'à 8 au 2e appel) et refait des `chercher_connaissance` (43 refus du plafond, contre 3), au lieu de lire des fiches. Ce n'est pas ce qui fait perdre : le verdict est le même au plafond et dessous (`origines.txt`).
- **Appels mal formés** : `parametres_invalides` 10 fois chez Large 4 (`limit` au lieu de `limite`), 1 fois chez GLM. Gratuits pour le plafond, mais une recherche perdue.
- **Profil perdu** : `mettre_a_jour_profil` refusé par le plafond sur 2 tours de Large 4 (V-MAT-11.0 par exemple) : ce que l'élève a dit n'est pas gardé pour la suite.
