"""Train P2 (v2s, ordre 2026-10-28-0840) : relève les empreintes de la v2s sur l'arbre courant et les écrit dans
`src/api/v2.py` (ATTENDU_V2S) et `docs/prod/empreintes_attendues.json` (bloc v2). Provisoires tant que le lot avance ;
le relevé final se fait sur `git archive` du commit du lot, avant la recette (règle 13 iii : jamais tapées).

    python docs/couverture/p2/relever_empreintes.py <base.sqlite>
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))


def main(base: str) -> int:
    from src.api import v2 as sv2
    base_p = Path(base)
    src = sv2.sha_src_v2()
    fichier = sv2._sha256_fichier(base_p)
    manifeste = json.loads(base_p.with_name("base_etape_c.manifest.json").read_text(encoding="utf-8"))
    canonique = manifeste["sortie"]["empreinte_canonique"][:12]
    # 29/10 : le corpus aussi (B261 l'a changé) ; même calcul que `src/api/v2.py` au démarrage (sections.jsonl).
    from src.v2 import connaissance as kn
    corpus = hashlib.sha256((kn.CORPUS_DEFAUT / "sections.jsonl").read_bytes()).hexdigest()[:12]
    api = RACINE / "src/api/v2.py"
    t = api.read_text(encoding="utf-8")
    motif = re.compile(r'ATTENDU_V2S = \{\*\*ATTENDU_V2R, "src_v2_sha": "[^"]*",(?: "corpus_sha": "[0-9a-f]*",)?\n'
                       r'(\s+)"base_sha256": "[0-9a-f]*"\}')
    if len(motif.findall(t)) != 1:
        raise ValueError("ATTENDU_V2S introuvable ou en double dans src/api/v2.py")
    api.write_text(motif.sub(lambda m: f'ATTENDU_V2S = {{**ATTENDU_V2R, "src_v2_sha": "{src}", "corpus_sha": "{corpus}",\n'
                                       f'{m.group(1)}"base_sha256": "{fichier}"}}', t), encoding="utf-8")
    emp = RACINE / "docs/prod/empreintes_attendues.json"
    e = json.loads(emp.read_text(encoding="utf-8"))
    e["v2"].update({"version": "v2s", "src_v2_sha": src, "base_sha_fichier": fichier[:12], "base_empreinte": canonique,
                    "prompt_fichier_sha": sv2.ATTENDU_V2R["prompt_fichier_sha"], "corpus_sha": corpus})
    emp.write_text(json.dumps(e, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"src_v2_sha": src, "base_sha_fichier": fichier[:12], "base_empreinte": canonique, "corpus_sha": corpus}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
