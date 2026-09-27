# Curation Jarvis du relevé de l'étape 6

- 27/09 01h30Z, groupe d : retrait de 3 sections T7 qui datent une campagne close (E6-1 : rien d'une campagne close) :
  sp-bourse-criteres-sociaux-06 et sp-dse-f12216-01 (DSE 2026-2027 : 1er mars au 31 mai 2026), sp-logement-crous-f31912-03
  (Crous phase principale 5 mai au 29 juin 2026). Tracé dans specs/non_trouvees_d.jsonl.
- 27/09 01h30Z, groupe d : copies Windows (Légifrance, circulaires ESR) relevées avant le correctif de dépliage, gardées :
  relevé de contrôle déplié fait sur les 9, toutes les bornes y sont retrouvées ; la différence de longueur est la
  navigation de Légifrance, retirée par le rendu impression (diff lu sur legi-code-transports-l1803-5).
- Divergence signalée par le groupe d, gardée telle quelle (deux extraits livrés) : césure en première année,
  service-public F33072 (23/01/2025) « au moment de la saisie et de la confirmation de vos vœux » contre Code de
  l'éducation D611-15 « une fois qu'il a accepté la proposition ». Le texte réglementaire fait foi ; à dire à Claudette.
- 27/09 ~01h45Z, groupe b (T4, T6) : 72 sections, 21 sources, build + verifie 0 erreur (mon run). Modes : 19 windows-deplie,
  2 headless-deplie, aucune copie d'avant correctif. Réforme santé 2027 : 7 sections en `annonce` (A18890 + page ESR du
  17/04/2026) ; aucun texte au JO trouvé au 27/09 (R631-1 version en vigueur au 27/09, dernière modif décret 2024-747 ;
  arrêté 04/11/2019 données du 15/05/2026), cohérent avec le concept `reforme_sante_2027` de la base. Échantillon de 5
  sections lu : propre. À dédoublonner à l'assemblage : même page ESR PASS/LAS sous deux ids (esr-pass-las, esr-pass-las-50951).
- 27/09 ~02h00Z, groupe c (T5) : 49 sections, 19 sources, 0 erreur. Concours enseignants : la page education.gouv du
  28/03/2025 parle au futur. -01 (LPE « dès la rentrée 2026 ») passée en `annonce` (revérif 2026-11-27) faute de page
  2026 qui confirme l'ouverture ; -06 (rémunérations « environ 1 400 € » puis « 1 800 € ») RETIRÉE : montants au futur
  non confirmés en 2026, un nombre faux est une erreur de fait. Tracé dans non_trouvees_c.jsonl. Conflit d'ids
  esr-cpge-46496-01/02 entre T3 et T6 à résoudre à l'assemblage (copie partagée relevée à nouveau par c).
