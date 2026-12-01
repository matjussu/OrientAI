"""Le prompt de conseiller, lu tel quel dans `docs/cerveau/`.

- v0 : CONTRAT-etape3, section 7 (`docs/cerveau/etape3/prompt_conseiller_v0.txt`) ;
- v1 : CONTRAT-etape4, section 5 (`docs/cerveau/etape4/prompt_conseiller_v1.txt`), validé tel quel par Matteo le
  26/09 à 16h10 (Telegram 10808) : son sha256 est figé ici, et un fichier modifié refuse de se charger ;
- v2 : CONTRAT-etape6, section 5.1 (`docs/cerveau/etape6/prompt_conseiller_v2.txt`), validé tel quel par Matteo le
  27/09 à 02h33 (Telegram 10878, E6-5), figé de la même façon ;
- v3 : CONTRAT-etape5, section 4.1 (`docs/cerveau/etape5/prompt_conseiller_v3.txt`, une ligne de plus que le v2 : la
  règle 3 alignée sur le contrat), validé tel quel par Matteo le 27/09 à 13h33 UTC (Telegram 10922, E5-1) ;
- v4 : CONTRAT-forme-lotB, section 6 (`docs/cerveau/forme/prompt_conseiller_v4.txt`, le v3 dont seule la ligne 58
  change : la consigne du marqueur `[[id]]`), validé mot pour mot par Matteo le 01/10 (Telegram 11080, choix L3 = P-a,
  texte lu dans le message 11077 de Jarvis) ;
- v5 : contrat Métiers v0.6, section 1.1 (`docs/cerveau/metiers/prompt_conseiller_v5.txt`, le v4 à l'octet plus la
  section « Métiers », insérée avant « Tes recherches » par script depuis le bloc du contrat), validé mot pour mot par
  Matteo le 06/10 (Telegram 11645, relayé par Jarvis) ;
- v6 : ajout à l'ordre 2026-10-07-1423 (`docs/cerveau/metiers/prompt_conseiller_v6.txt`, le v5 dont trois lignes
  changent : l.3 sans « session 2025 », l.17 l'année propre à chaque chiffre, l.51 une liste n'est complète que si
  l'outil le dit), écrit par `docs/cerveau/metiers/v6_depuis_v5.py` depuis les textes validés mot pour mot par Matteo
  le 07/10 (Telegram 11746, relayés par Jarvis).
- v7 : lot v2 « forme, routeur, repères » (`docs/cerveau/v2/prompt_conseiller_v7.txt`, réécrit d'un bloc depuis la v6 :
  Claire, voix A, registre de la personne, sans jargon interne ; table `docs/cerveau/v2/TABLE-v6-v7.md`), relu par Jarvis
  et validé par Matteo le 13/10 (Telegram 12313, ordre 2026-10-13-1305).
- v7.1 : suite du banc v2k (`docs/cerveau/v2/prompt_conseiller_v7_1.txt`, écrit par `docs/cerveau/v2/v71_depuis_v7.py`
  depuis la v7 à l'octet : la cible de 150 à 250 mots remplacée par « complète sur la question posée, brève sur le
  reste », et un principe de recherche en tête de « Tes recherches ») ; décidée par Matteo le 13/10 (Telegram 12368),
  diff relu et validé par Jarvis avec une retouche.
- v8 : lot 1 éco-gestion, ordre 2026-10-22-1450 (`docs/cerveau/v2/prompt_conseiller_v8.txt`, écrit par
  `docs/cerveau/v2/v8_depuis_v71.py` depuis la v7.1 à l'octet : la section « Hors des maths, de l'informatique et de la
  santé » devient « Hors des domaines couverts », et sa phrase vient de l'emplacement {{PERIMETRE}}, rempli par le code
  depuis la base, `src/v2/perimetre.py`) ; validé par Matteo le 22/10 dans le terminal de Claudette 2, avec la phrase
  de périmètre rendue au commit 20b19be6.
- v10 : lot Dauphine, version v2t, ordre 2026-10-30-0840 (`docs/cerveau/v2/prompt_conseiller_v10.txt`, écrit par
  `docs/cerveau/v2/v10_depuis_v8.py` depuis la v8 à l'octet : le site de quelques universités parmi les sources, une
  puce « selon l'université », l'exception des métiers cités par une université, la désignation d'une fiche du site).
  Nom donné par Jarvis le 30/10 (la v9 existe sur la branche de Claudette 2). Validée par Matteo le 30/10 (13863,
  relayé par Jarvis : les 4 changements, diff v8 -> v10).
- v11 : mémoire de l'élève, version v2w, ordre 2026-11-14-1900 (`docs/cerveau/v2/prompt_conseiller_v11.txt`, écrit par
  `docs/cerveau/v2/v11_depuis_v10.py` depuis la v10 à l'octet : trois puces sous la règle de la l.57, lues dans
  `src/v2/memoire_textes.json`, recopiées par script depuis PLAN-MOTEUR 3.2). Puces validées par Matteo (15372, 15378).
  Le fichier lui-même (sha ci-dessous) reste à comparer par Jarvis au texte validé.
- v12 : version v2x, ordre 2026-11-30-1950 (`docs/cerveau/v2/prompt_conseiller_v12.txt`, écrit par
  `docs/cerveau/v2/v12_depuis_v11.py` depuis la v11 à l'octet : l.7 et l.24, le taux d'accès dans les mots de la phrase
  validée par Matteo le 30/11 (16149, B484) ; l.47, le salaire du débutant selon l'Onisep que rend metiers (B779)).
  Texte VALIDÉ par Matteo le 01/12 (Telegram 16166 à 16170, ordre 2026-12-01-0825) : l.24, la définition du taux
  d'accès dans la consigne, mot pour mot ; l.7 sans l'exemple du taux d'accès ; l.47 telle que proposée. Avant : la
  proposition servie du 30/11, b426e2d6aa04, reste écrite par `--l24 fiche --l7 recrite`.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

DOSSIER = Path(__file__).resolve().parents[2] / "docs/cerveau"
CHEMINS = {"v0": DOSSIER / "etape3/prompt_conseiller_v0.txt", "v1": DOSSIER / "etape4/prompt_conseiller_v1.txt",
           "v2": DOSSIER / "etape6/prompt_conseiller_v2.txt", "v3": DOSSIER / "etape5/prompt_conseiller_v3.txt",
           "v4": DOSSIER / "forme/prompt_conseiller_v4.txt", "v5": DOSSIER / "metiers/prompt_conseiller_v5.txt",
           "v6": DOSSIER / "metiers/prompt_conseiller_v6.txt", "v7": DOSSIER / "v2/prompt_conseiller_v7.txt",
           "v7.1": DOSSIER / "v2/prompt_conseiller_v7_1.txt", "v8": DOSSIER / "v2/prompt_conseiller_v8.txt",
           "v10": DOSSIER / "v2/prompt_conseiller_v10.txt", "v11": DOSSIER / "v2/prompt_conseiller_v11.txt",
           "v12": DOSSIER / "v2/prompt_conseiller_v12.txt"}
# sha256 du FICHIER validé (octets), celui que Jarvis a comparé à la pièce jointe reçue par Matteo (cmp identique).
VALIDES = {"v1": "145f0dd5a53c7b91b3393d0c111a795345125aba1a1641dc2559f14943e02352",
           "v2": "7df9873cc206db5eac610608993a4759947f9e3edf1a414a351caf4c83a7fde6",
           "v3": "b891c4ecff1bb243c9386481572ddaa0d16d420d03853df331ac4d71a5d5f2ce",
           "v4": "380505e5c9ffe5095c73cac53df92c71dd3aa95f6620f14b955c08eb2992916c",
           "v5": "7c410e00efb76001ba97960146ac7a9732432ef9214cb0cf4d954eee4482cfd4",
           "v6": "733f41e451a5731cc85f48812f5a9cb190d2febdfed3f1986042190e80183443",
           "v7": "2bd4e134727df984d8d586eca1f06e9cf43ff7115f8ec5f0ddef778495b65f43",
           "v7.1": "e1c46652af9e684381b79b3e5e96169114701045a2925ff6f4a76df9d6ae65f1",
           "v8": "6cc3df7891b47eb46a9f7409395549301f383bd70462cebb685cee483184eec1",
           "v10": "8c50fd5d24421a0c44b8979fb21acfe588c21c4dac5da62f23d7b3dac7c192b6",
           "v11": "b76f2e49189ea79747a4d71368e0ce15714f223e36652d6bea65345c2e961ee3",
           "v12": "4e813486401206b23627221e6eb645f04948f59c2e7ac5a9e8d69780beab51b7"}


class PromptModifie(RuntimeError):
    pass


def _lire(version: str) -> str:
    octets = CHEMINS[version].read_bytes()
    attendu = VALIDES.get(version)
    if attendu and hashlib.sha256(octets).hexdigest() != attendu:
        raise PromptModifie(f"prompt {version} modifié depuis sa validation (sha256 attendu {attendu[:12]})")
    return octets.decode("utf-8").strip()


TEXTES = {v: _lire(v) for v in CHEMINS}
SHAS = {v: hashlib.sha256(t.encode("utf-8")).hexdigest() for v, t in TEXTES.items()}
SHAS_FICHIER = {v: hashlib.sha256(c.read_bytes()).hexdigest() for v, c in CHEMINS.items()}
# Compatibilité avec l'étape 3 (empreinte de la version `v2` du lanceur).
TEXTE, SHA = TEXTES["v0"], SHAS["v0"]


MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
        "décembre")


def note_date(jour) -> str:
    """Lot v2l, C1 (V-SAN-10.0 du banc v2k : le modèle ne recevait aucune date et plaçait la rentrée d'une élève de
    terminale en 2026 au lieu de 2027). L'année scolaire commence le 1er septembre ; de janvier à août, la terminale de
    l'année en cours entre dans le supérieur à la rentrée de la même année civile."""
    rentree = jour.year + 1 if jour.month >= 9 else jour.year
    quantieme = "1er" if jour.day == 1 else str(jour.day)
    return (f"Repère de date (donné par le système) : nous sommes le {quantieme} {MOIS[jour.month - 1]} {jour.year}, "
            f"année scolaire {rentree - 1}-{rentree}. Un élève en terminale cette année entre dans le supérieur à la "
            f"rentrée {rentree}.")


EMPLACEMENT_PERIMETRE = "{{PERIMETRE}}"


def systeme(profil: dict, version: str = "v1", perimetre: str | None = None, memoire: dict | None = None) -> str:
    """v8 : `perimetre` remplit l'emplacement {{PERIMETRE}} (phrase calculée depuis la base) ; un prompt qui porte
    l'emplacement refuse de se rendre sans elle, et une phrase donnée à un prompt sans emplacement est refusée aussi."""
    bloc = json.dumps(profil, ensure_ascii=False) if profil else "(vide : l'élève n'a encore rien dit de lui)"
    texte = TEXTES[version]
    if (EMPLACEMENT_PERIMETRE in texte) != (perimetre is not None):
        raise ValueError(f"prompt {version} : emplacement du périmètre et phrase de périmètre ne vont pas ensemble")
    if perimetre is not None:
        texte = texte.replace(EMPLACEMENT_PERIMETRE, perimetre)
    if memoire is None:
        return f"{texte}\n\nProfil de l'élève, tel qu'enregistré dans cette conversation : {bloc}"
    return f"{texte}\n\n{bloc_memoire(profil, memoire)}"


def _jour_et_mois(iso: str) -> str:
    a, m, j = (int(x) for x in iso[:10].split("-"))
    return f"{'1er' if j == 1 else j} {MOIS[m - 1]}"


def bloc_memoire(profil: dict, memoire: dict) -> str:
    """v2w : le bloc de mémoire validé tel quel par Matteo (15389, PLAN-MOTEUR 3.1), lu dans `src/v2/memoire_textes.json`.
    Ligne 1 toujours ; ligne 2 s'il y a des résumés ; ligne 3 s'il y a une proposition en attente. Puis Ma liste, si elle
    est offerte (PLAN-MOTEUR 4 bis). `memoire` : `resumes` [{date, texte}], `en_attente` [(champ, avant, valeur)],
    `liste` [(nom, id)]."""
    from src.v2.memoire import TEXTES
    l1, l2, l3 = TEXTES["bloc"]
    vu = json.dumps(profil, ensure_ascii=False) if profil else "(vide : l'élève n'a encore rien dit de lui)"
    lignes = [l1.replace("{profil JSON}", vu)]
    if memoire.get("resumes"):
        tete = l2.split(" : ", 1)[0]
        lignes.append(f"{tete} : " + " ; ".join(f"{_jour_et_mois(r['date'])} : {r['texte']}" for r in memoire["resumes"]))
    if memoire.get("en_attente"):
        gabarit = l3.split(" : {champ}", 1)
        entrees = " ; ".join(f"{c} : {a} devient {v}" for c, a, v in memoire["en_attente"])
        lignes.append(f"{gabarit[0]} : {entrees}" + gabarit[1].split("{valeur}", 1)[1])
    if memoire.get("liste"):
        lignes.append("Ma liste de l'élève : " + " ; ".join(f"{n} [[{i}]]" for n, i in memoire["liste"]))
    lignes += memoire.get("echeances") or []          # M5 (R1) : lignes écrites par `src/v2/memoire.lignes_echeances`
    return "\n".join(lignes)
