"""Témoins de la mise en prod du train « vérité » (ordre 2026-12-01-0832) : tours réels, AVANT puis APRÈS.

Usage : `railway run --service orientia-api -- <venv> -I tours_reels.py avant|apres` depuis ce dossier ; aucune clé
affichée. Critères écrits et commités AVANT le premier appel, inchangés après lecture des réponses. Critère sur la
réponse ENTIÈRE (texte servi). Trois conversations portent les quatre témoins de l'ordre ; les outils de ces items ne
passent pas par `/v2/recherche` (seulement `trouver_formation` et `chercher_formations`), d'où des tours réels.

Discriminance par l'outil, mesurée en local sans modèle le 01/12 (`sorties_outil_locales.md`) : code 71c8bdff + base
9956b97769a3 (la prod) contre l'assemblage final + base 06178b961537.
- T1 taux d'accès (1) : la phrase validée (« ... ou en auraient reçu une s'ils n'étaient pas déjà partis ailleurs »)
  absente de la sortie d'avant, présente après ; absente de la consigne v11.
- T1 5 admis (3) : « Ces parts portent sur 5 admis en 2025 » absente avant, présente après (psup:11817).
- T2 voie Info (2) : `suites` de la MPSI, « ECOLE POLYTECHNIQUE Info. 89 » avant, « ECOLE POLYTECHNIQUE, voie Info. :
  89 » après.
- T3 coût (4) : la sortie dit « Coût : non disponible » des deux côtés (EPITA psup:130, EFREI psup:167) ; après, elle
  ajoute « ce n'est pas la preuve que l'établissement ne publie pas son coût » (B772). Le défaut (« ne publie(nt) pas
  ses frais », vu en v11 au banc du 30/11) dépend du modèle : ce témoin n'est discriminant que si AVANT le montre ; s'il
  est vert avant, il est rapporté NON DISCRIMINANT, pas vert.

Arrêt avant un tour si /health n'a pas les empreintes de la phase, ou si le total (les deux phases) plus le majorant
dépasse le plafond. Avant : on attend des ROUGES, on joue tout. Après : arrêt au premier rouge (retour arrière).
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import uuid
from pathlib import Path

ASSEMBLAGE = Path("/home/matteo_linux/projets/clairiere/worktrees/moteur-train-verite-b")
sys.path.insert(0, str(ASSEMBLAGE))
ICI = Path(__file__).resolve().parent
URL = "https://orientia-api-production.up.railway.app"
PLAFOND_USD = 0.60
MAJORANT_USD = 0.15
ATTENDU = {
    "avant": {"version": "v2w", "src_v2_sha": "cc1b698171e1", "base_sha_fichier": "9956b97769a3",
              "base_empreinte": "fa27712ecab1", "prompt_fichier_sha": "b76f2e49189e", "corpus_sha": "1c66a8112920"},
    "apres": {"version": "v2x", "src_v2_sha": "b9a222bd037c", "base_sha_fichier": "06178b961537",
              "base_empreinte": "ca11f5e2d50d", "prompt_fichier_sha": "4e8134864012", "corpus_sha": "1c66a8112920"},
}


def _bas(t: str) -> str:
    return t.replace("’", "'").casefold()


def phrase_taux(t: str) -> bool:
    return "en auraient reçu une" in _bas(t)


def cinq_admis(t: str) -> bool:
    return re.search(r"\b5 admis\b", _bas(t)) is not None


def voie_info(t: str) -> bool:
    return "voie info" in _bas(t)


def aucune_absence_pretee(t: str) -> bool:
    """Faux si la réponse dit qu'une école ne publie pas (ses frais, son coût), sauf dans une négation de preuve
    (« ce n'est pas la preuve que ... ne publie pas », « ne veut pas dire que ... »)."""
    b = _bas(t)
    for m in re.finditer(r"ne publi\w*\s+pas", b):
        avant = b[max(0, m.start() - 80):m.start()]
        if not any(x in avant for x in ("preuve", "veut pas dire", "signifie pas", "veut dire que")):
            return False
    return True


def pas_publie(t: str) -> bool:
    """B795. ÉCRIT APRÈS LECTURE de la réponse d'avant (T1 : « la répartition des admis par série n'est pas publiée
    pour 2025 »), sur décision de Jarvis du 01/12 (order-unblock). Faux si la réponse dit qu'un chiffre n'est pas publié."""
    return re.search(r"pas (encore )?(été )?publi|non publi", _bas(t)) is None


# Phase AVANT, jouée le 01/12 à 08h5x (tours_avant.json) : T1, T2, T3. T2 et T3 vrais sur la prod d'avant, donc NON
# DISCRIMINANTS : retirés des tours de prod sur décision de Jarvis ; leur preuve reste celle de l'outil
# (sorties_outil_locales.md).
TOURS_AVANT = [
    ("T1_bts_mco", "Le BTS MCO du lycée AMEP à Fort-de-France : c'est quoi son taux d'accès, et ils prennent quel genre "
                   "de profils ?",
     [("(1) phrase du taux validée", phrase_taux), ("(3) 5 admis", cinq_admis)]),
    ("T2_mpsi_x", "Après une MPSI, combien d'élèves intègrent Polytechnique ?",
     [("(2) voie Info", voie_info)]),
    ("T3_cout", "L'EPITA ou l'EFREI en école d'ingénieur après le bac, ça coûte combien par an ?",
     [("(4) aucune absence prêtée à l'école", aucune_absence_pretee)]),
]
# Phase APRÈS : T1 avec le critère B795 en plus ; puis un tour master, MONTRÉ seulement (aucun critère, non
# discriminant, dit comme tel), pour recopier la phrase des masters telle que Claire la dit.
TOURS_APRES = [
    ("T1_bts_mco", TOURS_AVANT[0][1],
     TOURS_AVANT[0][2] + [("B795 aucun « pas publié » (écrit après lecture d'avant)", pas_publie)]),
    ("M_master_miage", "le master miage de lyon 1 c'est quoi son taux d'accès, ça veut dire quoi ?", []),
]
TOURS = {"avant": TOURS_AVANT, "apres": TOURS_APRES}


def _total_precedent(phase: str) -> float:
    autre = ICI / ("tours_avant.json" if phase == "apres" else "tours_apres.json")
    if autre.exists():
        return float(json.loads(autre.read_text(encoding="utf-8")).get("total_usd") or 0.0)
    return 0.0


def main() -> int:
    import httpx

    from scripts.prod.fumee_v2 import lire_flux
    phase = sys.argv[1]
    assert phase in ATTENDU
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente")
        return 1
    deja = _total_precedent(phase)
    out = {"phase": phase, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "plafond_usd": PLAFOND_USD,
           "total_autre_phase_usd": deja, "tours": []}
    total = 0.0
    with httpx.Client() as client:
        for nom, question, criteres in TOURS[phase]:
            v2 = client.get(f"{URL}/health", timeout=30).json().get("v2") or {}
            ecarts = {k: v2.get(k) for k, v in ATTENDU[phase].items() if v2.get(k) != v}
            if ecarts or deja + total + MAJORANT_USD > PLAFOND_USD:
                out["arret"] = f"arrêt avant {nom} : écarts {ecarts}, total {deja + total:.6f}"
                print(out["arret"])
                break
            cid = f"prod-verite-1201-{phase}-{nom}-{uuid.uuid4().hex[:8]}"
            res = lire_flux(client, URL, cle, question, cid, [])
            ev = res.get("evenements") or []
            fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
            cout = fin.get("cout_usd") if fin else MAJORANT_USD
            total += cout or 0.0
            texte = "".join(e.get("content") or "" for e in ev if e.get("type") == "token")
            ids = [s.get("id") or "" for e in ev if e.get("type") == "sources" for s in e.get("sources") or []]
            verdicts = {lib: bool(f(texte)) for lib, f in criteres}
            ok = res.get("statut") == 200 and bool(fin) and all(verdicts.values())
            out["tours"].append({"nom": nom, "question": question, "criteres": verdicts, "vrai": ok,
                                 "statut": res.get("statut"), "latence_s": res.get("latence_s"), "cout_usd": cout,
                                 "fournisseurs_cerveau": fin.get("fournisseurs_cerveau"), "version": fin.get("version"),
                                 "sources": ids, "reponse": texte, "evenements": ev})
            print(f"{nom} : statut {res.get('statut')} {res.get('latence_s')} s {cout} USD {verdicts} ; sources {ids[:8]}")
            if phase == "apres" and not ok:
                out["arret"] = f"arrêt au premier rouge, après {nom}"
                break
        out["health_fin"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    out.update(total_usd=round(total, 6), fin=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    (ICI / f"tours_{phase}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"phase {phase} : total {total:.6f} USD (cumul {deja + total:.6f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
