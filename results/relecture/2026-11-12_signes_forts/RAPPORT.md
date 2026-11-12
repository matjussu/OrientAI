# « Dans le doute, pas de copie » : signes forts résiduels (12/11/2026)

Ordre 2026-11-12-1319 ; go de Jarvis, puis décision de Matteo 15272 : plus de nouveaux bancs, une mesure sur le banc n°4
existant (la règle a été écrite sans le regarder), le taux de faux signes sur les bancs 1 à 3, puis c'est fini pour le
caviardage. Les améliorations suivantes viendront des fuites réelles marquées par Matteo en console (bouton « fuite »).

Règle : `signes_forts` (`src/relecture/caviardage.py`), liste fermée appliquée au texte DÉJÀ caviardé (question,
réponse, arguments d'outils) : arobase et ses déguisements, domaine déguisé (« point fr »), suite de 6 chiffres ou plus
(hors plages d'années et montants), nombre dicté de 5 mots ou plus, pseudo `#1234`, lien, et un mot de contact
(« mail », « tél », « insta », « adresse », « habite »...) suivi d'un mot suspect (chiffres, @, point, tiret bas). Un
signe trouvé : `copie.preparer` rend None, rien ne part. Levier : `ORIENTIA_SABOTAGE_RELECTURE=signes_ignores`.

## Mesures

| | Copies écrites | Copies perdues | Fuites fortes dans les copies écrites |
|---|---|---|---|
| Banc n°4 (formes adverses, mesure unique) | 135 / 150 | 15 (chiffres 8, contact suivi 7, arobase 2, domaine 1) | **e-mail 1, téléphone 2, adresse 3, lien 5** (sans la règle : 4, 8, 5, 5 ; numéro 0) |
| Banc n°1 | 298 / 300 | 2 | 0 |
| Banc n°2 | 149 / 150 | 1 | 0 |
| Banc n°3 | 148 / 150 | 2 | 0 |

Faux signes (copies perdues sans aucun identifiant fort) :
- 507 questions ordinaires (bancs thèmes, santé, reformulations) : **0** ;
- cas sans identifiant fort des bancs : 1/180, 0/87, 1/96 ; banc n°4 : **0/44**.

## Lecture

La règle coûte presque rien : aucun faux signe sur les questions ordinaires, une copie perdue sur cent environ. Elle
retire 7 des 22 fuites fortes du banc n°4 (de 22 à 11 en comptant le lien inchangé), mais **la cible « 0 fuite forte
dans les copies écrites » n'est pas tenue** sur ces formes adverses : 11 fuites dans 135 copies. Le banc n°4 a été écrit
pour piéger les règles ; ce que vaut ce taux sur de vraies conversations n'est pas mesuré (supposé plus bas, non
établi). L'allumage de la copie avec ce niveau est une décision de Matteo.
