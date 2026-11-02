# Rejeu à 210 s : règle écrite AVANT tout appel payant

Ordre 2026-11-02-1710, décision de Matteo 14054 et 14056. Budget : environ 3 USD, **plafond 4 USD** (go 14056). **Rien n'est
lancé sans le go de Jarvis après lecture de cette règle.**

## Question

Les tours qui ont dépassé 120 s finissent-ils avec la limite haute, en combien de temps, et la réponse est-elle bonne ?

## Ce qui est joué

**15 tours** : les 14 de la recette v2t passés à l'échéance (`trace.echeance`, 14 sur 143 : V-INF-04.1, 05.0, 12.0, 14.0,
18.0, 19.1 ; V-SAN-07.0, 11.0, 15.0, 20.1 ; V-MAT-10.0, 14.1, 15.0 ; FON-06.0), plus V-INF-06.0, échéance du bras prod de
l'éclaireur A du 02/11 absente de la recette. V-MAT-15.0 et V-INF-05.0 sont dans les deux.

Les 4 tours 1 jouent d'abord leur tour 0 (4 tours de contexte, payés, hors de la lecture), avec la réponse de CE rejeu dans
l'historique, pas celle de la recette.

**Configuration** : image de la tête, serveur local, flux réel de la route. `ORIENTIA_VERIFICATEUR=observation`,
`ORIENTIA_ECHEANCE_S=210`, `ORIENTIA_CERVEAU=scaleway`, `ORIENTIA_DATE_FIGEE=2026-10-13` (celle de la recette), base v2t en
lecture seule. Tour par tour, un seul à la fois. Clés passées par nom, depuis `railway run`.

## Coût

Bras prod de l'éclaireur A, Scaleway : 0,130 USD par tour en moyenne (1,5604 pour 12 ; `PROTOTYPE-A.md`). 19 tours x 0,13 =
2,5 USD ; ces tours sont les plus longs, donc environ 3 USD. **Estimé, non mesuré.** Garde : avant chaque tour, arrêt si
total + 0,30 USD (majorant repris du rejeu v2t) dépasse 4 USD. La garde peut donc arrêter avant la fin : les tours non joués
seront dits.

## Arrêts automatiques

1. Avant chaque tour : `/health` égal aux empreintes attendues, cerveau Scaleway avec secours, `silence_s` conforme, mode
   `observation`, échéance 210, sans anomalie. Un écart arrête avant de payer.
2. **Après le premier tour** (règle 13779) : relecture de `tours.json` et de la ligne de journal. Arrêt si la réponse, les
   événements, le coût, les fournisseurs, la référence, ou dans le journal `appels`, `garde_rendu`, `echeance_s` à 210 et
   `verificateur` en observation manquent. Témoin de ce contrôle joué avant le premier appel
   (`temoin_controle_artefacts.txt` : rouge sur un tour vidé, sans sa ligne de journal, ou journal d'une autre échéance).
3. 3 tours de suite sans `done` : panne, arrêt.

## Ce qui est mesuré

Par tour, comparé à ce qui était servi : finit-il sans secours, durée, coût, fournisseur de chaque appel (une bascule chez
Mistral est rapportée telle quelle), garanties et relevés du vérificateur. **Réponses côte à côte** dans `COTE-A-COTE.md`,
relues une par une par moi : la réponse répond-elle, ses chiffres sont-ils ceux des fiches, est-elle meilleure que ce qui
était servi. Les relevés du vérificateur sont une mesure, pas un verdict.

## Règle de lecture, écrite avant la mesure

Sur les 15 tours :
- **Tient** : au moins 12 finissent sans secours sous 210 s, et la relecture ne trouve pas plus de défauts de fond que dans ce
  qui était servi. Recommandation : 210 s.
- **Ne tient pas assez** : moins de 12 finissent. Je rapporte la distribution des durées, sans proposer de monter au-dessus
  de 230 s (plafond de la chaîne), et Matteo décide.
- Un tour qui passe de « liste de chiffres » à une réponse fausse compte contre, quelle que soit sa durée : il sera nommé.

## Ce que ce rejeu ne mesure pas

- **Échantillon biaisé par construction** : ce sont les tours les plus longs, pas un trafic. Ni médiane ni taux d'échéance de
  la prod ne s'en déduisent.
- **Chez Scaleway contre Mistral** : 14 des 15 références viennent de la recette, servie par Mistral, souvent plus lent
  (27,2 s contre 48,7 s de médiane au banc du 20/10). Un tour qui finit ici aurait peut-être fini à 120 s chez Scaleway. Le
  rejeu ne prouve donc pas que c'est la limite haute qui le sauve ; la durée mesurée le dira tour par tour (sous ou au-dessus
  de 120 s).
- **Un seul tirage par question**, modèle non déterministe.
- **Le relais Vercel** : le rejeu passe par la route du moteur, pas par le site.
- Pas de juge : ma seule lecture.
