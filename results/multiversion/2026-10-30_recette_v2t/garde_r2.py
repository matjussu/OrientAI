"""Recette v2t, R2 en parallèle de l'éclaireur L3 de Claudette 2 (accord de Jarvis du 30/10, 14h07) : lance UNE commande
de banc et l'arrête si la RAM disponible passe sous 1 Go ou si C: passe sous 15 Go libres. Relevé toutes les 5 s, donc
au moins avant chaque conversation. L'arrêt vise le PID du banc lancé ici (jamais un motif), puis écrit la raison.

    python results/multiversion/2026-10-30_recette_v2t/garde_r2.py <nom> -- <commande...>
Sortie : garde_r2_<nom>.json (relevés min, arrêt éventuel).
"""
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

ICI = Path(__file__).resolve().parent
# Levier de falsification (règle 9) : GARDE_R2_SABOTAGE=ram monte le seuil au-dessus de toute RAM ; la garde doit arrêter.
RAM_MIN_KO = 1024 ** 3 if os.environ.get("GARDE_R2_SABOTAGE") == "ram" else 1024 * 1024
C_MIN_OCTETS = 15 * 1024 ** 3


def ram_dispo_ko() -> int:
    for ligne in Path("/proc/meminfo").read_text().splitlines():
        if ligne.startswith("MemAvailable:"):
            return int(ligne.split()[1])
    raise RuntimeError("MemAvailable absent de /proc/meminfo : garde aveugle")


def c_libre() -> int:
    return shutil.disk_usage("/mnt/c").free


def main() -> int:
    nom, sep, cmd = sys.argv[1], sys.argv[2], sys.argv[3:]
    if sep != "--" or not cmd:
        raise SystemExit("usage : garde_r2.py <nom> -- <commande...>")
    etat = {"nom": nom, "commande": cmd[:3], "ram_min_ko": ram_dispo_ko(), "c_min_go": round(c_libre() / 1024 ** 3, 2),
            "arret": None, "debut": time.strftime("%Y-%m-%dT%H:%M:%S")}
    if etat["ram_min_ko"] < RAM_MIN_KO and os.environ.get("GARDE_R2_SABOTAGE") != "ram" or c_libre() < C_MIN_OCTETS:
        etat["arret"] = "seuil déjà franchi avant le lancement"
    else:
        p = subprocess.Popen(cmd)
        while p.poll() is None:
            r, c = ram_dispo_ko(), c_libre()
            etat["ram_min_ko"] = min(etat["ram_min_ko"], r)
            etat["c_min_go"] = min(etat["c_min_go"], round(c / 1024 ** 3, 2))
            if r < RAM_MIN_KO or c < C_MIN_OCTETS:
                etat["arret"] = f"RAM {r // 1024} Mo, C: {c / 1024 ** 3:.1f} Go : banc arrêté (PID {p.pid})"
                p.send_signal(signal.SIGINT)
                try:
                    p.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    p.kill()
                break
            time.sleep(5)
        etat["code"] = p.wait()
    etat["fin"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    (ICI / f"garde_r2_{nom}.json").write_text(json.dumps(etat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(etat, ensure_ascii=False))
    return 3 if etat["arret"] else etat["code"]


if __name__ == "__main__":
    sys.exit(main())
