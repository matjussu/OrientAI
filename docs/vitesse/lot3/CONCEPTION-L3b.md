# L3b du chantier vitesse : le profil de l'élève enregistré par le code (conception, 30/10)

Ordre 2026-10-30-0840, Claudette 2. 0 USD, sans base. Conception seulement : rien n'est codé. Mesures : `profil_par_code.py`
et `profil_par_code.txt` (branche `feat/verificateur-chiffres`, `docs/vitesse/lot3/mesures/`, dd8bb6dc). Antécédent :
B120 (BACKLOG), extraction par mistral-small mesurée sur 12 messages, qui manquait un champ en mode facultatif et en
inventait un en mode forcé.

## 1. Pourquoi

Aujourd'hui, le modèle enregistre le profil par un outil (`mettre_a_jour_profil`), décidé et rempli à chaque tour.
- 14 appels « profil seul » sur les 165 tours : 340 s (2,7 % du temps), dont 220 s dans les orientations vagues (G).
- L'outil est le 2e plus lourd de la liste : 2 524 caractères, 0,87 USD sur les 165 tours ; avec les appels « profil seul »,
  1,33 USD (6,1 %) (`AUDIT-outils.md`).
- Les champs du profil reviennent dans 20 des 150 tirages du choix d'outil : borne de 567 s de délibération.

## 2. Ce que la mesure dit d'une extraction par règles, sans modèle

Règles écrites le 30/10 sur les messages de l'élève (question et messages précédents), comparées à ce que le modèle a
enregistré lui-même dans les 165 tours (132 appels de l'outil) :

| Champ | Accord | Désaccord | Manqué | En plus |
|---|---|---|---|---|
| statut | 70 | 2 | 3 | 29 |
| niveau actuel | 67 | 7 | 15 | 2 |
| moyenne | 40 | 0 | 9 | 0 |
| voie du bac | 42 | 0 | 0 | 7 |
| spécialités | 23 | 6 | 3 | 0 |
| alternance | 14 | 0 | 0 | 0 |
| budget | 11 | 0 | 3 | 0 |
| **total** | **267** | **15** | **33** | 38 |

- **« En plus » = le modèle a oublié**, dans tous les cas lus : V-INF-01 et V-INF-09 en terminale sans statut lycéen,
  V-SAN-01 et V-MAT-01 en voie générale non notée. Les règles complètent donc le modèle là où il omet.
- **Désaccords, lus un par un** : une cible prise pour le niveau actuel (« aller en fac en L2 » depuis la MPSI) ; une
  négation non lue (« j'ai arrêté la spé maths ») ; « spé SVT physique » où la physique n'est pas lue ; deux cas où le
  modèle lui-même hésite (un élève de L3 noté `bac+2` dans un tour et `bac+3` dans un autre ; un échec en PASS noté
  `etudiant` et non `reorientation`).
- **Manqués** : surtout des formes que les règles ne lisent pas encore (« 16 en maths » pris par le modèle pour une
  moyenne générale, ce qui est discutable ; « je suis en ST2S » sans le mot terminale).
- **Non mesuré** : la commune (il faut la table des communes de la base : au prochain tour) et les intérêts (120 appels,
  presque toujours le domaine de la question : « informatique », « maths », « santé »).

## 3. Le mécanisme proposé

1. **Le code extrait d'abord**, à chaque message, les champs fermés par des règles prudentes : seulement les formes
   explicites (« je suis en terminale », « 14 de moyenne », « spé maths NSI », « mon fils », « en alternance », « pas un
   gros budget »), jamais une cible (« viser une L2 »), jamais sous une négation. Une valeur extraite est une valeur
   **écrite par l'élève** : elle entre au profil avec sa provenance (« lu dans le message »).
2. **Le modèle garde un outil de profil allégé**, réservé à ce que les règles ne lisent pas (intérêts, à éviter, zone
   visée, corrections) : le schéma des champs fermés sort de la liste d'outils. L'outil allégé n'est plus nécessaire pour
   enregistrer l'essentiel ; le modèle n'a plus à délibérer sur le statut, le niveau, la voie, les spécialités.
3. **Le profil extrait est montré au modèle** dans le prompt de système comme aujourd'hui (`profil.pour_le_modele()`),
   avant le 1er appel : il sait d'emblée ce qui est connu.
4. **Jamais d'écrasement** : une valeur que le modèle ou l'élève a corrigée n'est pas remplacée par une règle.

Pas de modèle supplémentaire, donc ni coût, ni latence, ni invention (le risque mesuré à B120 disparaît).

## 4. Gain attendu, et ce qui n'est pas établi

- Liste d'outils : le schéma des champs fermés retiré (taille à relever sur le code ; l'outil entier pèse 0,87 USD sur les
  165 tours).
- Appels « profil seul » : 340 s mesurés, quand le modèle n'a plus de champ fermé à enregistrer ; **non établi** : qu'il
  ne fasse plus d'appel pour les intérêts seuls.
- Délibération : borne de 567 s.
- Justesse : les omissions du modèle (38 « en plus ») deviennent des champs remplis ; à lire à l'éclaireur (les réponses
  qui dépendent du profil, par exemple la part des admis du bac de l'élève).

## 5. Avant le code (0 USD)

- Corriger les trois défauts lus (cible, négation, « spé SVT physique ») et rejouer `profil_par_code.py` : objectif zéro
  désaccord dû aux règles.
- Mesurer la commune au prochain tour (règle : un nom de commune reconnu dans la table, homonymes tranchés comme M2).
- Taille du schéma allégé.
- Conception du test de falsification : un levier qui rend l'ancien comportement (profil par le modèle seul).

L3b entre dans la v2u avec M2 à M5, après la fusion du 04/11 ou plus tôt (le code de Dauphine est déjà figé), sur accord
de Jarvis : il touche `outils.py` (le schéma de l'outil) et `pipeline.py`.
