"""C4 : catalogues v2f, v2g, v2h, v2i sur deux git archive, comparés à l'octet. Aucun modèle.

    python -I catalogue_diff.py <racine_avant> <racine_apres>
"""
import json, subprocess, sys
CODE = ("import json,sys; sys.path.insert(0, sys.argv[1]); from src.v2.outils import catalogue; "
        "print(json.dumps({'v2f': catalogue(True, True), 'v2g': catalogue(True, True, fil=True), "
        "'v2h': catalogue(True, True, fil=True, metiers=True), "
        "'v2i': catalogue(True, True, fil=True, metiers=True, metiers_v06=True)}, ensure_ascii=False, sort_keys=False))")
av, ap = (json.loads(subprocess.run([sys.executable, "-I", "-c", CODE, r], capture_output=True, text=True, check=True).stdout)
          for r in sys.argv[1:3])
print({v: "identique" if json.dumps(av[v], ensure_ascii=False) == json.dumps(ap[v], ensure_ascii=False) else "DIFFÈRE"
       for v in av})
