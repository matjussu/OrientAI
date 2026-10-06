"""Lance un script de mesure avec le code du premier `src` de PYTHONPATH, et écrit sur stderr le fichier du
vérificateur réellement chargé (le témoin que « avant » mesure bien le code fautif). Usage :
    PYTHONPATH=<export du code> python lancer_avec_code.py <script> [args]"""
import runpy, sys
script, *argv = sys.argv[1:]
sys.path[0] = __import__("os").path.dirname(__import__("os").path.abspath(script))
import src.v2.verificateur as v
print("CODE", v.__file__, "debut_ligne" in open(v.__file__).read(), file=sys.stderr)
sys.argv = [script, *argv]
runpy.run_path(script, run_name="__main__")
