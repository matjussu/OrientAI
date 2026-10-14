"""v2m, ordre 2026-10-14-1310 (1c) : rejeu déterministe des correctifs D7 sur les 143 sorties du banc v2m du 14/10.
Post-traitement seul, aucune génération, aucun appel.

Ce que le rejeu applique à chaque réponse stockée (`answer`), dans l'ordre du code :
1. (1a) les phrases du rendu, ancienne forme -> nouvelle : la phrase de limite et la phrase de voie. Les anciennes
   formes sont lues dans `src/v2/verificateur.py` du commit du banc (b65aa170, `git show`), jamais recopiées ;
2. (1b) `vf.normaliser_tirets`, hors court-circuit et hors encarts d'aide du code (placés après, dans `_fin`), avec
   les noms officiels lus dans la base servie.
Les traces ne changent pas : D2 à D6 et D8 se lisent sur elles.

Sorties, dans `results/multiversion/2026-10-14_recette_v2m/post/` :
- `v2m__vertical.jsonl`, `v2m__lot_v2.jsonl` : les réponses post-traitées (champ `post_traitement` ajouté) ;
- copies à l'octet de `v2l__vertical.jsonl`, `chatgpt_web__vertical.jsonl` et des étiquettes, pour le juge et les
  contrôles ;
- `controles_code_v2m.json` : tous les contrôles du banc rejoués sur les sorties post-traitées ;
- `rejeu_d7_v2m.json` : D7 avant/après, sous le motif de la règle et sous le motif de l'avenant (« sa fiche » suivie
  de Parcoursup, Onisep ou MonMaster n'est pas de la méta), et le contrôle du vérificateur.
Contrôle du vérificateur : pour chaque réponse, `verifier` (chiffres adossés et non adossés, avec les chiffres de
l'élève), `mal_nommes` et `absences` sur le texte brut et sur le texte post-traité, valeurs des outils de la
conversation jusqu'à ce tour. Critère écrit avant le run : aucun verdict ne change (comparé sur valeur et unité).
Usage (racine du worktree) : python docs/v2/mesures/rejeu_d7_v2m.py
"""
from __future__ import annotations

import ast
import importlib.util
import json
import re
import shutil
import sqlite3
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import routeur as rt  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402
from src.eval import clarte  # noqa: E402

TAG = RACINE / "results/multiversion/2026-10-14_recette_v2m"
POST = TAG / "post"
COMMIT_BANC = "b65aa170"
AIDES = (rt.AIDE, rt.AIDE_DOUX["tu"], rt.AIDE_DOUX["vous"])
# Avenant du 14/10 (Matteo 12453) : la page officielle publique d'une formation n'est pas de la méta.
META_AVENANT = clarte.META.replace(r"\bsa fiche\b", r"\bsa fiche\b(?!\s+(?:Parcoursup|Onisep|MonMaster))")
COPIES = ("v2l__vertical.jsonl", "chatgpt_web__vertical.jsonl", "etiquettes_comparaison_vertical.json")


def anciennes_phrases() -> dict[str, str]:
    source = subprocess.run(["git", "show", f"{COMMIT_BANC}:src/v2/verificateur.py"], cwd=RACINE, check=True,
                            capture_output=True, text=True).stdout
    out = {}
    for n in ast.parse(source).body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and getattr(n.targets[0], "id", "") in (
                "PHRASE_LISTE_LIMITEE", "PHRASE_VOIE"):
            out[n.targets[0].id] = ast.literal_eval(n.value)
    assert set(out) == {"PHRASE_LISTE_LIMITEE", "PHRASE_VOIE"}, out
    return out


def gabarit(modele: str) -> re.Pattern:
    """Une phrase à trous `{reliee}`, `{autre}` -> motif qui capture les trous."""
    morceaux = re.split(r"\{(\w+)\}", modele)
    return re.compile("".join(re.escape(m) if k % 2 == 0 else rf"(?P<{m}>.+?)" for k, m in enumerate(morceaux)))


def post_traiter(answer: str, trace: dict, anciennes: dict, noms: tuple[str, ...]) -> tuple[str, dict]:
    compte = {"limite": answer.count(anciennes["PHRASE_LISTE_LIMITEE"])}
    texte = answer.replace(anciennes["PHRASE_LISTE_LIMITEE"], vf.PHRASE_LISTE_LIMITEE)
    voie = gabarit(anciennes["PHRASE_VOIE"])
    compte["voie"] = len(voie.findall(texte))
    texte = voie.sub(lambda m: vf.PHRASE_VOIE.format(**m.groupdict()), texte)
    compte["tirets"] = 0
    if not trace.get("court_circuit"):
        morceaux = re.split("(" + "|".join(re.escape(a) for a in AIDES) + ")", texte)
        for k in range(0, len(morceaux), 2):            # les indices impairs sont les encarts d'aide, gardés
            morceaux[k], n = vf.normaliser_tirets(morceaux[k], noms)
            compte["tirets"] += n
        texte = "".join(morceaux)
    return texte, compte


def _rangs(history: list[dict]) -> list[int]:
    """Rang de chaque message parmi les réponses d'assistant (-1 pour un message de l'élève)."""
    k, out = 0, []
    for m in history:
        out.append(k if m.get("role") == "assistant" else -1)
        k += m.get("role") == "assistant"
    return out


def lire(chemin: Path) -> list[dict]:
    return [json.loads(x) for x in chemin.read_text(encoding="utf-8").splitlines() if x.strip()]


def verdicts(texte: str, valeurs: list, eleve: list) -> tuple:
    r = vf.verifier(texte, valeurs, eleve)
    def cle(cs):
        return sorted((round(c["valeur"], 4), c["unite"]) for c in cs)
    return (cle(r["non_adosses"]), cle(r["adosses"]), cle(vf.mal_nommes(texte, r["adosses"], valeurs)),
            len(vf.absences(texte)))


def controle_verificateur(brut: list[dict], post: list[dict]) -> dict:
    convs = defaultdict(list)
    for a, b in zip(brut, post):
        assert (a["id"], a["turn"]) == (b["id"], b["turn"])
        convs[a["id"]].append((a, b))
    textes, changes = 0, []
    for cid, tours in convs.items():
        valeurs: list = []
        eleve_msgs: list[str] = []
        for a, b in sorted(tours, key=lambda z: z[0]["turn"]):
            valeurs = valeurs + [v for o in (a.get("trace") or {}).get("outils") or [] for v in (o.get("valeurs") or [])]
            eleve_msgs = eleve_msgs + [a["question"]]
            if a["answer"] == b["answer"]:
                continue
            textes += 1
            eleve = vf.chiffres_eleve(eleve_msgs)
            va, vb = verdicts(a["answer"], valeurs, eleve), verdicts(b["answer"], valeurs, eleve)
            if va != vb:
                changes.append({"tour": f"{cid}.{a['turn']}", "brut": va, "post": vb})
    return {"textes_changes_controles": textes, "verdicts_changes": len(changes), "detail": changes}


def compte_d7(mod, vert: list[dict], lot: list[dict], noms: tuple[str, ...], meta: str) -> dict:
    """D7 par la fonction du banc (`points_durs_neufs`), le motif méta remplacé le temps de l'appel."""
    garde = clarte.META
    clarte.META = meta
    try:
        d7 = mod.points_durs_neufs(vert, lot, noms)["D7"]
    finally:
        clarte.META = garde
    return {"meta": len(d7["meta"]), "tirets_longs_du_modele": len(d7["tirets_longs_du_modele"]),
            "clairiere_citee": len(d7["clairiere_citee"]), "tenu": d7["tenu"],
            "liste_meta": d7["meta"], "liste_tirets": d7["tirets_longs_du_modele"]}


def main() -> int:
    anciennes = anciennes_phrases()
    con = sqlite3.connect(f"file:{RACINE / 'data/processed/base_etape_c.sqlite'}?mode=ro", uri=True)
    noms = vf.noms_a_tiret(con)
    # Témoin positif, joué avant : l'ancienne phrase de limite et un tiret connu sont bien remplacés.
    t, c = post_traiter(f"Liste.\n\n{anciennes['PHRASE_LISTE_LIMITEE']}\n\nOui — et non.", {}, anciennes, noms)
    assert c == {"limite": 1, "voie": 0, "tirets": 1} and vf.PHRASE_LISTE_LIMITEE in t and "—" not in t, (t, c)
    POST.mkdir(exist_ok=True)
    for nom in COPIES:
        shutil.copyfile(TAG / nom, POST / nom)
        assert (TAG / nom).read_bytes() == (POST / nom).read_bytes()
    bruts, posts, totaux = {}, {}, Counter()
    for banc in ("vertical", "lot_v2"):
        bruts[banc] = lire(TAG / f"v2m__{banc}.jsonl")
        posts[banc] = []
        for r in bruts[banc]:
            texte, compte = post_traiter(r["answer"], r.get("trace") or {}, anciennes, noms)
            totaux.update({f"{banc}:{k}": v for k, v in compte.items()})
            totaux[f"{banc}:reponses_changees"] += texte != r["answer"]
            posts[banc].append({**r, "answer": texte, "history": list(r.get("history") or []),
                                "post_traitement": {"ordre": "2026-10-14-1310", "depuis": COMMIT_BANC, **compte}})
        # L'historique d'un tour porte les réponses des tours d'avant, que le juge lit : il reçoit leur texte
        # post-traité (en prod, `etat.historique` reçoit le texte normalisé). Mesure du 14/10 : chaque réponse
        # d'assistant de l'historique est égale à la réponse stockée du tour d'avant (23 sur 23 au vertical).
        apres = {(x["id"], x["turn"]): x["answer"] for x in posts[banc]}
        avant = {(x["id"], x["turn"]): x["answer"] for x in bruts[banc]}
        for x in posts[banc]:
            assistants = [m for m in x.get("history") or [] if m.get("role") == "assistant"]
            for k, m in enumerate(assistants):
                assert m["content"] == avant[(x["id"], k)], (x["id"], x["turn"], k)
            x["history"] = [{**m, "content": apres[(x["id"], k)]} if m.get("role") == "assistant" else m
                            for k, m in zip(_rangs(x.get("history") or []), x.get("history") or [])]
            totaux[f"{banc}:historiques_changes"] += x["history"] != next(
                b for b in bruts[banc] if (b["id"], b["turn"]) == (x["id"], x["turn"]))["history"]
        (POST / f"v2m__{banc}.jsonl").write_text(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in posts[banc]), encoding="utf-8")
    spec = importlib.util.spec_from_file_location("controles_v2m", TAG / "controles_code_v2m.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    d7 = {f"{quoi}_{motif}": compte_d7(mod, rs["vertical"], rs["lot_v2"], noms, m)
          for quoi, rs in (("brut", bruts), ("post", posts))
          for motif, m in (("regle", clarte.META), ("avenant", META_AVENANT))}
    verif = {b: controle_verificateur(bruts[b], posts[b]) for b in ("vertical", "lot_v2")}
    # Tous les contrôles du banc (D2 à D8, C1 à C5, lectures, paires), rejoués sans changement sur les sorties
    # post-traitées : le script du tag lit son dossier (`ICI`), pointé ici sur `post/` ; il y écrit son JSON.
    mod.ICI = POST
    mod.main([])
    sortie = {"methode": __doc__, "noms_officiels": len(noms), "anciennes_phrases": anciennes,
              "nouvelles_phrases": {"PHRASE_LISTE_LIMITEE": vf.PHRASE_LISTE_LIMITEE, "PHRASE_VOIE": vf.PHRASE_VOIE},
              "motif_avenant": META_AVENANT, "remplacements": dict(totaux), "D7": d7, "verificateur": verif}
    (POST / "rejeu_d7_v2m.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"remplacements": dict(totaux),
                      "D7": {k: {x: v[x] for x in ("meta", "tirets_longs_du_modele", "clairiere_citee", "tenu")}
                             for k, v in d7.items()},
                      "verificateur": {b: {k: v[k] for k in ("textes_changes_controles", "verdicts_changes")}
                                       for b, v in verif.items()}}, ensure_ascii=False, indent=1))
    return 1 if any(v["verdicts_changes"] for v in verif.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
