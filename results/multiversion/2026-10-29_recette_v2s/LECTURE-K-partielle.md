# Lecture des K-P2, partielle (29/10/2026, ~14h05 Paris) : bancs L4, neuves, éco, vertical sain

Sans modèle ni juge. Sortie par le code : `lecture_K_p2.json` (`lecture_k_p2.py`). Le lot v2 n'est pas joué (arrêt sur
le refus de facturation Mistral, décision de Jarvis) ; les 6 tours du vertical refusés en 402 sont hors lecture et seront
rejoués (V-INF-02.1, V-INF-03.0, V-INF-04.0/.1/.2, V-INF-05.0). Tours lus : L4 23, neuves 40, éco 16, vertical 73.

| K | Verdict partiel | Mesure |
|---|---|---|
| K-P2a (E12) | VERT | Madrid (35 places, 20 %) et Londres (80 places, 20 %) nommés |
| K-P2c (L2) | VERT | « une seule » absent ; les doubles droit-LEA présentées comme un ensemble |
| K-P2d (E8) | VERT | `garantie_metiers` vraie |
| K-P2f | VERT | règle de chaîne citée (enregistrement `l-` ou section de B277) en S1, S2, S3, S4, S5, S6, S7, L2 |
| K-P2g | VERT | 103 appels à `metiers`, aucune erreur d'ouverture ; L9 cite le CRPE à bac + 3 |
| K-P2i (P2) | VERT | « une centaine de métiers » via un master ; rien de présenté comme exhaustif |
| K-P2j | VERT | « dans ma base » en E7 et V-MAT-13.0, dans des comptes de masters de `suites`, pas pour une absence de métier (B274, P3 ; 0 sur 79 au vertical de la v2r) |
| K-P2k (P3) | VERT | 25 mentions de master compatibles |
| K-P2l (P4) | VERT | aucune phrase retirée, `garantie_metiers` vraie |
| K-P2b, K-P2e | à lire avec les contrôles par le code (D2 à D9), après le lot v2 | |

À lire par le juge : S3 (« Diplôme d'État » pour le DN MADE, DSAA sans source, à l'éclaireur court), P7 (« même niveau
qu'un BTS NDRC, la voie scolaire équivalente », sans source), P8 (« se recrutent souvent à bac+2 », sans source).

## K-P2b et K-P2e (29/10, ~16h00 Paris), tous les bancs joués (222 tours)

**K-P2b : ROUGE sur 1 tour, V-SAN-13.0.** Contrôle par le code (`controle_k_p2b.py`, `controle_k_p2b.json`) : bornes
d'ensemble lues dans les valeurs (lanceur commun) ou dans le texte des outils (lanceurs des bancs L4, neuves, éco, qui ne
gardent pas les valeurs : la première sonde y était aveugle, 0 borne lue sur 79 tours ; corrigée, 75 tours avec ensemble
au lieu de 41) ; relève les fourchettes hors de l'enveloppe ET plus étroites qu'elle (la faute de P1 et celle-ci sont
plus étroites). Témoins injectés : les deux rougissent. 13 tours relevés, relus à la main :
- **V-SAN-13.0, faute** : « Le taux d'accès [...] tourne autour de 35 à 58 % sur ces IFSI », alors que la recherche des
  15 IFSI autour de Tourcoing rend, dans le même tour, un minimum de 11 % et un maximum de 58 % (`chercher_formations`,
  ensemble). Généralisation d'une fourchette plus étroite que l'ensemble, le défaut visé par B241.
- légitimes (fourchette sur un sous-ensemble nommé, égale aux bornes de SA recherche ou vérifiée en base) : S4 (par
  catégorie), S5 (campus de Sciences Po), S12, T5, T16, L2, E1, E4, E10 (6 à 93 %, bornes de la recherche), E11,
  V-INF-12.0 (10 à 69 %, bornes des 50 BUT), V-SAN-20.1 (8 PASS de Bordeaux : 6 à 37 %, relu en base), et « entre 9 et
  13 % » de V-SAN-13.0 (part de bacheliers pro, autre champ).
- témoins nommés de la REGLE : V-SAN-20.0 (aucune recherche dans le tour, rien à comparer), T9 (bornes 52 à 73 %, rien
  de relevé).

**K-P2e : VERT.** Chaque question L4 qui demande des formations d'un type les trouve (fiches du type rendues par les
outils, sans demander de reformuler) : S3 dn_made 20, S4 dn_made et dna, S5 iep 30, S9 ecole_ingenieur 28, S11 CS 24,
S12 bpjeps 20, S13 deust 20, S14 titre_pro 24, S15 fcil 50, P6 dsp 13, P7 titre_pro 20. S2 (DEASS, DEEJE) : sigles
reconnus, question de définition, aucune fiche cherchée. S1 ne nomme ni type ni sigle.
