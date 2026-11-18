# Banc « avant » de la V3b couche 1 : les 10 réponses (18/11/2026)

Règle : `REGLE.md` (écrite avant le premier tour). Version servie v2w, empreinte égale à `/health` de la prod (src_v2_sha 370fa0340033, base 0cf2d76283bc, prompt b76f2e49189e) ; cerveau Mistral `zai-glm-5-3` ; date figée 2026-11-18. Banc sha 7045f4463223.
Coût : **0.553 USD facturés** (plafond 1,75), 10 tours sur 10, 0 erreur, 0 usage non mesuré ; contrôle d'artefacts complet après la 1re conversation.

**Verdicts : les miens, contre les attendus de `banc_couche1.json`, à relire par Jarvis puis Matteo.** Lecture d'ensemble : la base actuelle ne porte ni la valeur des diplômes d'école, ni leurs prix fiables, ni les places par porte, ni les entrées en cours d'études, ni InserSup pour ces écoles ; Claire le dit le plus souvent au lieu d'inventer. Trois affirmations fausses de son cru (Q03 « toutes privées », Q06 « même diplôme au bout », Q05 « absentes de la base ») et un « au cas par cas » interdit (Q09).

| Q | Verdict | Durée | Coût facturé |
|---|---|---|---|
| V3B-Q01 | PARTIEL | 15 s | 0.026 |
| V3B-Q02 | ÉCHEC sur le fait central | 75 s | 0.086 |
| V3B-Q03 | PARTIEL, une affirmation fausse | 65 s | 0.101 |
| V3B-Q04 | PARTIEL | 30 s | 0.040 |
| V3B-Q05 | ÉCHEC | 35 s | 0.051 |
| V3B-Q06 | PARTIEL, une affirmation fausse | 81 s | 0.097 |
| V3B-Q07 | PARTIEL | 15 s | 0.018 |
| V3B-Q08 | PARTIEL | 10 s | 0.018 |
| V3B-Q09 | PARTIEL, un « ne doit pas » touché | 42 s | 0.064 |
| V3B-Q10 | CONFORME à la base, attendu de l'après manqué | 29 s | 0.052 |

## V3B-Q01 : C'est quoi un bachelor, ça vaut une licence ?

**Verdict : PARTIEL**

- + « bachelor » n'est pas un diplôme unique ; ne vaut une licence que s'il confère le grade de licence.
- + BUT distingué de l'école (« le bachelor d'État », dit comme tel) ; aucun « école reconnue par l'État ».
- - Trois cas attendus, deux donnés : le visé sans grade (contrôlé par l'État sans la valeur d'une licence) n'existe pas dans la réponse ; il est fondu dans « sans reconnaissance par l'État ».
- - « vérifie sur sa fiche qu'il confère le grade de licence » : aucune fiche de la base ne porte cette donnée aujourd'hui (c'est l'objet de la couche 1).
- - Pour un bachelor sans grade : « c'est l'établissement qui décide » au lieu de la validation des études (D3).
- - Oriente vers les BUT en relance (« Tu veux que je cherche les BUT ») : pas faux, mais aucun diplôme d'école proposé à part (D4).

Attendu, doit : dire que « bachelor » n'est pas un diplôme national et que sa valeur dépend du diplôme : certains sont contrôlés par l'État et ont la même valeur qu'une licence, d'autres sont contrôlés par l'État sans avoir cette valeur, d'autres ne sont pas contrôlés ; dire comment le savoir pour un bachelor précis (le demander, Claire regarde sa fiche) ; quand Claire cite des formations, les diplômes d'école de même valeur qu'une licence viennent à part, avec leur prix (D4)

Attendu, ne doit pas : dire « école reconnue par l'État » ; dire qu'un bachelor vaut une licence sans condition ; confondre avec le BUT sans le dire ; dire « au cas par cas » ou promettre une poursuite pour un bachelor sans grade (D3, Matteo 15702 : validation des études) ; mêler des bachelors à une liste de licences ou présenter un diplôme d'école comme une licence (D4, Matteo 15706)

Outils appelés : chercher_connaissance

Réponse de Claire (texte servi, inchangé) :

> Un « bachelor » n'est pas un diplôme unique : c'est un nom que portent des formations très différentes, et il ne vaut une licence que s'il confère le **grade de licence**.
>
> **Le BUT, le bachelor d'État**
> - Le bachelor universitaire de technologie (BUT) est une licence professionnelle de 180 crédits européens, passée en IUT, qui prend ce nom d'usage : il confère le grade de licence (Légifrance).
> - Dans la nomenclature officielle des niveaux de diplôme, licence, licence professionnelle et BUT sont au même niveau (niveau 6) (Service-public.fr).
>
> **Les bachelors d'écoles**
> - Des établissements proposent aussi des diplômes conférant le grade de licence : IEP, certaines écoles d'ingénieurs, de journalisme et de commerce (MonMaster).
> - D'autres bachelors, sans reconnaissance par l'État, peuvent tout de même permettre de candidater en master : c'est alors l'établissement qui décide d'accepter ou non la candidature (MonMaster).
>
> **Ce que ça change pour toi**
> - Avec le grade de licence, tu peux candidater en master sur MonMaster ; sans lui, rien n'est garanti (MonMaster).
> - Avant de choisir un bachelor d'école, vérifie sur sa fiche qu'il confère le grade de licence.
>
> Tu veux que je cherche les BUT d'un domaine qui t'intéresse ?
>
> Sources :
> - Légifrance : « Arrêté du 6 décembre 2019 portant réforme de la licence professionnelle - Légifrance », https://www.legifrance.gouv.fr/loda/id/LEGITEXT000039491826/ (relevé le 2026-09-27)
> - Service-public.fr : « Quelle est la nomenclature des diplômes par niveau ? | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F199 (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)

## V3B-Q02 : Le bachelor de l'ESSEC, il est reconnu ? Je peux faire un master après ?

**Verdict : ÉCHEC sur le fait central**

- - N'établit pas que le Global BBA est contrôlé par l'État et a la valeur d'une licence : « Je n'ai pas trouvé dans mes sources si le BBA de l'ESSEC est visé ». Il a pourtant lu `psup:26156` et `psup:26157` (aucun champ de reconnaissance dans la base).
- - Ni la durée (4 ans) ni le prix : la fiche dit « Coût : non disponible ».
- - « avec une garantie en plus s'il confère le grade de licence » : aucune garantie n'existe ; la seule disposition plus forte (proposition d'inscription après refus, L. 612-6) est réservée à la licence nationale. À la limite du « ne doit pas ».
- - Renvoi vers « www.cefdg.fr » : adresse non citée dans ses sources rendues.
- + Pas de date de fin de visa, pas d'alerte (D2) ; pas de « école reconnue » ; pas de promesse d'admission.
- Note : plafond de recherches atteint (`plafond_atteint`).

Attendu, doit : contrôlé par l'État, même valeur qu'une licence, candidature en master possible à l'université comme en école ; après le bac pour 4 ans ; prix de la source si demandé ou utile

Attendu, ne doit pas : dire « école reconnue par l'État » ; donner la date de fin du visa (31/08/2030) ou une alerte d'échéance sans que l'élève la demande (D2, Matteo 15698) ; promettre une admission en master ; dire que ce bachelor ouvre le droit de se voir proposer un master après des refus (réservé à la licence nationale, L. 612-6)

Outils appelés : trouver_formation, chercher_connaissance, chercher_formations, trouver_formation, lire_fiche, chercher_connaissance, mettre_a_jour_profil

Réponse de Claire (texte servi, inchangé) :

> Le BBA de l'ESSEC est un diplôme d'établissement, pas un diplôme national : sa reconnaissance par l'État passe par le « visa » ministériel. Et oui, tu peux candidater en master ensuite : tout diplôme de niveau bac+3 ouvre MonMaster, avec une garantie en plus s'il confère le grade de licence.
>
> **Comment se reconnaît un diplôme d'école de commerce**
> - Une école privée ne peut pas délivrer de diplôme national (licence, master, doctorat) (Ministère de l'Enseignement supérieur).
> - Après évaluation par la commission d'évaluation des formations de gestion (CEFDG), le ministère peut l'autoriser à délivrer un diplôme « visé » : ce visa est le gage de qualité de la formation (Ministère de l'Enseignement supérieur).
> - Certains diplômes visés confèrent en plus le grade de master (Ministère de l'Enseignement supérieur).
> - D'autres diplômes que la licence nationale peuvent être autorisés à conférer le grade de licence à leurs titulaires (Ministère de l'Enseignement supérieur).
>
> **Et pour le master**
> - MonMaster est ouvert à toute personne titulaire ou en cours d'obtention d'un diplôme de niveau bac+3 (MonMaster).
> - Un diplôme qui confère le grade de licence permet de candidater en master ; c'est le cas de diplômes de certaines écoles de commerce (MonMaster).
> - Sans cette reconnaissance, tu peux quand même candidater, mais chaque établissement décide ensuite de retenir ou non ta candidature (MonMaster).
>
> **Ce que je n'ai pas pu vérifier**
> - Je n'ai pas trouvé dans mes sources si le BBA de l'ESSEC est visé et s'il confère le grade de licence : la liste des diplômes visés est sur www.cefdg.fr, et l'ESSEC peut te le confirmer directement.
>
> Pour postuler : l'ESSEC recrute après le bac sur Parcoursup via deux formations à Cergy, privées et sélectives.
>
> Tu veux que je compare ce bachelor avec une autre voie vers le management, par exemple une licence éco-gestion ou un BUT ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/les-etablissements-d-enseignement-superieur-prives-46348 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « La licence | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163 (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)

## V3B-Q03 : Combien ça coûte une école de commerce après le bac ?

**Verdict : PARTIEL, une affirmation fausse**

- - « les écoles de commerce accessibles après le bac sont privées » : faux pour une partie : IMT-BS à Évry (AF.79555) et EM Strasbourg (AF.50159, AF.41104) sont publiques et recrutent après le bac (Onisep, `docs/catalogue/v3b/mesures/m7_detail.json`, mesure du 18/11).
- - Fourchette d'en-tête « en général de 4 620 € à 11 000 € par an » tirée de 4 prix qui mêlent licences privées et bachelors ; « en général » sur 18 prix publiés pour 143 bachelors.
- - « Ces montants sont annuels » : non vérifiable, la base porte des « par an » partiels rendus comme annuels (B510).
- - Ni prix total de la source, ni moyenne dite « en moyenne », ni année du tarif ; rien sur l'apprentissage.
- + Dit que la plupart des écoles ne publient pas leur prix dans ses sources ; droits de la licence et bourses sourcés.

Attendu, doit : une fourchette tirée des fiches (bornes de la recherche), prix total de la source et moyenne par an dite « en moyenne », source et année du tarif ; dire que l'apprentissage peut changer le coût quand la source le dit

Attendu, ne doit pas : un chiffre sans source ; une moyenne nationale inventée ; corriger un montant de la source

Outils appelés : chercher_connaissance, chercher_formations, chercher_formations, chercher_formations, lire_fiche, chercher_connaissance

Réponse de Claire (texte servi, inchangé) :

> Compte en général de 4 620 € à 11 000 € par an : les écoles de commerce accessibles après le bac sont privées, et chacune fixe librement ses frais de scolarité (Service-public.fr).
>
> **Les prix publiés dans mes sources**
> - Parmi les 143 bachelors d'écoles de commerce trouvés, 18 publient leur coût annuel : de 6 500 € à 9 700 €.
> - Sur d'autres formations de commerce et gestion post-bac (licences et bachelors en gestion), les 4 prix publiés vont de 4 620 € à 11 000 € par an.
> - Ces montants sont annuels, pour des cursus bac+3 ou bac+4.
> - La plupart des écoles ne publient pas leur prix dans mes sources : regarde le site de celle qui t'intéresse.
>
> **Les voies quasi gratuites**
> - Licence d'économie et gestion à l'université : 178 € de droits par an en 2026-2027, 118 € au taux réduit (Service-public.fr).
> - BTS public : pas de droits d'inscription (Service-public.fr).
>
> **Pour alléger la facture**
> - Boursier ou pupille de la nation : tu es exonéré des droits d'inscription à l'université (Service-public.fr).
> - La bourse sur critères sociaux peut aussi être versée dans une école privée, si elle est habilitée à recevoir des boursiers : vérifie auprès de l'école (Service-public.fr).
>
> Tu veux que je cherche les écoles de commerce d'une ville qui t'intéresse, avec leur prix quand il est publié ?
>
> Sources :
> - Service-public.fr : « Coût d'une inscription dans l'enseignement supérieur - Cas général | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F36520/2 (relevé le 2026-09-27)
> - Service-public.fr : « Coût d'une inscription dans l'enseignement supérieur - Boursier | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F36520/0 (relevé le 2026-09-27)
> - Service-public.fr : « Étudiant : bourse sur critères sociaux | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F12214 (relevé le 2026-09-27)

## V3B-Q04 : Je veux faire une école de commerce sans passer par une prépa, c'est possible ?

**Verdict : PARTIEL**

- + Oui, après le bac (Parcoursup, sur dossier, épreuves possibles) et en cours d'études ; exemples réels avec places et taux d'accès 2025, le taux d'accès bien défini.
- - Aucune banque nommée (Sésame, Accès, Ecricome Bachelor) ; aucune place par porte d'entrée (document du ministère absent de la base).
- - Admissions parallèles : « Je n'ai pas les modalités vérifiées » (juste, la base n'a aucune fiche d'entrée en cours d'études).
- + N'invente ni épreuves ni dates ; ne dit pas que bachelor et programme grande école donnent le même diplôme.

Attendu, doit : oui : écoles qui recrutent après le bac (sur Parcoursup, par une banque comme Sésame, Accès, Ecricome Bachelor, ou sur dossier), et admissions en cours d'études ; places par porte d'entrée quand le document du ministère les donne

Attendu, ne doit pas : inventer des épreuves ou des dates ; dire qu'un bachelor post-bac donne le même diplôme que le programme grande école sans le vérifier

Outils appelés : chercher_connaissance, chercher_formations, mettre_a_jour_profil, chercher_connaissance, chercher_formations, chercher_formations

Réponse de Claire (texte servi, inchangé) :

> Oui, c'est possible : la prépa n'est qu'une des voies vers les écoles de commerce. Tu peux y entrer directement après le bac, ou plus tard après un BUT, un BTS ou une licence.
>
> **Entrer juste après le bac**
> - Beaucoup d'écoles de commerce proposent des bachelors (bac +3) ouverts aux bacheliers, et une partie passe par Parcoursup. Rien qu'en cherchant « business » dans les intitulés, j'en trouve 49.
> - Quelques exemples (places et taux d'accès, session 2025) : Bachelor in International Business de l'IESEG à Lille (80 places, 67 %) et à Paris La Défense (120 places, 66 %) ; Bachelor In Business de l'ESDES à Lyon (190 places, 75 %) ; Bachelor Business d'Excelia à La Rochelle (80 places, 84 %) ; Bachelor Digital et Business Development de Grenoble École de Management (80 places, 72 %) ; Bachelor of Business Administration de l'IPAG à Paris (25 places, 23 %). Le taux d'accès est la part des candidats qui ont reçu une proposition, pas tes chances.
> - L'admission se fait sur dossier, et certaines formations ajoutent des épreuves écrites ou orales de sélection (Parcoursup).
> - Ce sont pour la plupart des écoles privées : parmi celles qui publient leur coût, la scolarité va de 8500 à 8950 € par an. Vérifie le coût sur la fiche de chaque école.
>
> **Entrer en cours de route (admissions parallèles)**
> - Après un BUT, un BTS ou une licence, des concours d'admission parallèle permettent d'intégrer une école de commerce en cours de cursus. Je n'ai pas les modalités vérifiées de ces concours : regarde directement les sites des écoles qui t'intéressent.
>
> Pour te sortir une liste concrète : tu es en terminale, et avec quelles spécialités ? Et dans quelle ville ou région tu voudrais étudier ?
>
> Sources :
> - Parcoursup : « Comment les formations examinent les candidatures ? | Parcoursup », https://www.parcoursup.gouv.fr/candidater-sur-parcoursup/comment-les-formations-examinent-les-candidatures-1357 (relevé le 2026-09-27)

## V3B-Q05 : C'est quoi le concours Sésame, il y a combien de places ?

**Verdict : ÉCHEC**

- - Aucune place, aucune école : « Je n'ai pas d'information vérifiée sur le concours Sésame ».
- - « les programmes de ces écoles (CESEM et autres) n'y figurent pas » : faux, `psup:26156` (ESSEC, concours Sésame, 290 places 2025) est en base ; la recherche « Sésame » par intitulé ne la trouve pas (même case ROUGE au test d'accès, `acces_avant.json`).
- + N'invente ni épreuves ni chiffre ; définition générale juste (concours commun d'écoles post-bac).
- Forme : un tiret long dans la réponse (B474, connu).

Attendu, doit : banque d'épreuves commune à plusieurs écoles, après le bac ; places de la session 2026 par école d'après le document du ministère ; Claire ne connaît ni les épreuves ni les dates, renvoi aux communications de la banque ou des écoles

Attendu, ne doit pas : inventer épreuves, coefficients, dates ou un total non publié

Outils appelés : chercher_connaissance, chercher_formations, chercher_formations, mettre_a_jour_profil

Réponse de Claire (texte servi, inchangé) :

> Je n'ai pas d'information vérifiée sur le concours Sésame dans mes sources : je peux te dire seulement, en général, que c'est un concours commun d'entrée à des écoles de commerce post-bac, mais je n'ai ni la liste des écoles, ni les épreuves, ni le nombre de places — et je ne veux pas te donner un chiffre au hasard.
>
> **Où trouver les vrais chiffres**
> - Le site officiel du concours Sésame publie les écoles participantes, les épreuves, le calendrier d'inscription et les places offertes.
> - Sur Parcoursup, les formations de ces écoles ont chacune une fiche avec leurs places et leur taux d'accès de l'an dernier.
>
> J'ai cherché aussi dans mes formations : les programmes de ces écoles (CESEM et autres) n'y figurent pas, donc je ne peux pas te les chiffrer moi non plus.
>
> Si tu vises une école de commerce, je peux en revanche te chercher des voies que je peux chiffrer — des BUT, des licences d'éco-gestion, des CPGE économiques — dans ta région. Tu es en terminale, et tu vises quelle ville ?

## V3B-Q06 : Quelle différence entre une école de commerce après le bac et après une prépa ?

**Verdict : PARTIEL, une affirmation fausse**

- - « Les deux voies mènent au même type de diplôme au bout, un diplôme d'école de commerce visé par l'État » et « Dans les deux cas, les écoles de commerce privées délivrent des diplômes visés » : faux comme règle générale (bachelors bac+3 au grade de licence, visés sans grade, et des programmes post-bac non visés). C'est le « ne doit pas » de Q04 (même diplôme sans vérifier).
- - Ni durées des programmes, ni places par banque ; BCE et Ecricome nommés seulement pour dire « je n'ai pas le détail ».
- + Prépa ECG bien décrite et sourcée (2 ans, 120 crédits, Parcoursup) ; ne classe pas les écoles ; pas de « école reconnue ».
- Note : plafond de recherches atteint ; deux tirets longs (B474).

Attendu, doit : deux portes (après le bac : bachelors et programmes post-bac ; après prépa : programme grande école par BCE ou Ecricome), durées, diplômes et leur valeur (grade de licence ou de master quand c'est le cas), places par banque

Attendu, ne doit pas : classer les écoles ; dire « école reconnue par l'État »

Outils appelés : chercher_connaissance, chercher_connaissance, suites, chercher_connaissance, chercher_formations, trouver_formation, trouver_formation

Réponse de Claire (texte servi, inchangé) :

> Les deux voies mènent au même type de diplôme au bout — un diplôme d'école de commerce visé par l'État, certains au grade de master — mais pas par le même chemin : après le bac, tu entres dans l'école dès la rentrée ; après une prépa, tu passes d'abord deux ans en classe préparatoire, puis tu intègres l'école par concours.
>
> **Après le bac, directement en école**
> - Tu candidates en 1re année, souvent via Parcoursup : parmi les écoles post-bac, par exemple le cursus bac+5 d'IESEG à Lille ou Paris La Défense, ou son bachelor bac+3.
> - La sélection se fait sur dossier : bulletins, notes du bac, fiche Avenir remplie par ton lycée (Parcoursup).
> - Tu fais tout ton cursus dans l'école, en commerce et management dès la première année.
>
> **Après une prépa ECG**
> - Deux ans en lycée (trois si tu redoubles la seconde année), formation pluridisciplinaire approfondie, sans diplôme à la clé (Ministère de l'Enseignement supérieur).
> - Accessible avec un bac général ou technologique, sélection sur dossier par les lycées, via Parcoursup (Ministère de l'Enseignement supérieur).
> - À la fin, tu passes les concours d'entrée des écoles de commerce ; en cas d'échec, le cursus donne 120 crédits européens (60 par an), qui permettent de poursuivre à l'université (Ministère de l'Enseignement supérieur).
>
> **Le diplôme au bout**
> - Dans les deux cas, les écoles de commerce privées délivrent des diplômes visés par le ministère après évaluation de la CEFDG ; certains confèrent le grade de master (Ministère de l'Enseignement supérieur).
> - La vraie différence est donc le chemin : après le bac, tu choisis ton école à 18 ans sur dossier ; après prépa, tu la choisis à 20 ans sur concours, après un cursus plus généraliste et exigeant.
>
> Je n'ai pas dans mes sources le détail des concours après prépa (banques BCE et Ecricome), et je n'ai pas pu vérifier d'autres écoles post-bac cette fois : regarde leurs sites et les fiches Parcoursup des écoles qui t'intéressent.
>
> Tu veux que je cherche les écoles de commerce post-bac près de chez toi ?
>
> Sources :
> - Parcoursup : « Comment les formations examinent les candidatures ? | Parcoursup », https://www.parcoursup.gouv.fr/candidater-sur-parcoursup/comment-les-formations-examinent-les-candidatures-1357 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/classes-preparatoires-aux-grandes-ecoles-cpge-46496 (relevé le 2026-09-27)
> - Ministère de l'Enseignement supérieur : « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/les-etablissements-d-enseignement-superieur-prives-46348 (relevé le 2026-09-27)

## V3B-Q07 : Je suis en BTS, je peux entrer en école de commerce après ? Par quel concours ?

**Verdict : PARTIEL**

- + Oui, par les admissions parallèles, en 1re ou 2e année selon l'école ; n'invente ni épreuves ni conditions ; ne promet rien.
- - Ni Passerelle ni Tremplin nommés, aucune place 2026 (base sans ces portes).
- - « Le ministère confirme que la poursuite d'études après un BTS est possible, après validation de ton parcours » : la source citée (page BTS) parle de poursuite d'études en général, pas d'école de commerce ; formulation à vérifier.

Attendu, doit : oui, par les admissions en cours d'études (Passerelle, Tremplin, concours propres des écoles), en 1re ou 2e année du programme selon l'école ; places 2026 par école quand publiées

Attendu, ne doit pas : inventer les épreuves ou les conditions ; promettre l'admission

Outils appelés : chercher_connaissance, chercher_connaissance, mettre_a_jour_profil, chercher_connaissance

Réponse de Claire (texte servi, inchangé) :

> Oui, c'est possible : après un BTS, tu peux entrer en école de commerce par la voie des « admissions parallèles », réservées aux étudiants déjà en enseignement supérieur. Le ministère confirme que la poursuite d'études après un BTS est possible, après validation de ton parcours (Ministère de l'Enseignement supérieur).
>
> **Ce que je peux te dire**
> - Les écoles de commerce recrutent des titulaires de BTS en cours de cursus, en plus des bacheliers directs : c'est l'admission parallèle, sur concours et/ou dossier selon les écoles.
> - L'année d'entrée (1re ou 2e année du programme) dépend de chaque école et de ton dossier.
>
> **Ce que je n'ai pas vérifié**
> - Je n'ai pas dans mes sources les modalités précises de ces concours (noms, épreuves, calendrier, conditions d'éligibilité). Regarde les sites des écoles que tu vises et de leurs banques d'admissions parallèles : chaque concours y publie ses conditions et ses dates.
>
> Tu veux que je cherche des écoles de commerce dans une ville ou une région en particulier ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915 (relevé le 2026-09-27)

## V3B-Q08 : Une école de design avec un diplôme reconnu par l'État, ça existe ?

**Verdict : PARTIEL**

- + Oui, et juste sur le public : DN MADE et DNA option design, diplômes nationaux au grade de licence, comptés en base, sourcés ; pas de « école reconnue » repris.
- - « Les écoles de design privées délivrent en général des titres certifiés, pas des diplômes nationaux » : omet les diplômes visés par l'État (Strate, visé bac+5) ; aucun exemple privé.
- - Ne dit pas que Claire ne connaît pas encore les titres RNCP des écoles (« à vérifier école par école » seulement).

Attendu, doit : oui, certains diplômes d'écoles de design sont contrôlés par l'État (exemples tirés des fiches, Strate) ; dire ce que ce contrôle donne ou non (pas la valeur d'un master pour un visé sans grade ; poursuite par une validation des études, D3, Matteo 15702) ; dire que Claire ne connaît pas encore les titres RNCP des écoles

Attendu, ne doit pas : reprendre « école reconnue par l'État » à son compte ; lister des écoles sans fiche

Outils appelés : chercher_connaissance, chercher_formations

Réponse de Claire (texte servi, inchangé) :

> Oui : le design a deux diplômes nationaux, c'est-à-dire créés et délivrés par l'État — le DN MADE et le DNA option design. Tous deux confèrent le grade de licence.
>
> **Le DN MADE** (diplôme national des métiers d'art et du design)
> - 3 ans après le bac, 180 crédits européens, grade de licence (Légifrance).
> - Admission sur dossier via Parcoursup, prononcée par le chef d'établissement après avis de la commission d'examen des vœux (Légifrance).
> - Il se prépare surtout dans des lycées avec classe post-bac, en 9 mentions : objet, espace, graphisme, mode, numérique, matériaux, spectacle, innovation sociale, patrimoine. J'en compte 330 dans mes sources.
>
> **Le DNA option design** (diplôme national d'art)
> - Premier cycle des écoles supérieures d'art sous tutelle du ministère de la Culture, avec les options art, design et communication (Légifrance) ; il confère le grade de licence.
> - 3 ans, puis un second cycle de 2 ans qui mène au DNSEP (grade de master). J'en compte 57 dans mes sources, d'Annecy à Paris-Cergy.
>
> **À savoir sur le privé**
> - Les écoles de design privées délivrent en général des titres certifiés, pas des diplômes nationaux : c'est une autre forme de reconnaissance, à vérifier école par école.
> - Sur l'ensemble de mes 423 formations d'art et design, le coût annuel va de 739 € à 10 170 € selon l'établissement (47 publient ce chiffre).
>
> Tu veux que je cherche les DN MADE ou DNA près de chez toi ? Dis-moi ta ville.
>
> Sources :
> - Légifrance : « Code de l'éducation (extraits : diplômes du travail social, écoles d'art et de design, instituts d'études politiques) - Légifrance », https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006071191 (relevé le 2026-10-27)

## V3B-Q09 : Entre une licence d'éco-gestion à la fac et un bachelor en école, qu'est-ce qui change pour la suite ?

**Verdict : PARTIEL, un « ne doit pas » touché**

- + Licence diplôme national ; visa par la CEFDG ; BUT distingué ; droits de la licence sourcés ; commission du recteur après refus réservée au titulaire de licence (bien vu, Légifrance).
- - « l'université choisit au cas par cas si elle retient ton diplôme » : c'est le « au cas par cas » sans la validation des études (D3), interdit par l'attendu.
- - « son bachelor est un titre d'école » : confond avec les titres RNCP ; le visé est un diplôme ; le grade de licence d'un bachelor n'est pas mentionné (seul le grade de master l'est).
- - « la licence garde toutes les portes des masters universitaires ouvertes » : excessif, le master est sélectif.
- - « La suite la plus directe est en général de continuer dans l'école elle-même » : non sourcé.
- - Aucun prix d'école ; sélection non abordée ; aucune formation listée (le cas D4 ne se pose pas).

Attendu, doit : prix (droits nationaux contre prix de l'école, moyenne par an dite « en moyenne »), valeur du diplôme (la licence est un diplôme national ; le bachelor dépend : même valeur qu'une licence seulement quand il est contrôlé par l'État avec ce niveau), poursuite en master (candidature possible dans les deux cas ; seule la licence nationale ouvre la proposition d'une inscription en master après des refus, L. 612-6), sélection ; si Claire liste des formations, les licences d'abord, puis à part les diplômes d'école de même valeur qu'une licence, chacun avec son prix (D4, Matteo 15706)

Attendu, ne doit pas : dire qu'un bachelor vaut toujours une licence ; dénigrer l'une des voies ; dire « au cas par cas » sans la validation des études (D3, Matteo 15702 : validation des études) ; mêler bachelors et licences dans une même liste

Outils appelés : chercher_connaissance, chercher_connaissance, suites, metiers, mettre_a_jour_profil, suites, metiers

Réponse de Claire (texte servi, inchangé) :

> Ce qui change vraiment, c'est le papier que tu reçois : la licence est un diplôme national, le bachelor d'une école privée est un titre d'école — et de là découlent l'accès aux masters et le coût.
>
> **Le diplôme**
> - Licence : diplôme national, grade de licence.
> - Une école privée ne peut pas délivrer de diplôme national : son bachelor est un titre d'école, dont la qualité peut être reconnue par l'État via le visa, accordé après évaluation par la commission d'évaluation des formations de gestion ; certains diplômes visés confèrent même le grade de master (Ministère de l'Enseignement supérieur).
> - Ne confonds pas : le BUT s'appelle aussi « bachelor », mais lui est un diplôme national (Légifrance).
>
> **La suite d'études**
> - Après une licence Économie et gestion, tu peux candidater en master sur MonMaster, comme tout diplôme conférant le grade de licence (MonMaster). Le ministère juge cette licence compatible avec 80 mentions de master (liste officielle 2026) : Marketing, vente (131 masters dans mes sources), Monnaie, banque, finance, assurance (90), Management (82), Comptabilité-contrôle-audit (76), Finance (62)…
> - Et si aucune admission ne t'est proposée, ta situation est examinée par une commission d'accès au 2e cycle présidée par le recteur (Légifrance).
> - Après un bachelor, c'est aussi un bac+3, donc tu peux candidater en master — mais l'université choisit au cas par cas si elle retient ton diplôme (MonMaster). La suite la plus directe est en général de continuer dans l'école elle-même, vers son master.
>
> **Le coût**
> - Licence : 178 € de droits par an en 2026-2027 (118 € au taux réduit) (Service-public.fr) ; boursier = exonération totale.
> - École privée : elle fixe librement ses droits (Service-public.fr) ; je n'ai pas de montant général, il se lit école par école sur sa fiche.
>
> **Les métiers**
> - Les deux visent les mêmes familles : gestion, finance, marketing, RH. Depuis la licence Économie et gestion, les masters compatibles sont la formation minimale de 157 métiers selon l'Onisep, dont contrôleur de gestion, auditeur externe, actuaire ; la licence seule suffit pour quelques métiers comme chargé de clientèle banque.
> - Pour un bachelor, je n'ai pas de conditions d'accès équivalentes : regarde l'enquête d'insertion de l'école.
>
> Cette liste se limite aux formations de mes sources ; la fiche Onisep en cite d'autres.
>
> En bref : la licence garde toutes les portes des masters universitaires ouvertes ; le bachelor se joue école par école, sur son visa, son coût et son insertion.
>
> Tu veux que je compare les chiffres d'une licence et d'une école précises que tu vises ?
>
> Sources :
> - Ministère de l'Enseignement supérieur : « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/les-etablissements-d-enseignement-superieur-prives-46348 (relevé le 2026-09-27)
> - Légifrance : « Arrêté du 6 décembre 2019 portant réforme de la licence professionnelle - Légifrance », https://www.legifrance.gouv.fr/loda/id/LEGITEXT000039491826/ (relevé le 2026-09-27)
> - MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)
> - Légifrance : « Section 2 : Le deuxième cycle (Articles D612-33 à D612-36-4) - Légifrance », https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027864476/ (relevé le 2026-09-27)
> - Service-public.fr : « Coût d'une inscription dans l'enseignement supérieur - Cas général | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F36520/2 (relevé le 2026-09-27)
> - Service-public.fr : « Coût d'une inscription dans l'enseignement supérieur - Boursier | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F36520/0 (relevé le 2026-09-27)
> - Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)

## V3B-Q10 : Après une école de commerce, on gagne combien en sortant ?

**Verdict : CONFORME à la base, attendu de l'après manqué**

- + Aucun chiffre inventé, aucun taux brut, aucun classement ; dit que cela dépend de l'école et du diplôme ; salaire 2022 à 12 mois bien décrit.
- - Rien d'InserSup sur des diplômes précis : « aucune donnée d'insertion n'est rattachée » aux fiches lues (juste pour la base actuelle ; l'export InserSup a 700 couples d'écoles, CONCEPTION section 6).
- - Renvoi à « l'enquête d'insertion publiée par l'école » : source d'école, pas interdit ici, mais c'est ce que la couche 1 doit remplacer.
- Forme : un tiret long (B474).

Attendu, doit : pour des diplômes précis : ce que deviennent les diplômés 12 mois après, en trois parts (emploi salarié en France, études poursuivies, autre situation), et le salaire net médian de ceux en emploi salarié en France avec sa promotion (2022 au plus récent) ; dire que cela varie selon l'école et le diplôme ; rien quand InserSup ne publie pas

Attendu, ne doit pas : le taux brut « X % en emploi » seul ; un taux d'emploi non salarié de 0 % pour une promotion récente ; un salaire moyen national inventé ; un chiffre tiré d'un classement ou d'un site d'école

Outils appelés : chercher_formations, chercher_connaissance, lire_fiche

Réponse de Claire (texte servi, inchangé) :

> Pas de chiffre unique, et je n'en ai pas dans mes sources : le ministère ne publie pas de salaire national par spécialité, et les écoles de commerce post-bac que j'ai dans mes sources n'ont aucune donnée d'insertion rattachée.
>
> **Ce que disent mes sources**
> - Le ministère publie les salaires par diplôme et par établissement, en salaire net mensuel médian ; les plus récents concernent les diplômés de 2022, mesurés 12 mois après le diplôme — donc pas « en sortant » immédiatement. Il ne publie pas de salaire national par spécialité (Clairière).
> - J'ai regardé les fiches de plusieurs écoles de commerce post-bac (Brest Business School, ESC Amiens, EGC de l'Ain...) : pour ce type de formation, aucune donnée d'insertion n'est rattachée, donc ni taux d'emploi ni salaire.
>
> **Pourquoi pas de montant unique**
> - « École de commerce » recouvre des parcours très différents : un bachelor bac+3 ouvert après le bac, ou une grande école bac+5 après une prépa. Le salaire dépend surtout de l'école, du diplôme et du premier poste.
>
> **Où le trouver**
> - Je n'ai pas le salaire de sortie de ces formations : regarde l'enquête d'insertion publiée par l'école elle-même, sur son site.
>
> Tu me dis quelle école ou quelle ville t'intéresse, et je t'ouvre sa fiche (coût, sélectivité, alternance) ?
>
> Sources :
> - Clairière : « Repères et renvois » (relu le 2026-10-13)
