# Contrat moteur-site des phrases d'attente (B810, ordre 2026-12-02-1030)

Entre la PR moteur `fix/phrases-attente` (Claudette 1) et le lot site `site-lot1-ecrans` (Claudette 2). Les deux PR
rejouent les vecteurs de `vecteurs/`. Le moteur ne part pas en prod avant que le site n'applique le point 4 (Jarvis).

1. Trames inchangées dans leur forme : `etape` {type, texte, n, outil} et `etape_fin` {type, n, trouve, erreur, texte}.
2. Une étape d'outil part APRÈS l'exécution de l'outil, sa `etape_fin` juste derrière (même `n`). `texte` de fin peut
   être vide (« Je retiens ce que tu m'as dit », lieu, liste) : le site n'affiche alors pas de `<small>`.
3. Une erreur d'outil n'émet RIEN (ni `etape` ni `etape_fin`) ; `erreur` vaut toujours `null` dans une trame émise.
4. NOUVEAU : `etape` avec `outil: "redaction"`, texte « Je mets tout ça au clair pour toi », sans `etape_fin`, posée au
   début de chaque appel au modèle qui suit un outil, jamais deux de suite. Le site la REMPLACE par l'étape suivante
   si une étape arrive (jamais deux lignes de rédaction, jamais une rédaction cochée suivie d'un outil) ; sinon elle
   reste la ligne en cours jusqu'à la réponse.
5. `n` : unique et croissant dans le tour, rédaction comprise (le site peut s'y fier pour `finir(n)`).
6. Textes : phrases complètes, majuscule initiale déjà posée, aucun texte écrit par le modèle. 99 caractères au plus
   (mesuré le 02/12 sur la table de `src/v2/phrases.py` : « Je cherche des {type} près de {commune} » avec la commune
   la plus longue de la base, 45 caractères) ; sans commune, 73 au plus. Le site passe à la ligne, sans troncature.
7. `done.verification.etapes` ne liste que les étapes montrées ; le panneau « CHERCHÉ SANS RÉSULTAT » est hors lot.
8. Vecteurs, trames d'étape de trois VRAIS tours du témoin local du 02/12 (`results/demo/2026-12-02-b810-temoin-local/`,
   v2x, `src_v2_sha` c2fb8b404e4c, réglages de la prod) : `vecteurs/outil-apres-redaction.json` (le modèle rappelle un
   outil après chaque rédaction, 3 fois), `vecteurs/erreur-puis-redaction.json` (une erreur d'outil masquée, puis une
   étape et la rédaction finale), `vecteurs/recherche-vide.json` (deux recherches vides, un profil à fin vide).
