# Mesure A/B : préparation après l'incident du 06/10 (conditions de Jarvis)

Incident : `ab_appels.py` plantait après la réponse du modèle (`appels_modele[].raisonnement` est une longueur, un
entier ; le script le traitait comme un texte), donc un tour payé n'était ni journalisé ni compté par la garde. Deux
tours perdus (candidat Q1.2 joué, prod Q1.2 coupé à 14 s), inscrits à 0,20 USD chacun au journal. Plafond A/B relevé à
1,40 USD par Jarvis (total du go de Matteo 11597 au plus 2,84 sur 3,50).

## Test hors ligne du chemin complet (`tests/test_ab_appels_v05.py`)

`main()` de bout en bout, service du serveur remplacé par le vrai pipeline candidat, le vrai compteur (`ClientCompte`)
et un client Mistral simulé dont les réponses portent un raisonnement non nul (comme GLM) et un `usage` :
- `test_tour_complet_journalise` : appel d'outil, brouillon, réécriture ; le journal porte le coût, les appels par
  motif (outil, réponse, réécriture), les tokens par appel, le raisonnement, les relevés du 1er brouillon ;
- `test_cout_ecrit_meme_si_la_mise_en_forme_echoue` : la mise en forme lève l'exception réelle du 06/10 ; le coût est
  écrit quand même ;
- `test_garde_refuse_sans_appel` : journal à 0,10 USD du plafond ; le tour est refusé, aucun appel au modèle.

Témoin, la version fautive doit rougir (règle 13, sonde hors de l'arbre : script de 3c9c0396 extrait dans le scratchpad) :

```
$ AB_SCRIPT=<scratchpad>/ab_fautif/.../ab_appels.py pytest tests/test_ab_appels_v05.py -q
E           TypeError: object of type 'int' has no len()
FAILED tests/test_ab_appels_v05.py::test_tour_complet_journalise - TypeError:...
FAILED tests/test_ab_appels_v05.py::test_cout_ecrit_meme_si_la_mise_en_forme_echoue   (assembler absent)
2 failed, 1 passed
$ pytest tests/test_ab_appels_v05.py -v
test_tour_complet_journalise PASSED
test_cout_ecrit_meme_si_la_mise_en_forme_echoue PASSED
test_garde_refuse_sans_appel PASSED
3 passed
```

Premier passage du témoin : la version fautive PASSAIT le test du tour complet, parce que le client simulé ne rendait
aucun raisonnement (`len(0 or "")` ne plante pas). Le décor ne reproduisait pas le défaut ; il porte maintenant une part
de raisonnement, et le test vérifie qu'elle est non nulle. Un autre faux vert, plus tôt : `pytest.main` réimportait le
module de test et le remplacement du chemin du script ne s'appliquait pas ; le chemin passe désormais par `AB_SCRIPT`.
