# Étape 5, palier 0 (27/09/2026)

Contrat : `docs/cerveau/etape5/CONTRAT-etape5.md` v1 (section 13). Code joué : 37e740c (`git_dirty: false` au registre).

## Hors ligne (0 USD)

- `tests/test_v2_etape5.py` : 24 verts. Parmi eux :
  - 4 sabotages qui font rougir leur garantie : `appel_entier_refuse`, `zone_ignoree`, `profil_perdu`, `sans_expiration` ;
  - 1 garantie structurelle : pas de champ `nom` au profil (`extra="forbid"`) ;
  - le catalogue de v2e6 égal à celui de main par empreinte (`b7e027a39069` / `53a764bb976d`, section 13.5) ;
  - le compteur de questions corrigé, qui reproduit le départ sur le lot 0 de l'étape 6 (E10, E18, L24) ;
  - l'instrument G5 : vert sur une conversation conforme, témoins A à F rouges, panne comptée en échec.
- Suite complète, `OFFLINE_JUDGE_TESTS=1` : 3812 verts, 43 ignorés, 0 échec.

## Fumée payante : G5-02 et G5-06 en `v2e5` (9 tours)

Commande : `run --version v2e5 --banc g5 --tag 2026-09-27_v2e5 --limite G5-02,G5-06 --plafond-mistral 1.00`, jouée à
13h44-13h59 UTC.

- **Coût** : 0,480 USD (registre `budget.json`), plafond du palier 1,00.
- **Pannes** : 0. **Latence** : médiane 94,1 s, p90 122,1 s, maximum 122,07 s (≤ 125).
- **API très lente** : 28,18 s par millier de jetons de sortie en médiane (lanceur). L'étape 4 était à 11,2-11,9, et le
  seuil de la sonde est à 15 au p90 (E6-8).
- **Secours : 3 sur 9**, tous sur un appel coupé à l'échéance de 120 s :
  - G5-02 t0 : secours vide, 120,28 s ; le profil était pourtant enregistré avant l'échéance ;
  - G5-06 t0 : secours vide, 122,07 s ;
  - G5-06 t1 : secours « fiches », 120,58 s.
- **Garanties** : chiffres adossés 9/9, citations rendues 9/9.
- **Instrument** : `python -m src.eval.multiversion.gate_g5 --tag 2026-09-27_v2e5 --fichier v2e5__g5.jsonl --limite
  G5-02,G5-06`, sortie `palier0/gate_g5.json` (traces rangées dans `palier0/v2e5__g5.jsonl` avant le palier 1), témoins rouges. B n'a pas de tour vert à falsifier : ces 2 conversations
  n'ont aucun tour « liste interdite ».

| contrôle | résultat |
|---|---|
| A règles 1 et 2 | 9/9 (les secours vides ne posent pas de question) |
| C candidats de redemande | 2 (G5-02 t3 et t4). Relus : ce sont des offres (« Veux-tu que je compare ces 4 IFSI [...] accès des terminales techno ? »). « techno » déclenche le thème bac : faux positifs, et aucune redemande |
| D profil | 11/11 ; « Clermont » envoyé directement comme « Clermont-Ferrand » par le modèle |
| E usage | 3/3 ; Toulouse aux 5e et 6e messages, hors de la fenêtre de 6 messages |
| F continuité | 7/7 |

Le seuil P1 (44 sur 45) ne s'applique qu'au gate complet. Le « non tenu » du fichier ne dit rien d'autre.

## À décider avant le palier 1

À cette vitesse de l'API, 3 tours sur 9 tombent en secours. Le G5 avant/après en serait contaminé des deux côtés.
Proposition : lancer la sonde de l'étape 6 (10 appels, environ 0,02 USD) juste avant le palier 1, et appliquer la règle
E6-8 (report au-delà de 15 s par millier au p90).

Correctif d'instrument fait après la fumée, avant toute lecture de critère : option `--limite` de `gate_g5.py`. Sans
elle, les 10 conversations non jouées étaient comptées en panne. Le fichier ainsi produit a été retiré.

## Sonde avant le palier 1 (27/09, 20h24 UTC, autorisée par Jarvis à 20h23)

`docs/cerveau/etape5/mesures/sonde_vitesse.py` (copie de celle de l'étape 6, prompt v3, 10 appels), sortie
`sonde_vitesse.json` à côté du script. Résultat :
- médiane 4,39 s par millier de jetons de sortie ;
- p90 4,68, sous le seuil de 15 (E6-8) : palier 1 possible ;
- coût 0,0753 USD, au registre du tag. L'estimation était de 0,02 : je n'ai pas relu le coût réel de la sonde de
  l'étape 6 avant d'écrire ce chiffre.
