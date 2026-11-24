"""Appel du cerveau chez Mistral en flux, pour basculer chez Scaleway quand Mistral est muet ou très lent (B685, ordre
2026-11-24-1805, go de Jarvis du 24/11 sur la conception).

Pourquoi : le 24/11 à midi, le tour témoin `bts_info` a passé 171,03 s sur un seul appel au cerveau chez Mistral
(1 486 jetons, environ 8,7 jetons par seconde), puis l'échéance, sans bascule : sans flux, le client ne voit rien avant
la réponse complète (`results/demo/2026-11-24-cerveau-mistral-prod-temoins/RAPPORT.md`). Le banc de Claudette 1 du même
jour a eu des appels de 98 à 207 s à 4,2 à 14,4 jetons par seconde. Mesure et options comparées :
`docs/fiabilite/b685/MESURE.md`.

Ce transport se place sous le client SDK de Mistral, comme `flux_scaleway.TransportFlux` sous celui de Scaleway, et
n'en change que les points d'accroche :
- **Seul le cerveau passe en flux** (`modeles`, par défaut `zai-glm-5-3`) : le filtre (`mistral-small`) et l'embedding
  passent tels quels.
- **Pas de `stream_options`** : la sonde du 24/11 (`docs/fiabilite/b685/sonde/`) établit que Mistral rend l'usage (cache
  et raisonnement compris) dans le dernier morceau sans lui ; qu'il accepte `stream_options` n'est pas établi, et un
  422 ne bascule pas.
- **Rassemblement propre à Mistral** : le raisonnement arrive en morceaux `thinking` dans `content` (une liste), le
  texte en chaîne ; la réponse rendue au SDK a la forme sans flux de Mistral (`content` = `[thinking, text]`), même
  forme lue par le SDK qu'un appel sans flux (sonde du 24/11, comparateur rouge sur le rassemblement de Scaleway).
- **Silence** : `flux_scaleway.SILENCE_S` (15 s), au-dessus du plus long premier octet de GLM chez Mistral en flux,
  12,0 s sur 75 appels du rejeu du 20/10 (`docs/fiabilite/b172/MESURE.md`, section 2).
- **Débit** : à partir de `FENETRE_S` de temps actif après le premier octet, à chaque paquet reçu, moins de
  `CARACTERES_MIN` caractères (texte, raisonnement, arguments d'outils) sur les `FENETRE_S` dernières secondes de temps
  actif lève `FournisseurLent`, une erreur réseau qui n'est pas un dépassement de temps : `cerveau.doit_basculer` la
  rejoue chez Scaleway. Un flux qui écrit au moins à ce débit jusqu'à l'échéance reste un dépassement de temps, sans
  bascule (P1 : emballement).
- **Temps actif** : un trou entre deux paquets n'y compte que pour `TROU_S` au plus. Un trou relève du silence, déjà
  surveillé à 15 s : le débit ne juge que le temps où les octets arrivent (relecture indépendante du 24/11 : sans cela,
  une pause normale de plus de 9,5 s au débit normal le plus bas faisait basculer à tort).
- Après la raison de fin, plus aucun contrôle (`flux_scaleway.TransportFlux`) : une réponse finie n'est jamais jetée.

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_CERVEAU`, jamais posés en prod :
- `silence_mistral_ignore` : le silence n'est plus surveillé chez Mistral ;
- `lenteur_ignoree` : le débit n'est plus contrôlé (le défaut du 24/11 revient) ;
- `pause_comptee` : un trou compte pour sa durée entière dans la fenêtre (le défaut de la relecture revient) ;
- `controle_apres_fin` (dans `flux_scaleway`) : le contrôle continue après la raison de fin.
"""
from __future__ import annotations

from collections import deque

import httpx

from src.api.flux_scaleway import SILENCE_S, TransportFlux

# Mesure : `docs/fiabilite/b685/MESURE.md`. Débit après le premier octet, GLM chez Mistral en flux : 38,2 jetons par
# seconde au plus bas sur 75 appels aboutis du rejeu du 20/10. Appels lents du 24/11 (sans flux, premier octet compris) :
# 4,2 à 14,4 jetons par seconde. 20 jetons par seconde : sous la moitié du plus lent appel normal, au-dessus du plus
# rapide des appels lents.
DEBIT_MIN_JETONS_S = 20.0
# Fenêtre de 20 s : 400 jetons attendus au seuil, assez pour ne pas juger sur un paquet ; elle commence au premier octet,
# déjà borné par le silence.
FENETRE_S = 20.0
# 3,87 caractères par jeton : médiane de 37 appels de GLM chez Mistral au rejeu du 20/10 (caractères de raisonnement
# sur jetons de raisonnement, de 2,88 à 4,48). Aux bornes : un appel à 38,2 jetons par seconde rend au moins 2 200
# caractères en 20 s (2,88 par jeton) ; un appel à 14,4 en rend au plus 1 290 (4,48 par jeton).
CARACTERES_PAR_JETON = 3.87
CARACTERES_MIN = round(DEBIT_MIN_JETONS_S * FENETRE_S * CARACTERES_PAR_JETON)
# Trou compté au plus 2 s dans le temps actif. Borne haute : au débit normal le plus bas (38,2 jetons par seconde, environ
# 148 caractères par seconde), une pause de durée quelconque laisse au moins 148 x (20 - 2) = 2 664 caractères sur la
# fenêtre, au-dessus de 1 548 ; il faudrait cinq trous de plus de 2 s dans 20 s de temps actif pour basculer. Borne basse :
# un flux lent reste vu, car le débit en temps actif n'est jamais inférieur au débit réel. Un trou plus long que TROU_S
# l'augmente (n caractères comptés sur TROU_S au lieu de la durée du trou) : un flux à 8,7 jetons par seconde (témoin de
# midi du 24/11) reste sous le seuil tant que ses paquets font moins de 155 caractères (environ 40 jetons). Paquets
# mesurés à la sonde du 24/11 : 3,3 et 3,5 jetons en moyenne (36 jetons en 11 morceaux, 430 en 124), un paquet toutes
# les 0,4 s à 8,7 jetons par seconde, sous TROU_S.
TROU_S = 2.0


class FournisseurLent(httpx.TransportError):
    """Mistral écrit sous le débit minimal sur une fenêtre entière : panne lente, pas emballement (B685)."""


def _sabotage() -> str | None:
    from src.api.cerveau import _sabotage as s
    return s()


def _parts(delta: dict) -> tuple[list[str], list[str]]:
    """Raisonnement et texte d'un `delta` de Mistral : `content` en chaîne, ou liste de morceaux `thinking` et `text`."""
    pense, texte = [], []
    c = delta.get("content")
    if isinstance(c, str):
        texte.append(c)
    elif isinstance(c, list):
        for p in c:
            if not isinstance(p, dict):
                continue
            if p.get("type") == "thinking":
                pense += [x.get("text") or "" for x in p.get("thinking") or [] if isinstance(x, dict)
                          and x.get("type") == "text"]
            elif p.get("type") == "text":
                texte.append(p.get("text") or "")
    return pense, texte


def caracteres(morceau: dict) -> int:
    """Caractères écrits par le modèle dans un morceau : raisonnement, texte et arguments d'outils."""
    n = 0
    for ch in morceau.get("choices") or []:
        d = ch.get("delta") or {}
        pense, texte = _parts(d)
        n += sum(map(len, pense)) + sum(map(len, texte))
        for tc in d.get("tool_calls") or []:
            a = (tc.get("function") or {}).get("arguments")
            n += len(a) if isinstance(a, str) else 0
    return n


def rassembler_mistral(morceaux: list[dict]) -> dict:
    """Réponse sans flux de Mistral (`chat.completion`) à partir des morceaux : `content` en liste (`thinking` fermé, puis
    `text` s'il y a du texte), appels d'outils recollés par index (les morceaux suivants portent `name` vide), raison de
    fin et usage du dernier morceau. Forme de la réponse sans flux : sonde du 24/11."""
    tete = next((m for m in morceaux if m.get("choices") is not None), morceaux[0] if morceaux else {})
    pense, texte, outils, fin, usage = [], [], {}, None, None
    for m in morceaux:
        if m.get("usage"):
            usage = m["usage"]
        for ch in m.get("choices") or []:
            fin = ch.get("finish_reason") or fin
            d = ch.get("delta") or {}
            p, t = _parts(d)
            pense += p
            texte += t
            for i, tc in enumerate(d.get("tool_calls") or []):
                k = tc.get("index", i)
                a = outils.setdefault(k, {"id": None, "type": "function",
                                          "function": {"name": None, "arguments": ""}, "index": k})
                a["id"] = tc.get("id") or a["id"]
                f = tc.get("function") or {}
                a["function"]["name"] = f.get("name") or a["function"]["name"]
                if isinstance(f.get("arguments"), str):
                    a["function"]["arguments"] += f["arguments"]
    contenu = ([{"type": "thinking", "thinking": [{"type": "text", "text": "".join(pense)}], "closed": True}]
               if pense else []) + ([{"type": "text", "text": "".join(texte)}] if "".join(texte) else [])
    message = {"role": "assistant", "tool_calls": [outils[k] for k in sorted(outils)] or None, "content": contenu or None}
    return {"id": tete.get("id"), "object": "chat.completion", "created": tete.get("created"), "model": tete.get("model"),
            "choices": [{"index": 0, "message": message, "finish_reason": fin}], "usage": usage}


class TransportFluxMistral(TransportFlux):
    """Transport du client Mistral quand le cerveau y est servi avec Scaleway en secours (`src/api/v2.py`). `mesure`
    porte aussi `fenetre_min_car` : le plus petit nombre de caractères reçus sur une fenêtre entière de l'appel (None si
    l'appel a fini avant la première fenêtre), relevé pour la surveillance des bascules pour lenteur."""

    nom = "Mistral"

    def __init__(self, interne: httpx.BaseTransport | None = None, silence_s: float = SILENCE_S, horloge=None,
                 modeles: tuple[str, ...] | None = None, fenetre_s: float = FENETRE_S,
                 caracteres_min: int = CARACTERES_MIN, trou_s: float = TROU_S):
        kw = {} if horloge is None else {"horloge": horloge}
        super().__init__(interne, silence_s=silence_s, **kw)
        if modeles is None:
            from src.v2.pipeline import MODELE
            modeles = (MODELE,)
        self.modeles = tuple(modeles)
        self.fenetre_s = fenetre_s
        self.caracteres_min = caracteres_min
        self.trou_s = trou_s
        self._fenetre: deque = deque()     # (temps actif, caractères reçus) par paquet
        self._dernier: float | None = None
        self._actif = 0.0

    def _en_flux(self, corps: dict) -> bool:
        return not corps.get("stream") and corps.get("model") in self.modeles

    def _preparer(self, corps: dict) -> None:
        corps["stream"] = True

    def _rassembler(self, morceaux: list[dict]) -> dict:
        return rassembler_mistral(morceaux)

    def _silence_ignoree(self) -> bool:
        return _sabotage() == "silence_mistral_ignore"

    def _debut(self, mesure: dict) -> None:
        self._fenetre, self._dernier, self._actif = deque(), None, 0.0
        mesure["fenetre_min_car"] = None

    def _controle(self, maintenant: float, nouveaux: list[dict], mesure: dict) -> None:
        if self._dernier is not None:
            trou = maintenant - self._dernier
            self._actif += trou if _sabotage() == "pause_comptee" else min(trou, self.trou_s)
        self._dernier = maintenant
        self._fenetre.append((self._actif, sum(caracteres(m) for m in nouveaux)))
        while self._fenetre and self._fenetre[0][0] < self._actif - self.fenetre_s:
            self._fenetre.popleft()
        if self._actif < self.fenetre_s:
            return
        recus = sum(n for _, n in self._fenetre)
        mesure["fenetre_min_car"] = recus if mesure["fenetre_min_car"] is None else min(mesure["fenetre_min_car"], recus)
        if recus < self.caracteres_min and _sabotage() != "lenteur_ignoree":
            raise FournisseurLent(f"Mistral : {recus} caractères en {self.fenetre_s:g} s de temps actif, sous "
                                  f"{self.caracteres_min} ({self._actif:.1f} s actives après le premier octet)")
