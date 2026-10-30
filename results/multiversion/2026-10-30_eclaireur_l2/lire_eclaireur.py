"""Éclaireur du lot L2 : lecture des critères C1 à C4 (REGLE.md de ce dossier), et garde d'artefact par conversation.

Usage :
  python3 lire_eclaireur.py lire                   -> lecture.json et verdicts, depuis v2t__vertical.jsonl et v2u__vertical.jsonl
  python3 lire_eclaireur.py garde <jsonl> <conv>   -> sort 1 si un tour de la v2u réécrit pour les seuls chiffres sans
                                                      « none », ou si un tour de la v2t envoie un effort (artefact absent)
  python3 lire_eclaireur.py temoins                -> chaque critère et la garde rougissent sur un cas fabriqué
Temps normalisé : 2,8 s + sortie / 150 par appel (src/eval/multiversion/temps_normalise.py, f8071a70).
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
C, DEBIT = 2.8, 150.0


def causes(trace: dict) -> set[str]:
    """Ce qui a déclenché la réécriture (même lecture que docs/vitesse/lot3/mesures/phase0.py, causes_reecriture)."""
    v = (trace.get("verifications") or [{}])[0]
    c = set()
    if v.get("non_adosses") or v.get("mal_nommes") or v.get("comptes_non_adosses") or v.get("nombres_cites"):
        c.add("chiffres")
    if v.get("absences"):
        c.add("absences")
    if v.get("citations_invalides"):
        c.add("citations")
    if trace.get("c4_declenche"):
        c.add("suites")
    if trace.get("f06_declenche"):
        c.add("F06")
    if trace.get("lecture_office"):
        c.add("office")
    if trace.get("c5_declenche"):
        c.add("metiers")
    return c


def reecriture(ligne: dict) -> list[tuple[dict, dict]]:
    """Les appels de réécriture : ceux qui suivent le 1er appel qui rend du texte (relevé du client, trace appariée)."""
    am = (ligne.get("trace") or {}).get("appels_modele") or []
    ap = [a for a in ligne.get("appels") or [] if "glm" in (a.get("modele") or "") and a.get("type") == "complete"]
    if len(am) != len(ap):
        return []
    out, redige = [], False
    for m, a in zip(am, ap):
        if redige:
            out.append((m, a))
        elif m.get("finish_reason") != "tool_calls":
            redige = True
    return out


def chiffres_seuls(ligne: dict) -> bool:
    t = ligne.get("trace") or {}
    return causes(t) == {"chiffres"} and bool(reecriture(ligne))


def garde(lignes: list[dict], version: str) -> list[str]:
    fautes = []
    for x in lignes:
        t, nom = x.get("trace") or {}, f"{x['id']}.{x['turn']}"
        # Présence (go 13880, « on fait correctement tourner le test ») : sans appariement, `reecriture` rend [] et la
        # garde comme C1 deviennent muettes. Mesure du 30/10 sur 2026-10-29_eclaireur_voie_b_2 : v2s 0 tour non apparié
        # sur 27, v2sb 15 sur 27. Un tour à l'échéance peut n'avoir aucun appel abouti (même exception que artefacts.py).
        if not t.get("echeance"):
            am = t.get("appels_modele") or []
            ap = [a for a in x.get("appels") or [] if "glm" in (a.get("modele") or "") and a.get("type") == "complete"]
            if not am or len(am) != len(ap):
                fautes.append(f"{nom} : appels du client et de la trace non appariés ({len(am)} contre {len(ap)})")
            if not {"non_adosses", "mal_nommes"} <= ((t.get("verifications") or [{}])[0]).keys():
                fautes.append(f"{nom} : vérification des chiffres absente de la trace")
        efforts = [m.get("effort") for m, _ in reecriture(x)]
        if version == "v2u" and chiffres_seuls(x) and (t.get("reecriture_effort") != "none" or "none" not in efforts):
            fautes.append(f"{nom} : réécriture des seuls chiffres sans « none »")
        if version == "v2t" and (t.get("reecriture_effort") or any(efforts)):
            fautes.append(f"{nom} : la v2t a envoyé un effort")
    return fautes


def mesurer(lignes: list[dict]) -> dict:
    rec = [sum(C + a["sortie"] / DEBIT for _, a in reecriture(x)) for x in lignes if chiffres_seuls(x)]
    restants = sum(1 for x in lignes if (lambda vf: vf.get("non_adosses") or vf.get("mal_nommes"))(
        (x.get("trace") or {}).get("verification_finale") or {}))
    retirees = sum(len((x.get("trace") or {}).get("phrases_retirees") or []) for x in lignes)
    think = sum("</think>" in (x.get("answer") or "") for x in lignes)
    effort_refuse = sum("reasoning_effort" in str(x.get("error") or "") for x in lignes)
    return {"tours": len(lignes), "reecritures_chiffres": len(rec),
            "temps_reecriture_mediane": round(statistics.median(rec), 2) if rec else None,
            "tours_releves_restants": restants, "phrases_retirees": retirees, "think_servi": think,
            "erreurs_effort": effort_refuse}


def verdicts(a: dict, b: dict) -> dict:
    c1 = (a["temps_reecriture_mediane"] is not None and b["temps_reecriture_mediane"] is not None
          and b["temps_reecriture_mediane"] <= 0.5 * a["temps_reecriture_mediane"])
    return {"C1": c1, "C2": b["tours_releves_restants"] <= a["tours_releves_restants"] + 1,
            "C3": b["phrases_retirees"] <= a["phrases_retirees"] + 2,
            "C4": b["think_servi"] == 0 and b["erreurs_effort"] == 0}


def _charger(nom: str) -> list[dict]:
    return [json.loads(x) for x in (ICI / nom).open(encoding="utf-8") if x.strip()]


def lire() -> None:
    a, b = mesurer(_charger("v2t__vertical.jsonl")), mesurer(_charger("v2u__vertical.jsonl"))
    v = verdicts(a, b)
    sortie = {"A_v2t": a, "B_v2u": b, "verdicts": v, "passe": all(v.values()) and None,
              "note": "C5 (lecture de 3 réponses par Jarvis) complète le verdict : passe=None tant qu'elle manque."}
    (ICI / "lecture.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(sortie, ensure_ascii=False, indent=1))


# ── témoins : chaque critère et la garde rougissent sur un cas fabriqué ──

def _ligne(effort=None, sortie_reec=3000, restant=False, retirees=0, answer="ok", trace_effort=None, cause="chiffres"):
    v1 = ({"non_adosses": [{"x": 1}]} if cause == "chiffres" else {"absences": [{"x": 1}]}) | {"mal_nommes": []}
    v1.setdefault("non_adosses", [])
    return {"id": "T", "turn": 0, "answer": answer, "error": None,
            "appels": [{"modele": "glm-5.3", "type": "complete", "sortie": 500},
                       {"modele": "glm-5.3", "type": "complete", "sortie": 2500},
                       {"modele": "glm-5.3", "type": "complete", "sortie": sortie_reec}],
            "trace": {"appels_modele": [{"finish_reason": "tool_calls"}, {"finish_reason": "stop"},
                                        {"finish_reason": "stop", **({"effort": effort} if effort else {})}],
                      "verifications": [v1], "reecriture_effort": trace_effort,
                      "verification_finale": {"non_adosses": [{"x": 1}] if restant else []},
                      "phrases_retirees": ["p"] * retirees}}


def temoins() -> None:
    a = mesurer([_ligne()] * 4)
    bon = mesurer([_ligne(effort="none", sortie_reec=600, trace_effort="none")] * 4)
    assert all(verdicts(a, bon).values()), verdicts(a, bon)
    assert not verdicts(a, mesurer([_ligne(effort="none", sortie_reec=3000, trace_effort="none")] * 4))["C1"]
    assert not verdicts(a, mesurer([_ligne(effort="none", sortie_reec=600, trace_effort="none", restant=True)] * 4))["C2"]
    assert not verdicts(a, mesurer([_ligne(effort="none", sortie_reec=600, trace_effort="none", retirees=1)] * 4))["C3"]
    assert not verdicts(a, mesurer([_ligne(effort="none", sortie_reec=600, trace_effort="none",
                                           answer="x</think>y")] + [_ligne()] * 3))["C4"]
    assert garde([_ligne()], "v2u") and not garde([_ligne(effort="none", trace_effort="none")], "v2u")
    assert garde([_ligne(effort="none", trace_effort="none")], "v2t") and not garde([_ligne()], "v2t")
    assert not garde([_ligne(cause="absences")], "v2u")      # une réécriture aux autres causes garde sa réflexion
    for v in ("v2u", "v2t"):                                  # présence : la garde n'est plus muette sur un tour vide
        bon = _ligne(effort="none", trace_effort="none") if v == "v2u" else _ligne()
        assert not garde([bon], v)
        assert garde([{**bon, "appels": bon["appels"][:2]}], v)
        assert garde([{**bon, "appels": [], "trace": {**bon["trace"], "appels_modele": []}}], v)
        assert garde([{**bon, "trace": {**bon["trace"], "verifications": []}}], v)
        assert not garde([{**bon, "appels": [], "trace": {**bon["trace"], "appels_modele": [], "echeance": True,
                                                          "verifications": []}}], v)
    print("témoins : tous rougissent sur leur cas fabriqué")


if __name__ == "__main__":
    if sys.argv[1] == "lire":
        lire()
    elif sys.argv[1] == "garde":
        f, conv = Path(sys.argv[2]), sys.argv[3]
        version = "v2u" if f.name.startswith("v2u") else "v2t"
        fautes = garde([x for x in map(json.loads, f.open(encoding="utf-8")) if x["id"] == conv], version)
        if fautes:
            print("ARRÊT : artefact : " + " ; ".join(fautes))
            sys.exit(1)
    else:
        temoins()
