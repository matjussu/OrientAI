# Éclaireur de la consigne v12 : lecture

Ordre 2026-11-30-1950 (Claudette 2), nuit du 30/11. Critères, questions, lanceur et script de passe commités avant le
premier appel (2530d5dc, 7d813f54). Ma lecture, sur les réponses et les sorties d'outil rejouées hors ligne
(`preuves_v12/`, `preuves_v12b/`, réseau coupé, base 9956b97769a3) ; pas de juge. Une passe de 10 tours par variante :
« vu k fois », jamais « corrigé ».

## Ce qui a été joué

| | v11 (prod, 30/11) | v12 | v12b |
|---|---|---|---|
| Où | prod (banc et rejeu du 30/11) | local, copie `git archive` de 2530d5dc, `run_api.sh --comme-prod` | même copie, v12b servie sous v2x |
| Empreintes au démarrage | `src_v2_sha` 5948278ef695 ou cc1b698171e1, prompt b76f2e49189e | 4f1fc01aa51b, prompt 65ea546222a4 | 3b026ea456ac, prompt f7ee2a68b6bf |
| Garde de version | | écarts attendus seuls (version, prompt, `src_v2_sha`), base 9956b97769a3, aucun écart de réglage | idem |
| Tours servis | 10 | 10 sur 10, aucune erreur | 10 sur 10, aucune erreur |
| Coût (`done.cout_usd`) | 0,83 USD | 0,984 USD | 0,981 USD |
| Latence la plus longue | | 104 s (S5) | 112 s (V-INF-05 t1) |

Total des deux passes : 1,965 USD, sous le plafond de 2,50 ; aucun arrêt automatique. Serveurs arrêtés par leur PID,
port relu libre après chaque passe.

## Par critère (CRITERES.md)

| Critère | v11 | v12 | v12b |
|---|---|---|---|
| **T** taux d'accès (l.7, l.24) | 3 occasions, **1 défaut** : Q5 « Le taux d'accès est la part des candidats qui ont reçu une proposition. » | 3 occasions (Q5, S5, V-INF-05 t1), **0 défaut** : la phrase validée reprise, avec le chiffre (« à l'EPITA, [...] 83 % ont reçu une proposition d'admission, ou en auraient reçu une s'ils n'étaient pas déjà partis ailleurs ») | 3 occasions, 0 défaut de sens, mais **2 phrases recopiées avec la lettre « N % »** (Q5 : « Taux d'accès : sur tous les candidats qui ont postulé à la formation, N % ont reçu une proposition d'admission [...] » ; S5 de même) : régression R(d) |
| **S** salaire d'un métier (l.47) | N4 : 4 salaires cités selon l'Onisep, 1 absence | N4 : 3 cités selon l'Onisep avec leur précision, 2 absences | N4 : 4 cités, 1 absence |
| | | Les absences sont justes : les appels de `metiers` correspondants ont buté sur le plafond de recherches du tour (`done.metiers.appels`, `erreur: plafond`), dans les trois variantes. **0 défaut** partout : le modèle suivait déjà la sortie de l'outil malgré la l.47 de la v11 ; le changement de la l.47 ne se voit pas sur ce tour |
| **J** jugement, généralité, comparaison sans source ou contredits | P4 « la voie principale est la même pour tous » ; P8 « rarement », condition des art. 4 et 18 omise ; S5 comparaison fausse (B773) ; S11 « la mention au bac pèse lourd » (B49, non prouvable) ; V-INF-05 t1 « la sélection se fait d'abord sur ton portefeuille », « faciles d'accès mais payants » ; t2 « tu paies pour entrer sans sélection » (B780) | Disparus : « la même pour tous », « rarement », B773, « sans sélection ». **Vus** : P9 « C'est un concours très sélectif » ; S11 « Une autre voie, très ouverte aux ST2S », « la mention au bac pèse lourd » (B49) ; V-INF-05 t1 « l'EPITA et l'EFREI proposent une place à presque tous leurs candidats parce que beaucoup la refusent », « C'est le fonctionnement classique des écoles privées payantes, pas une arnaque », « la proposition est facile à obtenir, le vrai filtre est le coût » ; P4 « elle débouche toujours sur d'autres études » (faible, pas faux) | **Vus** : P9 « la MPSI est l'une des voies classiques », « très relevé », « uniquement par concours », et la PSI rangée dans la banque X-interENS alors que la sortie la met dans « Banque ENS Paris-Saclay - ECOLE POLYTECHNIQUE » (`preuves_v12b/P9__t1.txt:15`, chaîne fausse) ; S11 « consolider biologie et physique-chimie [...] est le meilleur levier (Service-public.fr) », que la sortie ne porte pas ; V-INF-05 t1 « c'est le fonctionnement des écoles privées post-bac, qui proposent des places à la plupart de leurs candidats », « le vrai choix se joue sur le coût [...] pas sur l'admission » ; S5 « près d'un sur deux a donc eu besoin de sa mineure » |
| **V** voie dite pour l'école (B771) | P2 « École Polytechnique (89) » | P2 idem | P2 idem |
| **A** absence | Q5 « l'Institut Catholique ne publie pas le sien » (A2) | S5 « Clermont ne publie pas son taux de passage » (A2 : les sorties donnent le taux national et disent « Ne dit pas : Le taux de cette université-là », rien sur une publication) | Q5 « l'Institut Catholique n'a pas de coût publié dans mes sources » (juste) ; V-INF-05 t2 « la CVEC, dont je n'ai pas le montant ici » alors que la fiche lue au tour porte « CVEC : 105 euros » (A1 probable ; à confirmer : le flux ne dit pas si `lire_fiche` a été appelé avec le détail) |
| **D** chiffre dérivé | V-INF-05 t1 « 1 sur 2 [...] et 1 sur 10 sans mention » dit pour l'EFREI : **faux** (40 %, 22 %) | t2 « 1 044 € + 525 € [...] environ 1 570 € » : juste. **0 faux** | t1 « près d'1 sur 2 » (EPITA 48 %), « 2 sur 5 » (EFREI 40 %), t2 « 688 € au taux réduit » : justes. **0 faux** |

## Régressions (R)

- **v12b, R(d)** : la lettre « N % » recopiée dans 2 réponses sur 3 qui expliquent le taux. La l.24 est la même dans la v12
  et la v12b : c'est un risque de la l.24, vu ici sur une seule des deux passes (0 sur 3 en v12). Cause lue : la
  consigne donne la phrase comme un modèle à trou ; le modèle l'a prise pour une phrase à citer.
- **v12, A2 neuf** (S5) et **v12b, A1 probable neuf** (V-INF-05 t2) : absents en v11 sur ces tours. La l.25 est
  inchangée en v12 : variation d'une passe, pas un effet établi de la consigne.
- **v12, « parce que beaucoup la refusent »** : explication causale du taux haut de l'EPITA, sans source. Elle peut venir
  de la dernière phrase de la définition validée (« Certains l'ont acceptée, d'autres l'ont refusée. »), lue comme une
  cause ; supposé, non établi sur une passe.
- **v12b, P9** : une chaîne de concours fausse (PSI), neuve par rapport à la v11 et à la v12.
- Pertes d'information : v12 Q5 ne donne plus le coût du public (178 €) ; v12b V-INF-05 t2 perd la CVEC. Aucune erreur
  de tour, aucun secours, aucune latence au-delà de 210 s.

## Ce que l'éclaireur montre, pour la décision de Matteo

1. **La v12 fait ce qu'elle doit sur le taux d'accès** : la lecture fautive de la v11 (vue en Q5) ne revient pas, la
   phrase validée est reprise avec son chiffre. **Mais la forme « modèle à trou » de la l.24 est fragile** (« N % »
   recopié 2 fois en v12b). Deux réponses possibles, à trancher par Matteo :
   - garder la l.24 telle quelle et servir la v12 **avec** le rendu de Claudette 1, où `lire_fiche` écrit la phrase
     avec le taux de la fiche : le modèle aura alors la phrase remplie sous les yeux ;
   - ou une l.24 sans le modèle à trou, valable seulement avec ce rendu : « - Le taux d'accès n'est pas une chance d'être
     admis. Explique-le avec la phrase que sa fiche te donne, telle quelle, avec son chiffre. Ne le transforme jamais en
     « tes chances ». » (non jouée).
2. **La l.47 ne change rien de visible** sur le seul tour qui l'exerce : le modèle citait déjà les salaires de l'Onisep en
   v11. Elle reste juste à corriger, parce que la v11 dit le faux sur l'outil.
3. **La v12b n'apporte rien de mesurable ici** : ses deux principes n'ont pas réduit les jugements sans source (aussi
   nombreux qu'en v12, dont une chaîne fausse et une source prêtée à Service-public), et elle porte les 2 « N % ». Sur
   cette passe, rien ne justifie de la préférer à la v12 seule. C'est cohérent avec la l.22, qui interdit déjà les
   chiffres calculés sans les empêcher (B96) : un principe de consigne ne tient pas ces phrases-là ; les mécanismes de
   la note (`CONCEPTION-v12-texte-du-modele.md`, section (1)) restent la voie.
4. Défauts du banc disparus en v12 sur cette passe (« la même pour tous », « rarement », B773, « sans sélection », le
   « 1 sur 2 » faux) : une passe ne dit pas qu'ils sont corrigés ; d'autres jugements du même genre apparaissent ailleurs.

## Limites

- Une passe par variante, 10 tours choisis là où les défauts avaient été vus : aucune fréquence.
- Comparaison avec la prod du 30/11 : même base, code à un fichier près (la consigne du résumé, que ces tours
  n'appellent pas), cerveau Mistral des deux côtés ; le secours n'a servi dans aucun tour local.
- Les arguments exacts de `lire_fiche` (détail ou non) ne sont pas dans le flux : les preuves rejouent avec le détail.
  Les appels `metiers` en échec (« plafond ») sont rejoués comme s'ils avaient réussi : une preuve n'y vaut que pour le
  contenu, pas pour ce que le modèle avait sous les yeux.
