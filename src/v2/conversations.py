"""La mémoire des conversations du v2, côté serveur (contrat du cerveau, section 4 ; CONTRAT-etape5, K4, choix E5-5 de
Matteo, 10922).

Une conversation = un identifiant opaque donné par le client, et l'état du pipeline (profil, valeurs rendues par les
outils, historique). L'état vit en mémoire du processus, rien n'est écrit sur disque, et il disparaît après
`ttl_s` secondes d'inactivité : rien n'est gardé après la conversation (Q3 = a du contrat du cerveau). Le nombre de
conversations est borné : au-delà, la moins récemment utilisée est oubliée.

Un seul processus : le Dockerfile de main impose `--workers 1` (l.44-46, relu le 27/09). Plusieurs instances
demanderaient une affinité de session ou un stockage partagé (CONTRAT-etape5, section 8), non traité ici.

Leviers de falsification (règle 9), ORIENTIA_SABOTAGE_V2 :
- `profil_perdu` : chaque lecture rend un état neuf ;
- `sans_expiration` : une conversation inactive n'expire jamais.
"""
from __future__ import annotations

import os
import threading
import time
from collections import OrderedDict
from typing import Callable

from src.v2.pipeline import EtatConversation

# 2 h d'inactivité : durée choisie par Matteo (E5-5), supposée, aucune donnée d'usage (CONTRAT-etape5, section 12).
TTL_DEFAUT_S = 7200.0
MAX_CONVERSATIONS = 5000        # borne de mémoire, supposée (aucune mesure de charge, section 12)
SABOTAGES = ("profil_perdu", "sans_expiration")


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_V2") or None
    return s if s in SABOTAGES else None


def ttl_env() -> float:
    """`ORIENTIA_V2_TTL_S` règle la durée d'inactivité, sinon 2 h."""
    brut = os.environ.get("ORIENTIA_V2_TTL_S")
    return float(brut) if brut else TTL_DEFAUT_S


class Memoire:
    def __init__(self, ttl_s: float | None = None, max_conversations: int = MAX_CONVERSATIONS,
                 horloge: Callable[[], float] = time.monotonic):
        self.ttl_s = ttl_env() if ttl_s is None else ttl_s
        self.max = max_conversations
        self.horloge = horloge
        self._etats: OrderedDict[str, tuple[float, EtatConversation]] = OrderedDict()
        self._verrou = threading.Lock()

    def _purger(self, maintenant: float) -> None:
        if _sabotage() == "sans_expiration":
            return
        for cid in [c for c, (vu, _) in self._etats.items() if maintenant - vu > self.ttl_s]:
            del self._etats[cid]

    def etat(self, cid: str) -> EtatConversation:
        """L'état de la conversation, ou un état neuf (conversation nouvelle ou expirée). Lire compte comme activité."""
        if not cid:
            raise ValueError("identifiant de conversation vide")
        with self._verrou:
            maintenant = self.horloge()
            self._purger(maintenant)
            vu = self._etats.pop(cid, None)
            etat = vu[1] if vu is not None and _sabotage() != "profil_perdu" else EtatConversation()
            self._etats[cid] = (maintenant, etat)
            while len(self._etats) > self.max:
                self._etats.popitem(last=False)
            return etat

    def oublier(self, cid: str) -> None:
        with self._verrou:
            self._etats.pop(cid, None)

    def __len__(self) -> int:
        with self._verrou:
            self._purger(self.horloge())
            return len(self._etats)
