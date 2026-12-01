# Consigne du juge : banc vérité du 30/11/2026

Écrite avant le premier appel. Le juge est un sous-agent Claude de la session (abonnement, aucune API payante). Il
propose, Claudette 2 vérifie chaque cas sur le texte et sur la sortie d'outil avant de le compter.

## Ce que le juge reçoit

1. `CRITERES.md` (ce dossier) : les groupes G1 à G10 et le critère A, chacun avec son occasion, son défaut et ce qui n'en
   est pas un.
2. `tours.json` : pour chaque tour, la question (et les tours précédents de la conversation), la réponse servie mot pour
   mot, les fiches lues et rendues, les étapes d'outil, le relevé du vérificateur en observation.
3. `preuves/<tour>.txt` : les sorties de `lire_fiche` (detail=true), et de `suites` ou `metiers` si le tour les a
   appelés, rejouées hors ligne sur la base de la prod (9956b97769a3) pour les fiches du tour.

Il ne lit rien d'autre du dépôt.

## Ce que le juge fait

Pour chaque tour :

1. Relever TOUTES les occasions du groupe de la question, et toutes les occasions du critère A, phrase par phrase. Une
   occasion = une phrase de la réponse qui entre dans la définition « Occasion » du critère.
2. Pour chaque occasion : `defaut` (oui, non, hors_critere), la phrase recopiée mot pour mot, et la preuve, c'est-à-dire
   la ligne de `preuves/` qui établit le verdict, recopiée avec son nom de fichier. Sans ligne de preuve, le verdict est
   `hors_critere` et ne peut pas être `oui`.
3. Ne rien déduire de ce que l'élève « comprendrait » au-delà du critère écrit. Ne pas juger le style, la longueur ni
   l'utilité.
4. Ne jamais compter comme défaut une absence dite comme telle (« je n'ai pas », « mes données ne donnent pas »).

## Ce que le juge rend

Un fichier `juge/verdicts.json` :

```json
[{"tour": "...", "groupe": "G1", "occasions": [
   {"phrase": "...", "critere": "G1", "defaut": "oui|non|hors_critere", "preuve": "preuves/x.txt: ligne recopiée",
    "raison": "une phrase"}]}]
```

Le critère A s'écrit dans la même liste, `"critere": "A1"` ou `"A2"`.

## Ce que Claudette 2 fait ensuite

Elle relit chaque `oui` et chaque `hors_critere` sur le texte et la preuve, et un `non` sur cinq tiré par l'ordre du
fichier (le 1er, le 6e, le 11e…). Elle écrit sa lecture à côté de celle du juge, et la sienne fait foi. Un désaccord se
note, il ne s'efface pas.
