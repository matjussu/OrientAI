"""Sonde de l'ordre 2026-11-02-1825, avant toute règle de banc : ce que la documentation de Mistral ne dit pas sur
mistral-large-4 et zai-glm-5-3-flash. Annoncée à Jarvis avant le lancement. Ce n'est pas un appel du banc.

Sonde 1 : réglages de réflexion acceptés, message d'un mot. Sonde 2 : un plan et une rédaction réels de V-INF-01.0 en
flux, rebâtis du journal de l'éclaireur A (tour a2) : forme des morceaux, réflexion, premier octet, premier texte, jetons.

Écart assumé : la phrase de périmètre du prompt est remplacée (elle demande la base, que la sonde ne charge pas) ; la
sonde mesure une capacité et un ordre de grandeur, pas un tour.

Garde : avant chaque appel, dépensé + pire cas de cet appel, au tarif le plus haut lu, doit tenir sous PLAFOND_USD.
La clé est lue dans le processus, jamais affichée, jamais écrite.
"""
import json
import os
import pathlib
import sys
import time

import httpx

ICI = pathlib.Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(DEPOT))
os.environ["ORIENTIA_V2_VERSION"] = "v2t"
SERVEUR = "https://api.eu.mistral.ai/v1/chat/completions"
PLAFOND_USD = 0.15
# Tarif le plus haut lu : Large 4, capture tierce du 22/10 ; Flash, doc Mistral du 02/11.
TARIF = {"mistral-large-4": (1.36, 4.18), "zai-glm-5-3-flash": (0.15, 0.5)}
LARGE, FLASH = "mistral-large-4", "zai-glm-5-3-flash"
TEMPERATURE = 0.3   # celle de la prod (src/v2/pipeline.py)
depense = {"usd": 0.0}
sortie = {"debut": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "serveur": SERVEUR, "appels": []}


def cle() -> str:
    for l in (pathlib.Path.home() / "projets/OrientIA/.env").read_text().splitlines():
        if l.startswith("MISTRAL_API_KEY="):
            return l.split("=", 1)[1].strip().strip('"')
    raise SystemExit("clé absente")


def pire_cas(modele, entree_estimee, max_tokens):
    i, o = TARIF[modele]
    return (entree_estimee * i + max_tokens * o) / 1e6


def compter(modele, usage):
    i, o = TARIF[modele]
    e, s = usage.get("prompt_tokens") or 0, usage.get("completion_tokens") or 0
    depense["usd"] += (e * i + s * o) / 1e6


def forme(delta):
    """Résumé d'un delta sans son texte : ce qui sert à lire le format du flux."""
    c = delta.get("content")
    if isinstance(c, list):
        c = [{"type": p.get("type"), "cles": sorted(p.keys())} for p in c]
    elif isinstance(c, str):
        c = f"str({len(c)})"
    return {"content": c, "cles": sorted(delta.keys())}


def appel(nom, modele, messages, effort, max_tokens, entree_estimee, outils=None):
    if depense["usd"] + pire_cas(modele, entree_estimee, max_tokens) > PLAFOND_USD:
        e = {"nom": nom, "modele": modele, "effort": effort, "saute": "garde du plafond"}
        sortie["appels"].append(e)
        print(json.dumps(e, ensure_ascii=False))
        return e
    corps = {"model": modele, "messages": messages, "temperature": TEMPERATURE, "max_tokens": max_tokens, "stream": True}
    if effort is not None:
        corps["reasoning_effort"] = effort
    if outils:
        corps.update(tools=outils, tool_choice="auto")
    t0 = time.monotonic()
    e = {"nom": nom, "modele": modele, "effort": effort, "max_tokens": max_tokens}
    texte, pensee, outils_rendus, formes = [], 0, [], []
    premier_octet = premier_pense = premier_texte = None
    usage, fin, rendu = None, None, None
    silence, dernier = 0.0, t0
    with httpx.Client(timeout=httpx.Timeout(120.0)) as h:
        with h.stream("POST", SERVEUR, json=corps,
                      headers={"Authorization": f"Bearer {cle()}", "Accept": "text/event-stream"}) as r:
            e["statut"] = r.status_code
            if r.status_code != 200:
                e["erreur"] = r.read().decode("utf-8", "replace")[:400]
                sortie["appels"].append(e)
                print(json.dumps(e, ensure_ascii=False))
                return e
            for ligne in r.iter_lines():
                m = time.monotonic()
                premier_octet = premier_octet if premier_octet is not None else round(m - t0, 3)
                silence, dernier = max(silence, m - dernier), m
                if not ligne.startswith("data:"):
                    continue
                d = ligne[5:].strip()
                if d == "[DONE]":
                    break
                o = json.loads(d)
                rendu = o.get("model") or rendu
                usage = o.get("usage") or usage
                for ch in o.get("choices") or []:
                    fin = ch.get("finish_reason") or fin
                    dl = ch.get("delta") or {}
                    if len(formes) < 4 or (premier_texte is None and len(formes) < 8):
                        formes.append(forme(dl))
                    c = dl.get("content")
                    morceaux = c if isinstance(c, list) else ([{"type": "text", "text": c}] if isinstance(c, str) else [])
                    for p in morceaux:
                        if p.get("type") == "text" and p.get("text"):
                            premier_texte = premier_texte if premier_texte is not None else round(m - t0, 3)
                            texte.append(p["text"])
                        elif p.get("type") == "thinking":
                            premier_pense = premier_pense if premier_pense is not None else round(m - t0, 3)
                            pensee += len(json.dumps(p.get("thinking"), ensure_ascii=False))
                    rc = dl.get("reasoning_content") or dl.get("reasoning")
                    if isinstance(rc, str) and rc:
                        premier_pense = premier_pense if premier_pense is not None else round(m - t0, 3)
                        pensee += len(rc)
                    for tc in dl.get("tool_calls") or []:
                        outils_rendus.append({"id": tc.get("id"), "nom": (tc.get("function") or {}).get("name"),
                                              "arguments": (tc.get("function") or {}).get("arguments")})
    if usage:
        compter(modele, usage)
    e.update(secondes=round(time.monotonic() - t0, 2), premier_octet_s=premier_octet, premier_reflexion_s=premier_pense,
             premier_texte_s=premier_texte, silence_max_s=round(silence, 3), modele_rendu=rendu, fin=fin, usage=usage,
             caracteres_reflexion=pensee, caracteres_texte=len("".join(texte)), texte=("".join(texte))[:2500],
             outils=outils_rendus, formes=formes, depense_cumulee_usd=round(depense["usd"], 5))
    sortie["appels"].append(e)
    resume = {k: v for k, v in e.items() if k not in ("texte", "formes", "outils")}
    resume["outils"] = [o["nom"] for o in outils_rendus]
    print(json.dumps(resume, ensure_ascii=False))
    sys.stdout.flush()
    return e


def messages_v_inf_01():
    """Système + question, puis les messages de rédaction rebâtis de la trace du tour V-INF-01.0 a2."""
    from src.api.v2 import (avec_fil, avec_l4, avec_lot_v2, avec_metiers, avec_perimetre, avec_sources_par_lien,
                            avec_vitesse, prompt_version)
    from src.un_coup import pipeline as uc
    from src.v2 import prompt as prompts
    from src.v2.outils import catalogue
    from src.v2.profil import Profil
    tour = next(t for t in map(json.loads, (DEPOT / "results/un_coup/2026-11-02_eclaireur_a/tours.jsonl").read_text().splitlines())
                if t["id"] == "V-INF-01.0" and t["bras"] == "a2")
    systeme = prompts.systeme(Profil().pour_le_modele(), prompt_version(), "(périmètre de la base, remplacé dans la sonde)")
    systeme = f"{systeme}\n\n{prompts.note_date(__import__('datetime').date(2026, 10, 13))}\n\n{uc.NOTE_PLAN}"
    cat = catalogue(True, True, avec_fil(), avec_metiers(), avec_sources_par_lien(), lot_v2=avec_lot_v2(),
                    eco=avec_perimetre(), compact=avec_vitesse(), l4=avec_l4())
    plan = [{"role": "system", "content": systeme}, {"role": "user", "content": tour["question"]}]
    red = list(plan)
    for par_code in (False, True):
        o = [x for x in tour["trace"]["outils"] if bool(x.get("par_le_code")) == par_code and x.get("execute")]
        if not o:
            continue
        ids = [f"{'lect' if par_code else 'plan'}{k:05d}" for k in range(len(o))]
        red.append({"role": "assistant", "content": "", "tool_calls": [
            {"id": i, "type": "function", "function": {"name": x["nom"], "arguments": json.dumps(x["arguments"], ensure_ascii=False)}}
            for i, x in zip(ids, o)]})
        red += [{"role": "tool", "name": x["nom"], "tool_call_id": i, "content": x["texte"]} for i, x in zip(ids, o)]
    red.append({"role": "user", "content": uc.consigne(uc.NOTE_REDACTION)})
    return plan, red, cat


def main():
    court = [{"role": "user", "content": "Dis bonjour en un mot."}]
    accepte = {LARGE: [], FLASH: []}
    for modele in (LARGE, FLASH):
        for effort in (None, "none", "low", "medium", "high", "max"):
            r = appel("reglage", modele, court, effort, 300, 20)
            if r.get("statut") == 200:
                accepte[modele].append(effort)
    sortie["efforts_acceptes"] = accepte
    print("acceptés", accepte)
    plan, red, cat = messages_v_inf_01()
    E_PLAN, E_RED = 11_000, 14_000     # estimations hautes pour la garde (a2 : 8 807 au plan)
    # Les plus utiles d'abord : si la garde coupe, ce sont les variantes qui sautent.
    appel("redaction", LARGE, red, "high", 4000, E_RED)
    appel("redaction", FLASH, red, None, 4000, E_RED)
    appel("plan", LARGE, plan, "high", 3000, E_PLAN, cat)
    appel("plan", FLASH, plan, None, 3000, E_PLAN, cat)
    for effort in ("none", "low", "high"):
        if effort in accepte[FLASH]:
            appel("redaction", FLASH, red, effort, 4000, E_RED)
            appel("plan", FLASH, plan, effort, 3000, E_PLAN, cat)
    appel("redaction", LARGE, red, "low", 4000, E_RED)
    appel("plan", LARGE, plan, "low", 3000, E_PLAN, cat)
    appel("redaction", LARGE, red, "medium", 4000, E_RED)
    sortie["depense_usd_tarif_haut"] = round(depense["usd"], 5)
    (ICI / "sonde_modeles.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1))
    print("dépense au tarif le plus haut", sortie["depense_usd_tarif_haut"])


if __name__ == "__main__":
    main()
