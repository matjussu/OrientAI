"""Passe les lots restants, deux à la fois. Un lot sans JSON valide est rejoué une fois. Une coupure de quota arrête tout : aucune relance sans le go de Matteo (grille, section 3)."""
import json, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ICI = Path(__file__).parent
ARRET = {"v": False}

def ok(n):
    f = ICI / "sorties" / f"{n}.json"
    if not f.exists():
        return False
    try:
        d = json.loads(f.read_text())
        a = json.loads(re.sub(r"^```(?:json)?|```$", "", d["result"].strip()).strip())
        oids = re.findall(r"=== TACHE oid=(\w+)", (ICI / "lots" / f"{n}.txt").read_text())
        return not d.get("is_error") and [x["oid"] for x in a] == oids
    except Exception:
        return False

def passe(n):
    for essai in (1, 2):
        if ARRET["v"]:
            return
        if ok(n):
            return
        r = subprocess.run([str(ICI / "juger.sh"), n], capture_output=True, text=True)
        print(r.stdout.strip(), "essai", essai, flush=True)
        txt = (ICI / "sorties" / f"{n}.json").read_text()[:3000]
        if re.search(r"usage limit|rate.?limit|limit reached|hit your|quota", txt, re.I) and not ok(n):
            ARRET["v"] = True
            print("ARRET QUOTA", n, txt[:300], flush=True)
            return
    if not ok(n):
        print("ECHEC", n, flush=True)

lots = sorted(p.stem for p in (ICI / "lots").glob("*.txt"))
reste = [n for n in lots if not ok(n)]
print(len(lots), "lots,", len(reste), "à passer", time.strftime("%H:%M:%S"), flush=True)
with ThreadPoolExecutor(2) as ex:
    list(ex.map(passe, reste))
print("fin", sum(ok(n) for n in lots), "/", len(lots), "ARRET" if ARRET["v"] else "", time.strftime("%H:%M:%S"), flush=True)
