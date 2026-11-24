"""Preuve d'équivalence entre deux têtes pour les .py modifiés : AST brut, AST sans docstrings, docstrings changées.
Usage (depuis la racine du dépôt) : python equivalence_ast.py <tête A> <tête B>. Code de sortie 1 si un AST sans
docstrings diffère. Les commentaires # ne sont pas dans l'AST : un AST sans docstrings identique prouve que seuls des
commentaires et des docstrings ont changé. Une docstring lue à l'exécution (`__doc__`) changerait un comportement :
le script liste celles qui changent, pour qu'on vérifie qu'aucune n'est lue (grep __doc__ / getdoc)."""
import ast, subprocess, sys

A, B = sys.argv[1], sys.argv[2]
fichiers = [f for f in subprocess.run(["git", "diff", "--name-only", A, B, "--", "*.py"], capture_output=True, text=True,
                                      check=True).stdout.split() if f]

def source(tete, f):
    r = subprocess.run(["git", "show", f"{tete}:{f}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None      # fichier absent de cette tête

def docstrings(arbre):
    out = {}
    for n in ast.walk(arbre):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            d = ast.get_docstring(n, clean=False)
            if d is not None:
                out[getattr(n, "name", "<module>")] = d
    return out

def sans_docstrings(arbre):
    for n in ast.walk(arbre):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body \
                and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) \
                and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:] or [ast.Pass()]
    return ast.dump(arbre, include_attributes=False)

ko = 0
print(f"têtes {A} -> {B} ; .py modifiés : {len(fichiers)}")
for f in fichiers:
    sa, sb = source(A, f), source(B, f)
    if sa is None or sb is None:
        print(f"- {f} : {'ajouté' if sa is None else 'supprimé'} entre les deux têtes (compté comme une différence)")
        ko += 1
        continue
    a, b = ast.parse(sa), ast.parse(sb)
    brut = ast.dump(a) == ast.dump(b)
    sd = sans_docstrings(ast.parse(sa)) == sans_docstrings(ast.parse(sb))
    da, db = docstrings(a), docstrings(b)
    changees = sorted(k for k in set(da) | set(db) if da.get(k) != db.get(k))
    print(f"- {f} : AST brut identique {brut} ; AST sans docstrings identique {sd} ; docstrings changées {changees}")
    ko += not sd
sys.exit(1 if ko else 0)
