"""Livrable 3 : sonde chez Scaleway. glm-5.2 accepte-t-il « sans réflexion » ? Raisonnement rendu, durée, forme des
appels d'outils ; même appel en glm-5.3 pour témoin. Ordre 2026-10-26-1830, plafond 0,30 USD.

Trois temps :
0. GET /v1/models (gratuit) : identifiants GLM servis.
1. Petits appels (~40 jetons d'entrée) : chaque façon connue de couper la réflexion, sur 5.2 et 5.3 :
   - `thinking: {"type": "disabled"}` (forme Z.ai, docs.z.ai « thinking mode », lu le 26/10 par Jarvis) ;
   - `chat_template_kwargs: {"enable_thinking": false}` (forme vLLM / SGLang) ;
   - `reasoning_effort: "none"` puis `"low"` (forme OpenAI, celle que Mistral expose).
   On garde le code HTTP, les jetons de raisonnement rendus, et la présence d'un texte de raisonnement.
2. Appels réels du rôle « choisir les recherches » : le premier appel d'un tour, tel que la prod l'envoie (prompt v7.1
   profil vide + note de date, catalogue de prod de 11 outils `catalogue_v2l.json` mesuré le 26/10, question d'un élève
   du banc vertical), en glm-5.3 par défaut (témoin) puis glm-5.2 sans réflexion par la forme qui a marché au temps 1.
   Outils demandés et arguments gardés en entier, pour comparer à la main.

Clé lue par nom dans .env, dans ce processus seulement, jamais affichée. Garde-fou de dépense : un appel n'est lancé que
si la dépense cumulée plus son pire cas (entrée + `max_tokens` au tarif affiché) reste sous PLAFOND_EUR.
Usage : .venv/bin/python docs/vitesse/lot2/sondes/sonde_glm52.py <chemin .env> <sortie.json> [complement]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import httpx

DEPOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(DEPOT))
from src.v2 import prompt as prompts  # noqa: E402
from src.v2.pipeline import TEMPERATURE  # noqa: E402

SERVEUR = "https://api.scaleway.ai/v1"
PIN, POUT = 1.80, 5.50                       # EUR par million, glm-5.3 et glm-5.2 (page tarifs Scaleway, 26/10)
PLAFOND_EUR = 0.26                           # 0,30 USD à 1,15 USD/EUR, conservateur
CATALOGUE = Path.home() / "projets/_orientai-ref/vitesse-cout-2026-10-26/sondes/catalogue_v2l.json"
QUESTIONS = {   # banc vertical, premier message d'une conversation (results/multiversion/2026-10-13_recette_v2l)
    "V-INF-01.0": None, "V-SAN-03.0": None, "V-INF-17.0": None}
FORMES = {
    "thinking_disabled": {"thinking": {"type": "disabled"}},
    "enable_thinking_false": {"chat_template_kwargs": {"enable_thinking": False}},
    "effort_none": {"reasoning_effort": "none"},
    "effort_low": {"reasoning_effort": "low"},
}


def cle(env: Path, nom: str) -> str:
    for ligne in env.read_text().splitlines():
        if ligne.startswith(nom + "="):
            return ligne.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit(f"{nom} absente")


class Sonde:
    def __init__(self, k: str):
        self.h = {"Authorization": f"Bearer {k}"}
        self.depense = 0.0
        self.refus = []

    def appel(self, corps: dict, pire_entree: int) -> dict:
        pire = (pire_entree * PIN + corps.get("max_tokens", 0) * POUT) / 1e6
        if self.depense + pire > PLAFOND_EUR:
            self.refus.append(corps["model"])
            return {"saute": f"plafond : dépensé {self.depense:.4f} EUR, pire cas {pire:.4f}"}
        t0 = time.monotonic()
        r = httpx.post(f"{SERVEUR}/chat/completions", json=corps, headers=self.h, timeout=180)
        s = round(time.monotonic() - t0, 2)
        try:
            j = r.json()
        except ValueError:
            j = {"brut": r.text[:300]}
        u = j.get("usage") or {}
        cout = ((u.get("prompt_tokens") or 0) * PIN + (u.get("completion_tokens") or 0) * POUT) / 1e6
        self.depense += cout
        ch = (j.get("choices") or [{}])[0]
        m = ch.get("message") or {}
        return {"statut": r.status_code, "secondes": s, "modele_rendu": j.get("model"), "finish_reason": ch.get("finish_reason"),
                "usage": u, "cout_eur": round(cout, 5),
                "raisonnement_caracteres": len(m.get("reasoning_content") or m.get("reasoning") or ""),
                "texte": (m.get("content") or "")[:600] if isinstance(m.get("content"), str) else m.get("content"),
                "outils": [{"nom": tc["function"]["name"], "arguments": tc["function"]["arguments"]}
                           for tc in m.get("tool_calls") or []],
                "erreur": None if r.status_code == 200 else json.dumps(j, ensure_ascii=False)[:400]}


def questions() -> dict[str, str]:
    out = {}
    for x in open(DEPOT / "results/multiversion/2026-10-13_recette_v2l/v2l__vertical.jsonl"):
        l = json.loads(x)
        i = f"{l['id']}.{l['turn']}"
        if i in QUESTIONS:
            out[i] = l["question"]
    return out


def complement(env: Path, sortie: Path) -> None:
    """Second passage, ajouté après lecture du premier (26/10, 18h40) : au temps 1, glm-5.3 a rendu 0 jeton de
    raisonnement avec `reasoning_effort` « none » et « low », contre la doc Z.ai (réflexion forcée). On rejoue donc les
    appels réels en glm-5.3 « none » puis « low », sous le même plafond (dépense du premier passage reprise)."""
    res = json.loads(sortie.read_text())
    s = Sonde(cle(env, "SCALEWAY_API_KEY"))
    s.depense = res["depense_eur"]
    catalogue = json.loads(CATALOGUE.read_text())
    systeme = f"{prompts.systeme({}, 'v7.1')}\n\n{prompts.note_date(__import__('datetime').date(2026, 10, 26))}"
    res["complement"] = []
    qs = questions()
    for forme in ("effort_none", "effort_low"):
        for i, qu in qs.items():
            corps = {"model": "glm-5.3", "temperature": TEMPERATURE, "max_tokens": 6000, "tools": catalogue,
                     "tool_choice": "auto", "messages": [{"role": "system", "content": systeme},
                                                         {"role": "user", "content": qu}], **FORMES[forme]}
            a = {"question_id": i, "question": qu, "modele": "glm-5.3", "forme": forme, **s.appel(corps, 10600)}
            res["complement"].append(a)
            print(i, forme, a.get("statut"), a.get("secondes"), a.get("finish_reason"),
                  (a.get("usage") or {}).get("completion_tokens"),
                  ((a.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens"),
                  [o["nom"] for o in a.get("outils") or []], a.get("saute") or a.get("erreur") or "", flush=True)
    res["depense_eur"] = round(s.depense, 4)
    res["sautes"] = res.get("sautes", []) + s.refus
    sortie.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print("dépense cumulée", res["depense_eur"], "EUR")


def main(env: Path, sortie: Path) -> None:
    s = Sonde(cle(env, "SCALEWAY_API_KEY"))
    res = {"date": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "plafond_eur": PLAFOND_EUR}
    r = httpx.get(f"{SERVEUR}/models", headers=s.h, timeout=30)
    res["modeles_glm"] = sorted(m["id"] for m in r.json().get("data", []) if "glm" in m["id"].lower())
    print("modèles GLM :", res["modeles_glm"], flush=True)

    # 1. petits appels
    petit = [{"role": "user", "content": "Combien font 17 fois 23 ? Réponds par le nombre seul."}]
    res["petits"] = []
    for modele in ("glm-5.2", "glm-5.3"):
        for forme, extra in [("defaut", {}), *FORMES.items()]:
            corps = {"model": modele, "messages": petit, "temperature": TEMPERATURE, "max_tokens": 2000, **extra}
            a = {"modele": modele, "forme": forme, **s.appel(corps, 60)}
            res["petits"].append(a)
            print(modele, forme, a.get("statut"), a.get("secondes"), (a.get("usage") or {}).get("completion_tokens_details"),
                  (a.get("usage") or {}).get("completion_tokens"), repr(a.get("texte"))[:40], a.get("erreur") or "", flush=True)

    # forme retenue pour 5.2 : la première qui rend 200 et 0 jeton de raisonnement
    def raisonnement(a):
        return ((a.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens")
    marche = [a["forme"] for a in res["petits"] if a["modele"] == "glm-5.2" and a["forme"] != "defaut"
              and a.get("statut") == 200 and not raisonnement(a) and not a["raisonnement_caracteres"]]
    res["forme_retenue_52"] = marche[0] if marche else None
    print("forme retenue pour glm-5.2 :", res["forme_retenue_52"], flush=True)

    # 2. appels réels du rôle « choisir les recherches »
    catalogue = json.loads(CATALOGUE.read_text())
    systeme = f"{prompts.systeme({}, 'v7.1')}\n\n{prompts.note_date(__import__('datetime').date(2026, 10, 26))}"
    res["reels"] = []
    variantes = [("glm-5.3", "defaut", {})]
    if res["forme_retenue_52"]:
        variantes.append(("glm-5.2", res["forme_retenue_52"], FORMES[res["forme_retenue_52"]]))
    for i, qu in questions().items():
        for modele, forme, extra in variantes:
            corps = {"model": modele, "temperature": TEMPERATURE, "max_tokens": 6000, "tools": catalogue,
                     "tool_choice": "auto", "messages": [{"role": "system", "content": systeme},
                                                         {"role": "user", "content": qu}], **extra}
            a = {"question_id": i, "question": qu, "modele": modele, "forme": forme, **s.appel(corps, 10600)}
            res["reels"].append(a)
            print(i, modele, forme, a.get("statut"), a.get("secondes"), a.get("finish_reason"),
                  (a.get("usage") or {}).get("completion_tokens"), raisonnement(a),
                  [o["nom"] for o in a.get("outils") or []], a.get("erreur") or "", flush=True)
    res["depense_eur"] = round(s.depense, 4)
    res["sautes"] = s.refus
    sortie.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print("dépense", res["depense_eur"], "EUR ; sautés", s.refus)


if __name__ == "__main__":
    (complement if sys.argv[3:] == ["complement"] else main)(Path(sys.argv[1]), Path(sys.argv[2]))
