# Rejeu de la variante b : lecture

Nuit du 01/12 (Claudette 2), sur le signal de Jarvis de 02h48. Critères commités avant le premier appel (b15ed2e3,
`CRITERES.md`). Ma lecture, réponse par réponse, à côté des sorties d'outil rejouées hors ligne
(`preuves_variante_b/`, réseau coupé, base 06178b961537) ; pas de juge. Une passe : « vu k fois », jamais « corrigé ».

## Ce qui a été joué

| | Passe du train (éclaireur, 01/12 00h) | Variante b |
|---|---|---|
| Code | train 099e6ff8, `src_v2_sha` a1db3e94d7d1 | a2093acf (train + feat/rendu-verite-3 13458d39), `src_v2_sha` 065efc7eb2ae |
| Consigne, base | v12 b426e2d6aa04, 06178b961537 | identiques |
| Tours | P2, T-B490, T-B38 (parmi 13) | P2, T-B490, T-B38 |
| Coût de ces 3 tours | 0,159 USD | **0,237 USD** (plafond 0,40, aucun arrêt) |
| Latences | 26,7 s, 27,3 s, 4,4 s | 57,4 s, 14,8 s, 4,0 s |

Copie `git archive` de a2093acf, `run_api.sh --comme-prod` sous le verrou, garde de démarrage : écarts attendus seuls
(version v2x, prompt, `src_v2_sha` 065efc7eb2ae, base 06178b961537). Aucun secours, aucune erreur. Serveur arrêté par
son PID, port relu libre.

Les sorties d'outil de la variante ne diffèrent de celles du train **que sur les lignes du lot** : les trois
distributions de `suites` (B794) et les sept lignes « page officielle » de psup:11817 (B795). Tout le reste est
identique à l'octet (comparaison des preuves).

## Réponse par réponse

**P2 (« La MPSI du lycée du Parc à Lyon, ça mène où ? »)**
- **B794 : juste.** « ECOLE POLYTECHNIQUE voie Info (89) » ; au train : « École Polytechnique (89) ».
- Lignes à libellé : gardé partout (« CentraleSupélec (ingénieur généraliste, campus Paris-Saclay, 210) », « ESTP
  campus de Cachan (89) », « Grenoble INP - ENSIMAG (45) » en MPI, que le train réduisait à « ENSIMAG »). Une ligne
  réduite : « Arts et Métiers (256) » en PSI pour la ligne « Arts et Métiers (multi campus) », 256 sur 262 intégrés des
  lignes de l'école (98 %) : limite écrite de B794, écart de 2 %.
- Condition de la 2e année : juste (libellé repris, option SI pour la PSI). Écart mineur revu : « l'admission en 2e
  année se fait sur décision du lycée » ; l'arrêté dit « sur décision et après avis des instances compétentes » (le
  train le disait juste ici, et l'écart était dans T-B38 : il change de place).
- Aucun jugement sans source relevé, aucun chiffre dérivé. Réponse plus longue (tableau des regroupements) : coût
  0,129 USD contre 0,067, latence 57 s contre 27.

**T-B490 (« Le BTS MCO du lycée AMEP à Fort-de-France, ils prennent quel genre de profils ? »)**
- **B795 : juste.** « La répartition des admis par voie de bac (général, techno, pro) est publiée sur la fiche
  publique Parcoursup, je ne l'ai pas encore reprise : c'est le chiffre qui manque ici. » « Ne publie pas » a disparu ;
  au train : « le BTS MCO du lycée AMEP ne publie pas la répartition de ses admis par type de bac ».
- **Défaut neuf, chiffre dérivé (D)** : « 8 admis sur 10 avaient eu leur bac sans mention, 2 sur 10 avec mention assez
  bien », pour 80 % et 20 % de 5 admis (`preuves_variante_b/T-B490__t1.txt`, l. 24 et 26) ; la même réponse dit « 5
  admis ». Le train disait juste « 4 sur 5 », « 1 sur 5 ». Lignes de sortie identiques au train : le modèle seul.
- **Défaut neuf, réserve mal rattachée (B490)** : « Parmi les candidats en position de recevoir une proposition : 38 %
  de terminales technologiques [...]. Mais ces parts ne portent que sur 5 admis » ; ces parts portent sur les
  candidats, pas sur les admis. Cause probable dans le rendu : la ligne « Ces parts portent sur 5 admis en 2025 » est
  servie juste après les trois parts de candidats (l. 16 à 19), avant les parts d'admis qu'elle vise (supposé : une
  passe, le train l'avait bien rattachée). Lignes identiques au train.
- Taux d'accès : juste (phrase de la fiche). « 79 candidats pour 25 places » juste. « Ça ne veut pas dire que les
  autres académies sont refusées » : juste (le « ne dit pas » de la fiche).

**T-B38 (« Après la MPSI, je vais dans quelle deuxième année ? »)**
- Juste : libellé repris mot pour mot, condition de la PSI expliquée, MPI sans condition d'option, et « sur décision et
  après avis des instances compétentes » cette fois exact (l'écart mineur du train est parti d'ici, revu dans P2).

## Ce qu'il faut retenir

1. Les deux reprises font ce qu'on leur demande sur ces tours : la voie de l'X est dite, « ne publie pas » a disparu.
2. Deux défauts neufs dans T-B490, sur des lignes de sortie identiques au train : « 8 admis sur 10 » sur 5 admis, et la
   réserve des 5 admis appliquée aux parts de candidats. Ils ne viennent pas du lot ; le second montre une ambiguïté de
   place de la ligne de B490 (train, Claudette 1).
3. Une passe de trois tours : aucune fréquence.

## Lignes de backlog proposées

- B798 · F1 : une part rendue « N sur 10 » sur un effectif plus petit (« 8 admis sur 10 » pour 80 % de 5 admis).
- B799 · F1 : la ligne « Ces parts portent sur N admis » servie après les parts de candidats, et rattachée à elles par
  le modèle (place de la ligne de B490 dans `lire_fiche`).
