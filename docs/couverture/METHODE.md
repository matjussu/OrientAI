# Méthode des lots de couverture (décision de Matteo 11897, 08/10/2026)

S'applique à tout lot de couverture à partir du prochain (prépas). Décision tracée côté vault :
`08-Decisions/2026-10-08-orientai-test-acces-et-banc-eclaireur.md`.

## Ce qui l'a motivée, mesuré

- Rebanc B16/B17 du 08/10 : les métiers des certificats de spécialisation n'étaient atteints que par l'identifiant de
  la fiche. La mention « certificat de spécialisation cybersécurité » était refusée par `metiers` (T54), et la
  recherche par intitulé rendait 0 sur 43 (T101). Les deux défauts d'accès n'ont été vus qu'au banc payant.
- Mini rebanc de la suite (`b16_b17/RAPPORT-suite-rebanc.md`, C) : une fausse absence d'un CS (P3 M2.1), parce que le
  type `autre` n'est pas filtrable (BACKLOG B26) ; et la durée d'un CS jamais demandée à `metiers` (B30).

## Règle 1 : test d'accès, gratuit, avant tout code

Pour chaque nouveau type de formation du lot, chaque outil d'accès est appelé hors ligne, sur la base du lot, avec les
mots d'un élève :

- outils : `metiers`, `chercher_formations`, `trouver_formation`, `lire_fiche` ;
- formulations, au moins : le nom complet, le sigle, « c'est quoi X », « X ça mène où ».

Le résultat est un tableau **type x outil x formulation** dans la conception du lot, avec pour chaque case la sortie
(trouvé, refusé, 0, autre fiche). **Une case rouge bloque le code** du lot jusqu'à ce qu'elle soit corrigée ou
explicitement acceptée.

## Règle 2 : banc éclaireur avant le grand banc

Les questions neuves du lot sont jouées une fois (de l'ordre de 0,15 USD, sur go) avant le grand banc. Un défaut du lot
trouvé à l'éclaireur est corrigé avant le grand banc, pas après.
