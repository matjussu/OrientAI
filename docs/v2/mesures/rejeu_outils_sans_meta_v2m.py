"""v2m, ordre 2026-10-14-1400 : rejeu des archives après la réécriture des textes d'outils sans « ma base ».

Ce qui change dans le vérificateur : deux consignes de réécriture (texte envoyé au modèle, sans effet sur un verdict)
et trois détecteurs qui lisent le texte du modèle, étendus à « recensé(e)(s) ici », la formule que les outils
emploient désormais : `_ABSENCE_BASE` (+ « pas/non (encore) recensé »), `_LIMITE_LISTE_METIERS` et `_RESTRICTION_VOIE`
(+ « recensé(e)(s) ici »). Rien d'autre (diff du 14/10).

Corpus : chaque ligne de `results/**/*.jsonl` qui porte une trace v2 (brouillons et réponse finale), comme
`rejeu_verificateur.py`. Deux lectures, vérificateur de la branche avant l'ordre (commit passé en argument) contre
celui de l'arbre :
1. les trois détecteurs, ligne par ligne, texte sans accents comme le code le lit : toute ligne où la liste des
   correspondances diffère est publiée (un détecteur lu sur une phrase ne peut changer que si une ligne change) ;
2. `verifier` et `mal_nommes` sur chaque texte, valeurs des outils de la conversation jusqu'à ce tour.
Critère écrit avant le run : aucun verdict ne change ; sinon la liste.
Usage (racine du worktree) : python docs/v2/mesures/rejeu_outils_sans_meta_v2m.py <commit_avant>
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import verificateur as neuf  # noqa: E402

DETECTEURS = ("_ABSENCE_BASE", "_LIMITE_LISTE_METIERS", "_RESTRICTION_VOIE")


def module_au_commit(commit: str):
    source = subprocess.run(["git", "show", f"{commit}:src/v2/verificateur.py"], cwd=RACINE, check=True,
                            capture_output=True, text=True).stdout
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(source)
    spec = importlib.util.spec_from_file_location("verificateur_avant", f.name)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def textes_archives():
    convs = defaultdict(list)
    for p in sorted((RACINE / "results").rglob("*.jsonl")):
        for k, ligne in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines()):
            if '"outils"' not in ligne:
                continue
            try:
                x = json.loads(ligne)
            except ValueError:
                continue
            t = x.get("trace") if isinstance(x, dict) else None
            if isinstance(t, dict) and isinstance(t.get("outils"), list):
                convs[(str(p.relative_to(RACINE)), x.get("id"))].append((x.get("turn") or 0, k, x))
    for (fichier, cid), tours in convs.items():
        valeurs: list = []
        for _, _, x in sorted(tours, key=lambda z: (z[0], z[1])):
            t = x["trace"]
            valeurs = valeurs + [v for o in t["outils"] for v in (o.get("valeurs") or [])]
            for texte in [*(t.get("brouillons") or []), x.get("answer") or ""]:
                if texte:
                    yield f"{fichier} {cid} t{x.get('turn')}", texte, valeurs


def main() -> int:
    ancien = module_au_commit(sys.argv[1])
    # Témoin positif, joué avant : la nouvelle formule est vue par les détecteurs neufs, pas par les anciens.
    assert neuf._ABSENCE_BASE.search("ce metier n'est pas encore recense ici")
    assert not ancien._ABSENCE_BASE.search("ce metier n'est pas encore recense ici")
    for nom in ("_LIMITE_LISTE_METIERS", "_RESTRICTION_VOIE"):
        assert getattr(neuf, nom).search("les deux voies sont recensees ici"), nom
        assert not getattr(ancien, nom).search("les deux voies sont recensees ici"), nom
    textes = lignes_vues = 0
    detecteurs, verdicts = [], []
    for ou, texte, valeurs in textes_archives():
        textes += 1
        for ligne in texte.split("\n"):
            lignes_vues += 1
            s = neuf._sans_accents(ligne)
            for nom in DETECTEURS:
                a = [m.group(0) for m in getattr(ancien, nom).finditer(s)]
                b = [m.group(0) for m in getattr(neuf, nom).finditer(s)]
                if a != b:
                    detecteurs.append({"ou": ou, "detecteur": nom, "avant": a, "apres": b, "ligne": ligne[:200]})
        ra, rb = ancien.verifier(texte, valeurs), neuf.verifier(texte, valeurs)
        cle = lambda cs: sorted((round(c["valeur"], 4), c["unite"]) for c in cs)  # noqa: E731
        va = (cle(ra["non_adosses"]), cle(ancien.mal_nommes(texte, ra["adosses"], valeurs)))
        vb = (cle(rb["non_adosses"]), cle(neuf.mal_nommes(texte, rb["adosses"], valeurs)))
        if va != vb:
            verdicts.append({"ou": ou, "avant": va, "apres": vb})
    sortie = {"commit_avant": sys.argv[1], "textes": textes, "lignes": lignes_vues,
              "detecteurs_changes": len(detecteurs), "verdicts_verificateur_changes": len(verdicts),
              "detail_detecteurs": detecteurs, "detail_verdicts": verdicts}
    Path(__file__).with_suffix(".json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n",
                                                   encoding="utf-8")
    print(json.dumps({k: v for k, v in sortie.items() if not k.startswith("detail")}, ensure_ascii=False))
    return 1 if detecteurs or verdicts else 0


if __name__ == "__main__":
    sys.exit(main())
