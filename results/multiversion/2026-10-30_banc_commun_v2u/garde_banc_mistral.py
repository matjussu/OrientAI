"""Garde après chaque conversation du banc commun chez Mistral (décision de Jarvis du 31/10, option (a), Matteo 13923).
Rend 1 si un tour de la conversation :
- porte `trace.reecriture_effort` : un « none » est parti, alors que Mistral le refuse (400, sonde du 26/10,
  `docs/vitesse/lot1/sondes/repli_mistral.json`) et que L2 est éteinte sur ce banc (levier `ORIENTIA_BANC_SANS_L2`) ;
- a un appel au cerveau qui n'est pas `zai-glm-5-3` (nom de Mistral ; Scaleway rend `glm-5.3`, `comptage.py`, sonde du
  26/10) dans les appels relevés par le client, ou aucun appel au cerveau relevé ;
- n'a pas la marque `banc_plafond_appel_ms` à la valeur attendue (600 000) : le plafond par appel n'est pas relevé
  (arrêt de l'éclaireur L3 du 30/10, `../2026-10-30_eclaireur_l3/ARRET.md`) ; contrôlé dès le 1er tour.
Usage : python3 garde_banc_mistral.py <fichier jsonl> <conversation>     |     python3 garde_banc_mistral.py temoins
"""
import json
import sys

PLAFOND_MS = 600_000


def fautes(lignes: list[dict]) -> list[str]:
    out = []
    for x in lignes:
        t, nom = x.get("trace") or {}, f"{x['id']}.{x['turn']}"
        if t.get("reecriture_effort"):
            out.append(f"{nom} : effort « {t['reecriture_effort']} » envoyé (L2 doit être éteinte)")
        servis = {a.get("modele") for a in x.get("appels") or [] if "glm" in (a.get("modele") or "")}
        if servis != {"zai-glm-5-3"}:
            out.append(f"{nom} : cerveau servi par {sorted(servis) or 'aucun appel relevé'}, pas par Mistral seul")
        if t.get("banc_plafond_appel_ms") != PLAFOND_MS:
            out.append(f"{nom} : plafond par appel {t.get('banc_plafond_appel_ms')} au lieu de {PLAFOND_MS}")
    return out


def temoins() -> None:
    bon = {"id": "T", "turn": 0, "appels": [{"modele": "mistral-small-2603"}, {"modele": "zai-glm-5-3"}],
           "trace": {"banc_plafond_appel_ms": PLAFOND_MS}}
    assert not fautes([bon])
    assert fautes([{**bon, "trace": {**bon["trace"], "reecriture_effort": "none"}}])
    assert fautes([{**bon, "appels": [{"modele": "glm-5.3"}]}])                       # Scaleway
    assert fautes([{**bon, "appels": [{"modele": "glm-5.3"}, {"modele": "zai-glm-5-3"}]}])  # bascule
    assert fautes([{**bon, "appels": [{"modele": "mistral-small-2603"}]}])            # aucun appel au cerveau
    assert fautes([{**bon, "trace": {**bon["trace"], "banc_plafond_appel_ms": 120_000}}])
    assert fautes([{**bon, "trace": {}}])                                              # marque absente : rouge
    print("témoins : effort envoyé, Scaleway, bascule, aucun appel, plafond à 120 s et marque absente rougissent")


if __name__ == "__main__":
    if sys.argv[1] == "temoins":
        temoins()
        sys.exit(0)
    f = fautes([x for x in map(json.loads, open(sys.argv[1], encoding="utf-8")) if x["id"] == sys.argv[2]])
    if f:
        print("ARRÊT : banc Mistral : " + " ; ".join(f))
        sys.exit(1)
