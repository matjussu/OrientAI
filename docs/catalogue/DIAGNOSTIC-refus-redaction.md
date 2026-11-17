# Diagnostic à sec des trois refus « rédaction » du banc avant (Q16, Q29, Q30)

Ordre 2026-11-16-1340, ajout de Jarvis (Matteo 15558). Claudette 2, 16/11/2026. Gratuit, sans modèle : lecture des
traces du banc (`results/multiversion/2026-11-16_superieur_avant/v2w__superieur_avant.jsonl`), recherche dans le corpus
de connaissance (`data/procedures/sections.jsonl`, 337 sections, lu par `src/v2/connaissance.py`), et dans les sources
ouvertes déjà relevées. Aucune correction proposée par le prompt ni par une phrase forcée.

| | Question | (a) Le corpus a-t-il la réponse ? | (b) Ce que Claire a fait | (c) Ce qui comblerait |
|---|---|---|---|---|
| Q16 | Après un BTS, quelles écoles d'ingénieurs recrutent sur titre ? | **En partie.** Le principe (« certaines écoles admettent des titulaires de BTS, après un concours spécial ou un entretien ») et la voie des classes préparatoires ATS (`esr-cpge-46496-01`, `-02`, `esr-bts-45915-04`) ; **aucune liste d'écoles** | `chercher_connaissance` deux fois ; a trouvé et cité le principe ; a refusé de nommer des écoles faute de source. Le refus est conforme à la règle des données (rien sans source) | Pas de source ouverte nationale de l'admission sur titre (relevé des sources, section 7). La vague 3 (écoles reconnues) apporte les diplômes d'ingénieur habilités CTI avec leur durée : un cycle de 3 ans commence après un bac+2, ce qui permet de **nommer** des écoles où l'on entre à bac+2, dit comme tel. Les modalités d'admission par école demandent les sites (D3, reporté) |
| Q29 | Le métier de développeur recrute-t-il encore d'ici 2030 ? | **Non.** Aucune section sur les perspectives par métier (« 2030 » : 0 section) | `metiers` deux fois, `chercher_formations`, `chercher_masters` ; a dit ne pas avoir de projection et renvoyé à France Stratégie et Dares | **Vague métiers, déjà prévue** : la fiche Onisep du métier porte une rubrique « Intégrer le marché du travail » (développeur : « Surtout dans les ESN... »), et DARES Métiers 2030 (en local, à brancher, passage FAP vers ROME à sourcer) |
| Q30 | Combien gagne un infirmier en début de carrière ? | **Non.** Aucune section de salaire par métier (« infirmier » et « salaire » : 0 section) | `metiers` puis `chercher_connaissance` ; a dit n'avoir que des salaires par diplôme | **Vague métiers, déjà prévue** : la fiche Onisep MET.38 dit « Salaire du débutant : à partir de 1 890 euros brut par mois, dans la fonction publique » et « De forts besoins » ; extraction relue, rendue « selon l'Onisep » |

**Ce qu'on en tire.** Dans les trois cas, Claire a appelé les bons outils et a refusé là où aucune de ses sources ne
portait la réponse : ce n'est pas la consigne qui bloque, c'est la donnée qui manque. Le mécanisme qui convient est donc
celui que Matteo nomme : remplir le corpus de connaissance et la base. Q29 et Q30 relèvent de la vague métiers (texte
Onisep des fiches métiers, DARES 2030) ; Q16 relève de la vague 3 pour les écoles, et restera partiel sans les sites.
À remesurer au rejeu du banc après le train 1 (Q29, Q30) et le train 3 (Q16).
