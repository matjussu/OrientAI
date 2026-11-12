"""Passage du modèle après les règles du caviardage (ordre 2026-11-12-1319, CONCEPTION 4.2 : « règles d'abord, puis un
modèle pour ce que les règles ratent »).

Le modèle ne réécrit JAMAIS le texte : il liste des passages et leur étiquette, et le code les retire. Un passage qui
n'est pas une sous-chaîne exacte du texte est ignoré ; une étiquette hors de la liste aussi. Ce qui est retiré de la
question l'est de la réponse (même mécanisme que les règles). Le modèle reçoit le texte DÉJÀ passé aux règles : les
identifiants forts (e-mail, téléphone, numéro, adresse, lien) n'y sont plus.

Mesure : sur le banc témoin jamais lu (`docs/relecture/bancs/caviardage_temoin.jsonl`), sur go payant.

Levier (règle 9), `ORIENTIA_SABOTAGE_RELECTURE` : `modele_ignore` (la liste du modèle n'est pas appliquée).
"""
from __future__ import annotations

import json
import os

from src.relecture.caviardage import Caviardage, _remplacer, _suivre, caviarder, plier

MAX_TOKENS = 300
TIMEOUT_MS = 10000
# Ce que le modèle peut retirer : les identifiants que les règles attrapent mal (mesure du 12/11 sur le banc témoin).
ETIQUETTES_MODELE = ("prenom", "nom", "etablissement", "employeur", "date_naissance", "adresse", "lien")

CONSIGNE = """Tu relis un échange entre un élève et Claire, l'assistante d'orientation de Clairière, AVANT qu'il soit gardé
pour améliorer Claire. Des identifiants ont déjà été remplacés par des étiquettes entre crochets ([prénom], [e-mail]...).
Tu trouves ceux qui restent. Tu ne réécris rien : tu LISTES des passages, recopiés à l'identique, lettre pour lettre.

Rends UNIQUEMENT ce JSON : {"retirer": [{"texte": "<passage exact>", "etiquette": "<etiquette>"}]}

Étiquettes :
- prenom : le prénom de l'élève ou d'un proche (parent, frère, sœur, ami, prof nommé), même en minuscules ou mal écrit ;
- nom : son nom de famille ;
- etablissement : l'établissement OÙ L'ÉLÈVE EST ACTUELLEMENT (son lycée, son collège, sa fac, son école), son nom seul ;
- employeur : l'entreprise où l'élève est ou sera apprenti ou alternant ;
- date_naissance : sa date de naissance ;
- adresse : une adresse postale restante (rue, lieu-dit, résidence) ;
- lien : un pseudo de réseau social restant.

Ne liste JAMAIS :
- une formation ou une école que l'élève VISE ou compare, même si elle porte un nom de personne (« le lycée Victor-Hugo »
  quand il veut y aller) ;
- une ville, un département, une région, un pays (la ville où vit l'élève est gardée) ;
- une classe, une spécialité, une note, un âge, une année, un montant ;
- une personne publique (écrivain, scientifique, sportif) ou un mot courant qui ressemble à un prénom ;
- Claire ou Clairière ; une étiquette déjà entre crochets.
Rien à retirer : {"retirer": []}.
"""


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_RELECTURE") or None
    return s if s == "modele_ignore" else None


def lire(brut: str, textes: list[str]) -> list[tuple[str, str]]:
    """Les passages valides : étiquette connue, sous-chaîne exacte d'un des textes, pas une étiquette déjà posée."""
    try:
        lu = json.loads(brut) if brut else {}
    except ValueError:
        return []
    sortie = []
    for x in (lu.get("retirer") if isinstance(lu, dict) else None) or []:
        if not isinstance(x, dict):
            continue
        t, e = x.get("texte"), x.get("etiquette")
        if not isinstance(t, str) or e not in ETIQUETTES_MODELE or len(t.strip()) < 2:
            continue
        t = t.strip()
        if any(t in s for s in textes if s) and "[" not in t and plier(t) not in ("claire", "clairiere"):
            sortie.append((t, e))
    return sortie


def caviarder_avec_modele(client, modele: str, question: str, reponse: str | None = None,
                          journal: list | None = None) -> tuple[Caviardage, bool]:
    """Règles, puis le modèle. Rend (caviardage, modele_ok). Modèle en panne : le caviardage des règles, `modele_ok`
    faux (l'appelant décide : pour la copie, une panne vaut « rien ne part »)."""
    regles = caviarder(question, reponse)
    corps = f"ÉLÈVE :\n{regles.question}" + (f"\n\nCLAIRE :\n{regles.reponse}" if regles.reponse else "")
    try:
        r = client.chat.complete(model=modele, max_tokens=MAX_TOKENS, temperature=0.0, timeout_ms=TIMEOUT_MS,
                                 response_format={"type": "json_object"},
                                 messages=[{"role": "system", "content": CONSIGNE}, {"role": "user", "content": corps}])
        brut = r.choices[0].message.content or ""
        trouves = lire(brut, [regles.question, regles.reponse])
        if journal is not None:     # instrument seulement : ce que le modèle a proposé, et ce que la lecture a gardé
            journal.append({"brut": brut, "gardes": trouves})
    except Exception:  # noqa: BLE001
        return regles, False
    if _sabotage() == "modele_ignore" or not trouves:
        return regles, True
    connus = regles.connus + trouves
    # Seulement les passages du modèle, sur le texte déjà caviardé : les règles ne relisent pas les étiquettes posées.
    pq = _suivre(regles.question, trouves, [])
    pr = _suivre(regles.reponse, trouves, []) if regles.reponse else []
    retraits = dict(regles.retraits)
    for p in pq + pr:
        retraits[p.etiquette] += 1
    return (Caviardage(_remplacer(regles.question, pq), _remplacer(regles.reponse, pr) if regles.reponse else regles.reponse,
                       retraits, regles.passages_question, regles.passages_reponse, connus), True)
