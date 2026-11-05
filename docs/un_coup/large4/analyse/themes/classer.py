"""Rangement de chaque défaut relevé dans un thème, à l'aveugle du modèle (classeur `claude -p`, sans outil). Thèmes fixés après lecture de 80 défauts, avant de compter. Sortie : `themes/sorties/*.json`."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ICI = Path(__file__).parent
THEMES = """sans_aide : des chiffres, fourchettes ou listes sans tri ; ne dit pas à qui chaque voie convient, ne recommande rien, n'aide pas à choisir
renonce : renonce ou renvoie ailleurs sur ce qui était attendu (« je n'ai pas ... dans mes sources », « regarde la fiche »), y compris la formation demandée non trouvée
manque_fond : élément nécessaire absent, sans renoncement dit : voie courante, étape, condition, mise en garde, conseil concret
reforme_sante : ne signale pas, ou contredit, le remplacement de PASS et LAS à la rentrée 2027
erreur_procedure : procédure, règle, droit ou fait présenté faux (hors chiffres), source mal lue
chiffre_mal_lu : chiffre faux, mal lu, mal placé (mauvais niveau, mauvaise année, mauvaise portée), ou taux d'accès utilisé comme une chance ou un niveau de difficulté
situation_ignoree : la réponse ne tient pas compte de qui parle ou de sa situation : traité comme un lycéen de terminale, âge, niveau, ville, contrainte, tour précédent oublié
a_cote : répond à une autre question, verdict non fondé, « oui » ou « non » qui ne correspond pas, contradiction interne
jargon_compte : mots internes, comptes de base (« 344 dans mes sources », « ma recherche a rendu »), sigles non expliqués, formule juridique brute
forme_longueur : trop long, désordre, détail de procédure hors sujet, liste d'établissements à rallonge, bloc inutile
questions_finales : plusieurs questions ou propositions à la fin, question qui redemande ce qui est su
francais : phrase mal formée, français incorrect, intitulés bruts collés
registre_ton : tutoiement ou vouvoiement inadapté, ton mal ajusté, accueil de la détresse maladroit, encart d'aide mal placé
autre : rien de ce qui précède"""
B = [json.loads(l) for l in open(ICI.parent / "defauts_bruts.jsonl")]
TAILLE = 110
def lot(n):
    f = ICI / "sorties" / f"{n:03}.json"
    bloc = B[n * TAILLE:(n + 1) * TAILLE]
    if f.exists():
        try:
            if len(json.loads(f.read_text())) == len(bloc): return
        except Exception: pass
    lignes = "\n".join(f"{n * TAILLE + k} | {b['type']} | {(b.get('citation') or '')[:120]} | {b['explication'][:260]}" for k, b in enumerate(bloc))
    prompt = f"Range chaque défaut d'une réponse d'assistant d'orientation dans UN thème, celui qui décrit le mieux le fond du reproche, pas son étiquette de départ.\n\nThèmes :\n{THEMES}\n\nLignes (numéro | étiquette | citation | explication) :\n{lignes}\n\nRéponds uniquement par un objet JSON {{\"numéro\":\"thème\", ...}}, un par ligne, sans texte autour."
    cwd = "/tmp/claude-1000/-home-matteo-linux-projets/a6d54161-c485-4691-b42d-fd6e1a9244d4/scratchpad/juge_cwd"
    for _ in range(2):
        r = subprocess.run(["/home/matteo_linux/.nvm/versions/node/v22.22.1/bin/claude", "-p", "Suis la consigne de l'entrée standard.", "--model", "claude-sonnet-5-5", "--effort", "low", "--system-prompt", "Tu ranges des lignes dans des thèmes et tu rends uniquement du JSON.", "--tools", "", "--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence", "--output-format", "json"], input=prompt, capture_output=True, text=True, cwd=cwd, timeout=600)
        try:
            d = json.loads(json.loads(r.stdout)["result"].strip().removeprefix("```json").removesuffix("```").strip())
            if len(d) == len(bloc):
                f.write_text(json.dumps(d, ensure_ascii=False)); print("ok", n, flush=True); return
        except Exception as e:
            print("essai raté", n, str(e)[:100], r.stdout[:200], flush=True)
    print("ECHEC", n, flush=True)
with ThreadPoolExecutor(2) as ex:
    list(ex.map(lot, range(len(B) // TAILLE + 1)))
print("fin", flush=True)
