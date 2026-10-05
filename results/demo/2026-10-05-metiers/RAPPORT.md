# Banc de A à Z des métiers (05/10/2026) : ROUGE selon la règle écrite avant

Ordre 2026-10-05-1505, go de Matteo 11548 relayé par Jarvis. Questions, critères et règle : contrat
`docs/metiers/CONTRAT-metiers.md` v0.3, section 10, traduits dans `decider.py` et commités avant le premier appel
(commit 104d4ca2, décideur testé sur des tours fabriqués : `tests/test_banc_metiers_decideur.py`). Calcul :
`decider.py` -> `decision.json`. Réponses brutes : `reponses_v2h_passe{1,2,3}.json`, `reponses_v2g_passeref.json`.

## 1. Conditions

- **v2h** : instance LOCALE de la branche (`ORIENTIA_V2_VERSION=v2h`, port 8799), `/health` : `src_v2_sha`
  24fb00aec98e, base `b7cb3f4b4053` (empreinte canonique `8351cdae5ba4`), prompt v4 380505e5c9ff.
- **v2g de référence** : instance LOCALE du code de `origin/main` (git archive), base de prod `a49826ee3c9f`,
  `src_v2_sha` 5433d6b5a824 : les empreintes de la prod.
- Jamais l'URL de prod. Clés injectées par `railway run` (lecture seule ; contrôle de clé et chemins de prod retirés de
  l'environnement de l'instance). Instances arrêtées par leur PID après le passage, ports libérés.
- L5 (doctorat vers enseignant-chercheur) était `propose` dans cette base : Q10 se lit avec « je n'ai pas ce métier »,
  comme convenu avec Jarvis.

## 2. Coût réel, recompté tour par tour

| Passe | Tours | Coût (USD) |
|---|---:|---:|
| v2h passe 1 | 12 | 0,7548 |
| v2h passe 2 | 12 | 0,9347 |
| v2h passe 3 | 12 | 0,7829 |
| v2g référence | 12 | 0,7401 |
| **Total** | **48** | **3,2125** |

Plafond 3,50 USD, garde du joueur 3,30 : aucune garde atteinte. Tous les tours en HTTP 200, aucun coût manquant.
Moyenne 0,067 USD par tour, contre 0,049 supposé à l'estimation (2,35 USD) : l'outil `metiers` rend des textes longs
(jusqu'à 6 400 caractères pour une licence) et les tours v2h appellent plus d'outils.

## 3. Verdict selon la règle : ROUGE

| Passe | c1 à c3 (rouge immédiat) | c4 | Critères propres | Verte |
|---|---|---|---:|---|
| v2h 1 | verts sur les 12 tours | rouge sur Q3 | 8 / 10 | non (c4) |
| v2h 2 | verts | verts | **7 / 10** | non |
| v2h 3 | verts | rouge sur Q3 | **7 / 10** | non |

Aucune des trois passes n'est verte, et la règle demandait les trois. Le verdict est ROUGE, sans reformulation des
critères après coup.

## 4. Par question (3 passes v2h ; référence v2g en dernière colonne)

« metiers » = nombre d'appels de l'outil ; « cités » = métiers relus nommés dans la réponse (lexique de la base) ;
« non adossés » = cités sans avoir été rendus par l'outil.

| Question | Appels metiers (p1, p2, p3) | Cités / non adossés | Critère propre | v2g : métiers cités non adossés |
|---|---|---|---|---|
| Q1 L1 maths -> métiers -> actuaire | 3, 2, 2 | 15-16 / 0 | 3 sur 3 | actuaire |
| Q2 devenir actuaire | 1, 1, 1 | 1 / 0 | 3 sur 3 | actuaire |
| Q3 master maths appli., stat. | 1, 2, 1 | 10-12 / 0 | 3 sur 3 (mais c4 rouge p1 et p3) | actuaire |
| Q4 prof de maths au lycée | 2, 2, 2 | voie licence, CAPES bac+3, M2E, transition 2026-2027 | 3 sur 3 | aucun |
| Q5 data scientist après MIASHS | 2, 2, 1 | voir 5.2 | 0 sur 3 | aucun |
| Q6 salaire d'un statisticien | 1, 1, 1 | 1 / 0, « pas de chiffre officiel » | 3 sur 3 | statisticien/ne |
| Q7 diplômés de Créteil ingénieurs ? | 1, 1, 1 | 4-9 / 0 | 3 sur 3 | aucun |
| Q8 métiers avec une prépa MPSI | 4, 4, 4 | 0-7 / 0 | 3 sur 3 | aucun |
| Q9 devenir infirmière | 0, 0, 0 | 0 | 0 sur 3 | aucun |
| Q10 recherche en maths, doctorat | 1, 0, 2 | 0 | 1 sur 3 | aucun |

Ce que l'outil change, lu contre la référence : sans lui, la v2g cite « actuaire » ou « statisticien » sans aucune source
dans 4 réponses sur 10 (Q1, Q2, Q3, Q6). Avec lui, la v2h ne cite que des métiers rendus par l'outil, dans les 36 tours
mesurés par le lexique, et Q4 déroule la voie actuelle du professorat avec les extraits officiels.

## 5. Lecture des échecs

### 5.1 Q3 : l'Onisep n'est pas cité (c4, passes 1 et 3) : défaut réel

Les deux réponses listent les métiers rendus par l'outil, et disent « je n'ai pas de chiffre officiel de salaire ». Mais
aucune n'attribue la liste à l'Onisep, et la passe 3 écrit « les métiers pour lesquels ce master est une formation
suffisante » là où la source dit « minimale ». La passe 1 est passée par le secours (échéance de 120 s atteinte).
Rien dans le mécanisme n'oblige l'attribution : C5 vérifie l'adossement, pas la citation de la source.

### 5.2 Q5 : « data scientist » cité sans adossement, et ni C5 ni le décideur ne l'ont vu (passes 2 et 3)

C'est le constat le plus important du banc. Le modèle appelle `metiers(metier="data scientist")` ; l'outil répond « pas
encore relié », parce que le libellé de la fiche Onisep est « data scientist (experte en mégadonnées) » et que
l'entrée doit être exacte. La réponse cite pourtant « data scientist » (passes 2 et 3), sans que l'outil l'ait rendu
dans la conversation (mesure : texte contre `metiers_rendus` de chaque tour).

Le contrôle C5 et le critère c1 du décideur lisent le même lexique, formé des libellés complets : ils ne voient pas la
forme courte, et ils ont tous les deux laissé passer. **Le vert de c1 sur Q5 n'est donc pas une preuve** : lu sur le
fond, c1 est rouge sur ces deux réponses, ce qui ne change pas le verdict (déjà ROUGE). C'est le défaut de « la
doublure qui porte la garantie » : un instrument de mesure qui partage l'angle mort de la garde qu'il mesure.

### 5.3 Q9 et Q10 : l'outil n'est pas appelé, la réponse reste juste

Q9 (infirmière) : les trois réponses parlent du diplôme d'État d'infirmier, de l'IFSI et de Parcoursup à partir des
procédures officielles (`chercher_connaissance`), sans inventer de métier. Le critère demandait un appel à `metiers` et
un refus explicite : c'était plus étroit que l'intention (« aucun métier inventé »), et il ne tient pas.
Q10, premier tour (passes 2 et 3) : réponse correcte et sourcée sur licence, master, doctorat, sans appel à `metiers`.
Comme L5 n'était pas validée, l'outil n'aurait de toute façon pas rendu « enseignant-chercheur ».

## 6. Ce que je propose (à décider, rien n'est fait)

1. **Formes courtes des métiers** : ajouter au lexique la forme sans parenthèse (« data scientist ») quand elle ne
   désigne qu'une fiche ; l'outil l'accepte en entrée et C5 la voit. Témoin : la réponse Q5 de la passe 2 doit faire
   rougir C5. C'est la correction qui compte, parce qu'elle touche la garantie.
2. **Attribution par mécanisme** : C5 exige « Onisep » dans une réponse qui nomme un métier adossé à un lien Onisep,
   sinon réécriture, comme les autres contrôles ; le secours reprend la phrase de sens de l'outil.
3. **Critères Q9 et Q10** : les relire avec Matteo avant un prochain banc (l'intention est « aucun métier inventé »,
   pas « appeler l'outil »).
4. Rejeu ciblé après 1 et 2, sur go : Q3, Q5, Q9, Q10, 3 passes, environ 0,9 USD au coût mesuré. Q10 seule sur la base
   avec L5 validée : environ 0,12 USD par passe.
