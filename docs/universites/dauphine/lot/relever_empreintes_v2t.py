"""Lot Dauphine (v2t) : relève les empreintes de la v2t et les écrit dans `src/api/v2.py` (ATTENDU_V2T) et
`docs/prod/empreintes_attendues.json` (bloc v2). Même méthode que la v2s (`docs/couverture/p2/relever_empreintes.py`) :
jamais tapées (règle 13 iii). Le relevé FINAL se fait depuis un `git archive` du commit gelé (src_v2_sha identique sur
l'arbre et sur l'archive, contrôlé à part), avant la recette.

    python docs/universites/dauphine/lot/relever_empreintes_v2t.py <base.sqlite>
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))


def main(base: str) -> int:
    from src.api import v2 as sv2
    from src.v2 import connaissance as kn
    from src.v2 import prompt as pr
    base_p = Path(base)
    src = sv2.sha_src_v2()
    fichier = sv2._sha256_fichier(base_p)
    manifeste = json.loads(base_p.with_name("base_etape_c.manifest.json").read_text(encoding="utf-8"))
    canonique = manifeste["sortie"]["empreinte_canonique"][:12]
    corpus = hashlib.sha256((kn.CORPUS_DEFAUT / "sections.jsonl").read_bytes()).hexdigest()[:12]
    prompt = pr.SHAS_FICHIER[sv2.PROMPTS["v2t"]][:12]
    if pr.VALIDES.get(sv2.PROMPTS["v2t"], "")[:12] != prompt:
        raise SystemExit(f"prompt {sv2.PROMPTS['v2t']} ({prompt}) absent de VALIDES ou différent : validation de Matteo d'abord")
    api = RACINE / "src/api/v2.py"
    t = api.read_text(encoding="utf-8")
    motif = re.compile(r'ATTENDU_V2T = \{\*\*ATTENDU_V2S, "src_v2_sha": "[^"]*", "prompt_fichier_sha": "[^"]*", '
                       r'"corpus_sha": "[^"]*",\n(\s+)"base_sha256": "[^"]*"\}')
    if len(motif.findall(t)) != 1:
        raise ValueError("ATTENDU_V2T introuvable ou en double dans src/api/v2.py")
    api.write_text(motif.sub(lambda m: f'ATTENDU_V2T = {{**ATTENDU_V2S, "src_v2_sha": "{src}", "prompt_fichier_sha": '
                                       f'"{prompt}", "corpus_sha": "{corpus}",\n{m.group(1)}"base_sha256": "{fichier}"}}',
                             t), encoding="utf-8")
    emp = RACINE / "docs/prod/empreintes_attendues.json"
    e = json.loads(emp.read_text(encoding="utf-8"))
    e["v2"].update({"version": "v2t", "src_v2_sha": src, "base_sha_fichier": fichier[:12], "base_empreinte": canonique,
                    "prompt_fichier_sha": prompt, "corpus_sha": corpus})
    emp.write_text(json.dumps(e, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"src_v2_sha": src, "prompt_fichier_sha": prompt, "base_sha_fichier": fichier[:12],
                      "base_empreinte": canonique, "corpus_sha": corpus}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
