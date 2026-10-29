# Sonde de l'appel qui pose les jetons : rapport (29/10, Claudette 2)

Décision de Matteo 13790, relayée par Jarvis. Règle : `REGLE.md` de ce dossier (sections 1 à 3, avenant section 4).
Mesures :
- `sonde.jsonl` et `sonde.log` : les 12 appels du passage 2 ;
- `sonde_passage1_effort_non_envoye.jsonl` : le passage 1 ;
- `relecture_controle_corrige.json` : la relecture finale, hors ligne.

Code : `src/v2/pose_jetons.py`. Rien sur la prod : remis à Jarvis pour Matteo.

## 1. L'essentiel

| | glm-5.3, effort « low » (HTTP brut) | mistral-small-3.2-24b (SDK) |
|---|---|---|
| Durée, médiane (min à max) | **10,6 s** (8,3 à 20,6) | **8,6 s** (4,7 à 11,7) |
| Jetons de raisonnement | 0 à 635 par appel | aucun |
| Sorties rejetées (texte changé) | **0 sur 6** | **2 sur 6** |
| Jetons posés, sur les chiffres adossés des sorties acceptées | **92 sur 111** (83 %) | **21 sur 69** (30 %) |
| Jetons écartés seuls (leur nombre v8 reste) | 3 | 0 |
| Paires discordantes après relecture | 0 | 0 |
| Coût, 6 appels | 0,0928 USD (tarif de glm-5.3 du dépôt) | 0,0807 USD au plus (borne au tarif de glm ; le vrai tarif n'est pas dans le dépôt, la page de Scaleway refuse la lecture automatique) |

- **Dépense totale** : 0,204026 USD à la borne, passage 1 compris (0,030530), sous le plafond de 0,30.
- **Recommandation, pour l'éclaireur** : glm-5.3 « low ». Il tient les trois seuils de la règle :
  - 0 rejet ;
  - 10,6 s de médiane, sous 12 s ;
  - aucune paire discordante qui soit une erreur de l'appel.
- **mistral-small est plus rapide**, mais il change le texte 2 fois sur 6 (une parenthèse ajoutée, un marqueur
  `[[psup:…]]` remplacé par un jeton) et ne désigne que 30 % des chiffres. Un chiffre non désigné reste un chiffre v8,
  sous le vérificateur d'aujourd'hui : avec lui, la voie (b) apporterait peu.
- **Réserve qui compte** : le contrôle a été corrigé en lisant ces mêmes 12 sorties (section 3). Les chiffres ci-dessus
  sont donc ceux d'un instrument ajusté sur ses propres données. Le juge reste l'éclaireur sur des tours neufs.

## 2. Passage 1 : l'arrêt sur l'artefact, et B296

- Le 1er appel (glm-5.3 sur V-INF-02.0) a raisonné 4 000 jetons sur 4 000, sans texte. La sonde s'est arrêtée seule.
- Cause, mesurée hors ligne : le SDK Mistral jette `reasoning_effort="low"` sans erreur. Il n'envoie que `none` et
  `high`.
- Le repli L3 de la prod (`REPLI_EFFORT = "low"`) n'a donc jamais été envoyé : le banc L3 du 26/10 a mesuré un repli sans
  effort réduit. BACKLOG B296.
- Passage 2 : glm-5.3 en HTTP brut, avec un témoin qui vérifie, avant tout appel, que `reasoning_effort: low` est dans le
  corps envoyé. En « low » réellement envoyé, glm raisonne 0 à 635 jetons, contre 4 000 et plus sans le réglage.

## 3. Ce que la relecture a corrigé dans le contrôle (0 USD, tests à l'appui)

Sur les sorties du passage 2, le contrôle de `260e55ed` rejetait 5 sorties de glm sur 6, et 3 de mistral-small. La
lecture, jeton par jeton, a trouvé deux défauts de **mon instrument** et une **règle trop sévère** :

1. **Zone du modèle plus large que le nombre** :
   - le modèle remplace « 540 candidats » ou « taux d'accès 51 % » en bloc ;
   - le texte servi étant reconstruit depuis l'entrée, cette zone ne change rien à ce qui est servi, pourvu qu'elle
     contienne exactement un nombre (hors années nues) ;
   - le code ne remplace alors que ce nombre ; une zone à 0 ou à 2 nombres écarte le jeton.
2. **Modificateurs** :
   - « plus de 8 sur 10 » pour 87 %, « un peu moins d'1 sur 2 » pour 44 %, « un peu plus d'1 sur 2 » pour 54 % sont des
     phrases justes ;
   - le contrôle ignorait le sens de « plus de » et ne lisait pas l'élision « d' ». Il les lit maintenant, qu'ils soient
     dans la zone ou juste avant ; le mot reste dans le texte servi ;
   - fraction coupée (« 3 candidats sur [[…]] ») : lue entière dans l'entrée.
3. **Un jeton fautif ne rejette plus la sortie** :
   - un seul jeton ambigu rejetait 17 jetons justes ;
   - un jeton invalide, ambigu ou sans nombre est écarté seul ; son nombre v8 reste, sous le vérificateur d'aujourd'hui ;
   - le rejet complet reste pour un texte changé, un jeton d'une autre forme, ou des jetons accolés.
4. **Liste des valeurs** : deux notions au même nom court (« Accès des terminales (générale) » et « (technologique) »)
   étaient confondues, d'où 2 jetons « ambigus » de glm. La liste garde maintenant le libellé complet en cas de
   collision ; c'est mesurable seulement sur des appels neufs.

**Une lecture fausse de ma part, corrigée avant ce rapport** :
- j'avais d'abord classé une discordance (« 1 sur 2 ») comme une vraie erreur de l'appel ;
- je l'avais lue à la première occurrence de « 1 sur 2 » dans le texte, celle de Guer ;
- à sa vraie position, c'est « un peu moins d'1 sur 2 » pour 44 %, juste (point 2).
- Sur ces 6 réponses, la concordance n'a donc **trouvé aucune vraie paire fausse**. Son effet sur une vraie erreur
  n'est mesuré que par le témoin fabriqué (Saint-Charles, `tests/test_pose_jetons.py`).

## 4. Pour l'éclaireur (sur go)

- **Candidat** : glm-5.3 « low », par un client qui envoie vraiment le réglage (B296). Le module reste agnostique ;
  c'est le client de l'appelant qui change.
- **Avant** :
  - intégrer l'appel à la place de la réécriture pour les chiffres (`docs/chiffres/CONCEPTION-voie-b.md`, section 4) ;
  - relever les empreintes ;
  - ajouter le contrôle d'artefacts du 1er tour (jetons posés et rendus dans la trace).
- **Ce qu'il dira, que la sonde ne dit pas** :
  - le taux de rejet et de jetons écartés sur des tours neufs, avec l'instrument figé avant ;
  - le gain de durée du tour, en ajoutant l'appel (environ 10 s) et en retirant les réécritures dues aux chiffres ;
  - si une vraie paire fausse de la v8 ressort.
