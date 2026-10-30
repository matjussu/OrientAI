"""Collecte polie des pages d'un site d'université, avec cache local hors git.

Ordre 2026-10-22-1435 (cartographie de dauphine.psl.eu). Lecture seule, aucune écriture dans la base C.

Règles tenues par le code, pas par la discipline de l'appelant :
- robots.txt lu une fois par session et appliqué selon la RFC 9309 (classe Robots : jokers `*` et `$`, la règle la
  plus longue l'emporte, Allow à égalité) ; une URL interdite lève RobotsInterdit, on ne la demande jamais, et une page
  interdite déjà en cache n'est pas relue ;
- au plus une requête par seconde (INTERVALLE), mesurée entre deux départs de requête ;
- user-agent identifié (UA) ;
- chaque réponse est écrite dans le cache, et chaque consultation ajoute une ligne à index.jsonl avec l'URL demandée,
  l'URL finale, le statut, la date de consultation (UTC) et l'empreinte du corps. La provenance d'une donnée se lit là.

Levier de falsification (règle 9), ORIENTIA_SABOTAGE_COLLECTE, jamais posé hors des tests :
- « robots » : la vérification de robots.txt est sautée ;
- « cadence » : l'intervalle entre deux requêtes tombe à zéro ;
- « normalisation » : l'URL n'est plus normalisée avant la consultation du cache ;
- « budget » : le budget de requêtes n'arrête plus la passe.
tests/universites/test_collecte.py exige que chaque garde rougisse sous son levier.

Pourquoi pas urllib.robotparser : il ne connaît pas le joker. Mesure du 22/10 sur le robots.txt de Dauphine, règle
`Disallow: /formations/detail-de-lue/*` : can_fetch rend True pour /formations/detail-de-lue/ue/X (le `*` est lu comme
un caractère). Le collecteur s'en servait et a demandé 212 pages interdites de 12:50:27 à 12:54:05 UTC avant d'être
arrêté (incident signalé à Jarvis le 22/10). tests/universites/test_collecte.py rejoue ce cas avec le robots.txt réel.

Deux gardes au moment de la requête, demandées par Jarvis après les deux écarts du 22/10 (l'essai à blanc ne voit que
les liens déjà connus) :
- toute URL est normalisée (https, hôte en minuscules, sans fragment ni « / » final) avant la consultation du cache :
  une page déjà dans l'index n'est jamais redemandée sous une autre écriture. Écart évité : 589 pages redemandées en
  http:// de 12:57 à 13:08 UTC ;
- budget de requêtes par passe (`budget`) : le dépasser lève BudgetDepasse et arrête la passe.

Le cache vit par défaut dans ~/.cache/orientia-universites/<site>/ : hors du dépôt, et hors du worktree pour survivre
à son retrait.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.request
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

UA = "OrientAI-cartographie/0.2 (+https://clairiere.eu)"
INTERVALLE = 1.0
CACHE_RACINE = Path.home() / ".cache" / "orientia-universites"


class RobotsInterdit(Exception):
    pass


class BudgetDepasse(Exception):
    pass


def normaliser_url(url: str) -> str:
    s = urlsplit(url)
    return urlunsplit(("https", s.netloc.lower(), s.path.rstrip("/"), s.query, ""))


class Robots:
    """robots.txt selon la RFC 9309, sections 2.2 et 2.2.2.

    Groupe retenu : celui dont une ligne user-agent égale le jeton produit de notre UA (avant le « / »), sinon le
    groupe « * ». Règle retenue : la correspondance la plus longue (longueur du motif) ; à égalité, Allow l'emporte.
    `*` vaut toute suite de caractères, `$` en fin de motif ancre la fin. Le motif s'applique au chemin + requête.
    """

    def __init__(self, texte: str, ua: str):
        self.jeton = ua.split("/", 1)[0].strip().lower()
        groupes: list[tuple[set[str], list[tuple[str, str]]]] = []
        agents: set[str] = set()
        regles: list[tuple[str, str]] = []
        dans_regles = False
        for brute in texte.splitlines():
            ligne = brute.split("#", 1)[0].strip()
            if ":" not in ligne:
                continue
            cle, val = (x.strip() for x in ligne.split(":", 1))
            cle = cle.lower()
            if cle == "user-agent":
                if dans_regles:
                    groupes.append((agents, regles))
                    agents, regles, dans_regles = set(), [], False
                agents.add(val.lower())
            elif cle in ("allow", "disallow"):
                dans_regles = True
                if val:
                    regles.append((cle, val))
        if agents:
            groupes.append((agents, regles))
        propres = [r for a, r in groupes if self.jeton in a]
        self.regles = [x for r in (propres or [r for a, r in groupes if "*" in a]) for x in r]

    @staticmethod
    def _rx(motif: str) -> re.Pattern:
        fin = motif.endswith("$")
        corps = motif[:-1] if fin else motif
        return re.compile("".join(".*" if c == "*" else re.escape(c) for c in corps) + ("$" if fin else ""))

    def autorise(self, url: str) -> bool:
        s = urlsplit(url)
        chemin = (s.path or "/") + (f"?{s.query}" if s.query else "")
        meilleure: tuple[int, bool] | None = None
        for nature, motif in self.regles:
            if self._rx(motif).match(chemin):
                cle = (len(motif), nature == "allow")
                if meilleure is None or cle > meilleure:
                    meilleure = cle
        return True if meilleure is None else meilleure[1]


@dataclass
class Page:
    url: str
    url_finale: str
    statut: int
    consulte_le: str
    sha256: str
    chemin: Path
    depuis_cache: bool

    def texte(self) -> str:
        return self.chemin.read_text(encoding="utf-8", errors="replace")


class Collecteur:
    def __init__(self, site: str, base: str, cache: Path | None = None, hors_ligne: bool = False,
                 budget: int | None = None):
        self.base = base.rstrip("/")
        self.budget = budget
        self.cache = (cache or CACHE_RACINE / site)
        (self.cache / "pages").mkdir(parents=True, exist_ok=True)
        self.index_path = self.cache / "index.jsonl"
        self.hors_ligne = hors_ligne
        self._dernier_depart = 0.0
        self.requetes = 0
        self._index = self._lire_index()
        robots = self.lire(f"{self.base}/robots.txt", verifier_robots=False)
        self._robots = Robots(robots.texte(), UA)

    def _lire_index(self) -> dict[str, dict]:
        index: dict[str, dict] = {}
        if self.index_path.exists():
            for ligne in self.index_path.read_text(encoding="utf-8").splitlines():
                if ligne.strip():
                    e = json.loads(ligne)
                    index[e["url"]] = e
        return index

    def autorise(self, url: str) -> bool:
        return self._robots.autorise(url)

    def _chemin(self, url: str) -> Path:
        return self.cache / "pages" / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".html")

    def lire(self, url: str, rafraichir: bool = False, verifier_robots: bool = True) -> Page:
        if urlsplit(url).netloc.lower() != urlsplit(self.base).netloc.lower():
            raise ValueError(f"hors du site : {url}")
        sabotage = os.environ.get("ORIENTIA_SABOTAGE_COLLECTE")
        if sabotage != "normalisation":
            url = normaliser_url(url)
        if verifier_robots and sabotage != "robots" and not self.autorise(url):
            raise RobotsInterdit(url)
        e = self._index.get(url)
        if e and not rafraichir and Path(e["chemin"]).exists():
            return Page(e["url"], e["url_finale"], e["statut"], e["consulte_le"], e["sha256"], Path(e["chemin"]), True)
        if self.hors_ligne:
            raise FileNotFoundError(f"absent du cache (hors ligne) : {url}")
        if self.budget is not None and self.requetes >= self.budget and sabotage != "budget":
            raise BudgetDepasse(f"{self.requetes} requêtes, budget {self.budget} : passe arrêtée avant {url}")
        intervalle = 0.0 if sabotage == "cadence" else INTERVALLE
        attente = intervalle - (time.monotonic() - self._dernier_depart)
        if attente > 0:
            time.sleep(attente)
        self._dernier_depart = time.monotonic()
        self.requetes += 1
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "fr"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                statut, url_finale, corps = r.status, r.geturl(), r.read()
        except urllib.error.HTTPError as err:
            statut, url_finale, corps = err.code, url, err.read() or b""
        chemin = self._chemin(url)
        chemin.write_bytes(corps)
        e = {
            "url": url,
            "url_finale": url_finale,
            "statut": statut,
            "consulte_le": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sha256": hashlib.sha256(corps).hexdigest(),
            "chemin": str(chemin),
        }
        with self.index_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
        self._index[url] = e
        return Page(url, url_finale, statut, e["consulte_le"], e["sha256"], chemin, False)
