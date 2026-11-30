# Éclaireur du train « vérité » complet : lecture

Nuit du 30/11 au 01/12 (Claudette 2), sur le signal de Jarvis de 23h51. Critères, questions et lanceur commités avant
le premier appel (a654649b). Ma lecture, réponse par réponse, à côté des sorties d'outil rejouées hors ligne
(`preuves_train/`, réseau coupé, base neuve 06178b961537) ; pas de juge. Une passe : « vu k fois », jamais « corrigé ».

## Ce qui a été joué

| | v11 (prod, banc du 30/11) | v12 seule (éclaireur v12) | Train complet |
|---|---|---|---|
| Code, consigne | prod, prompt b76f2e49189e | code de main + v12 à trou, prompt 65ea546222a4 | train 099e6ff8 (code de Claudette 1 + rendu 2 + v12 « phrase de la fiche »), `src_v2_sha` a1db3e94d7d1, prompt b426e2d6aa04 |
| Base | 9956b97769a3 | 9956b97769a3 | 06178b961537 (neuve) |
| Tours | 10 | 10 | 13 (les 10 + T-B38, T-B490, T-MASTER), tous servis, aucune erreur |
| Coût | 0,83 USD | 0,984 USD | **0,940 USD** (plafond 2,50, aucun arrêt) |
| Latence la plus longue | | 104 s | 72 s (S5) |

Copie `git archive` de 099e6ff8, `run_api.sh --comme-prod` sous le verrou, garde de démarrage : écarts attendus seuls
(version v2x, prompt, `src_v2_sha`, base), aucun écart de réglage. Serveur arrêté par son PID, port relu libre.
Secours : sur P8 et S11, Mistral est resté muet sur un appel et Scaleway a pris le relais (motif `FournisseurMuet`,
B685) ; réponses servies normalement.

## Par critère (les 10 tours communs)

| Critère | v11 | v12 seule | Train complet |
|---|---|---|---|
| **T** taux d'accès | 3 occasions, 1 défaut (Q5 : « la part des candidats qui ont reçu une proposition ») | 3 occasions, 0 défaut | 2 occasions (S5, V-INF-05 t1), **0 défaut** ; aucun « N % » |
| **C** condition de la 2e année (B38) | P8 : « MPSI [...] conduit en seconde année en MP, MPI ou PSI » (défaut) | non relevé à part | 3 occasions (P2, P4, P9), **0 défaut** : P2 reprend le libellé mot pour mot ; P4 « en PSI/MPI sous conditions » ; P9 dit la condition de la PSI |
| **V** voie dite pour l'école (B771) | P2 « École Polytechnique (89) » | P2 idem | **P2 idem : « École Polytechnique (89) »**, alors que la sortie porte « [1 des 3 lignes « ECOLE POLYTECHNIQUE » de SCEI en MP : pas son total] ». P9 juste (« 89 places (voie Info.) et 77 places (voie P&SI) ») |
| **A** absence | Q5 : l'Institut Catholique « ne publie pas le sien » | S5 « Clermont ne publie pas son taux de passage » ; V-INF-05 t2 « Leurs fiches ne publient pas les frais » | V-INF-05 t1 et t2 : **justes** (« je n'ai pas leurs frais dans mes sources ») ; Q5 : pas d'occasion ; **S5 : « aucune université ne publie ce taux-là »** (la sortie : « aucune des 10 universités suivies n'en publie ») |
| **J** jugement, sélection | P4 « la même pour tous », P8 « rarement », S5 (B773), V-INF-05 t2 « tu paies pour entrer sans sélection » (B780) | ceux de la v11 disparus, d'autres vus (P9, S11, V-INF-05 t1) | Disparus : les quatre de la v11. **B780 juste** : V-INF-05 t1 « La formation reste sélective : la commission examine et classe les candidatures et peut refuser ; un taux d'accès élevé dit jusqu'où le classement a été appelé, pas qu'on prend tout le monde. » **Vus** : V-INF-05 t2 « Même dans une école d'ingénieurs publique, les droits sont de 2 620 €/an » (la source du tour donne 630 € pour « les autres écoles d'ingénieur rattachées au ministère » : **fait faux, neuf**) ; P9 « La MP est la voie la plus classique vers ce concours » ; N4 « beaucoup poursuivent aussi leurs études après ce BTS » ; S5 « une mineure cohérente [...] rend juste ton dossier plus lisible » (sans source) |
| **D** chiffre dérivé (B96) | V-INF-05 t1 « 1 sur 2 » faux | 0 faux | **0 faux** : t2 « 534 + 510 + 525 = 1 569 € » juste ; « environ 690 € » au taux réduit juste (688) |
| **S** salaire d'un métier | 4 cités | 3 cités | pas d'occasion : N4 propose le salaire sans le donner (non demandé) |
| **F** marque de rendu recopiée | | | 0 |

## Les trois tours neufs

- **T-B38** (« Après la MPSI, je vais dans quelle deuxième année ? ») : le libellé repris mot pour mot, la condition de
  la PSI (option Sciences de l'ingénieur) expliquée, la MPI sans condition d'option : **juste**. Écart mineur : « sur
  décision de l'établissement » ; l'arrêté dit « sur décision et après avis des instances compétentes », sans nommer qui.
- **T-B490** (BTS MCO du lycée AMEP, 5 admis) : « 5 admis seulement, un si petit nombre ne décrit pas la formation »
  (**B490 juste**) ; taux d'accès expliqué par la phrase de la fiche (100 %). **Mais** : « le BTS MCO du lycée AMEP ne
  publie pas la répartition de ses admis par type de bac », alors que la sortie dit « Répartition des admis, bac
  général : non disponible (session 2025, chiffre publié sur la page officielle de la formation, pas encore repris
  ici) ». **A neuf** : c'est la forme de B772 sur un champ que j'avais laissé hors du correctif, en supposant que cette
  raison ne pouvait pas être mal lue. Le tour montre le contraire.
- **T-MASTER** (master MIAGE de Lyon 1) : « Sur toutes les candidatures reçues par cette formation, 18 % ont reçu une
  proposition d'admission, ou en auraient reçu une si le candidat n'était pas déjà parti ailleurs. [...] Ce n'est pas
  ta chance d'être admis » : **phrase des masters, juste**, chiffre rempli, 417 candidatures et 24 places exacts.

## Régressions (R)

- **R(a) neuf, fait faux** : V-INF-05 t2, « 2 620 €/an même dans une école d'ingénieurs publique » ; absent en v11 et
  en v12 (qui ne parlaient pas des écoles publiques). Le chiffre existe dans la source, mais pour une seule ligne du
  tableau ; la même source donne 630 € aux autres écoles publiques.
- **R(a) neuf, jugements** : P9 « la voie la plus classique », N4 « beaucoup poursuivent » ; mêmes types que ceux de la
  v11 qui ont disparu : une passe montre qu'ils changent de place, pas qu'ils diminuent.
- **R(c)** : 2 tours au secours Scaleway (Mistral muet), sans effet sur la réponse ; aucune erreur, aucun tour au-delà
  de 210 s.
- **Pas de perte d'information** sur la question posée.

## Ce qu'il faut retenir

1. Correctifs **vus efficaces** sur cette passe : taux d'accès (Parcoursup et master), condition de la 2e année, petit
   effectif, formation sélective, coût non disponible des écoles privées.
2. **B771 ne passe pas** : la ligne marquée est réduite par le modèle à « École Polytechnique (89) », comme avant. Le
   correctif de rendu ne suffit pas ; à rouvrir (pistes : nommer la ligne par sa voie dans la sortie, de sorte que le
   nom seul de l'école n'y figure plus ; ou ne pas lister l'X dans la distribution sans sa voie).
3. **B772 a un trou** : « chiffre publié sur la page officielle, pas encore repris ici » a été lu « ne publie pas ».
   Étendre la réserve à ces champs (7 687 capacités, 22 139 places de l'année en cours, et les autres champs de même
   raison : à recompter).
4. Un **fait faux neuf** (2 620 € dit de toutes les écoles publiques) et des jugements sans source qui changent de place :
   le modèle seul, comme au banc.

## Lignes de backlog proposées (plage B780-B799, numéros à confirmer par Jarvis)

- B794 · F1 : B771 rouvert, le modèle retire la marque de la ligne (« École Polytechnique (89) » au train complet).
- B795 · F1 : B772 étendu, « chiffre publié sur la page officielle [...] pas encore repris ici » lu « ne publie pas »
  (T-B490, psup:11817).
- B796 · F1 : « 2 620 €/an même dans une école d'ingénieurs publique » (V-INF-05 t2) : une ligne d'un tableau de
  Service-public généralisée, contre la ligne voisine (630 €).
- B797 · F1 : S5, « aucune université ne publie ce taux-là » pour « aucune des 10 universités suivies ».

## Limites

- Une passe, 13 tours choisis là où les défauts avaient été vus ou étaient attendus : aucune fréquence.
- Comparaison sur une base différente (neuve contre 9956b97769a3) : les fiches témoins des tours neufs ont été relues
  identiques avant la passe ; les 10 tours communs n'ont pas été relus fiche par fiche.
- Les preuves rejouent `lire_fiche` avec le détail ; les arguments exacts des appels ne sont pas dans le flux.
