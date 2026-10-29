"""B262, train P2 (ordre 2026-10-28-0840, décision de Jarvis du 28/10) : table des campus à l'étranger reliés à leur
établissement en France, chaque ligne avec sa source (page officielle de l'école), relue par Jarvis.

Usage : python docs/couverture/p2/b262_table_campus.py <dossier des pages brutes>

Mesure du 28/10 sur la base L4 : 21 fiches à l'étranger (lieu en département 99), 3 avec un identifiant Paysage
(Dauphine Londres et Madrid, EM Normandie Oxford), 18 sans. Ce script écrit une ligne pour chacune des 18 :
- reliée (paysage de l'établissement en France, porté par une fiche de la base) quand une page officielle de l'école
  rattache le campus ; l'extrait est relu mot pour mot dans la page archivée (rien n'est écrit sinon) ;
- non reliée sinon, avec la raison (aucune source officielle trouvée, aucun établissement en France dans la base, pas un
  campus d'une école française). Jamais un rapprochement par le nom : le nom a servi à chercher, la page à prouver.
Statut « propose » : la construction ne pose l'identifiant qu'une fois la ligne validée.

Pages relevées le 28/10/2026 par curl (statut 200) ; PDF lus par pdftotext.
"""
from __future__ import annotations

import csv
import hashlib
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
SORTIE = RACINE / "data/reference/domaines/campus_etranger.csv"
PAGES = RACINE / "data/reference/domaines/sources/campus_etranger"
ESSEC_SG = ("www.essec.edu_en_campus_singapore_", "https://www.essec.edu/en/campus/singapore/",
            "Singapore campus - ESSEC Asia-Pacific")
ESSEC_RA = ("www.essec.edu_fr_actualites_essec-fete-10-ans-impact-campus-essec-afrique-ambition-internationale",
            "https://www.essec.edu/fr/actualites/essec-fete-10-ans-impact-campus-essec-afrique-ambition-internationale",
            "À l’occasion du dixième anniversaire de son implantation à Rabat, l’ESSEC Business School célèbre une décennie "
            "d’ancrage sur le continent africain")
EMN = ("en.em-normandie.com_node_100865", "https://en.em-normandie.com/node/100865", "Facilities of EM Normandie's Dublin Campus")
ESSCA_BU = ("www.essca.eu_en_10-campuses-around-the-world_budapest",
            "https://www.essca.eu/en/10-campuses-around-the-world/budapest", "ESSCA School of Management in Budapest")
ESSCA_MA = ("www.essca.eu_app_uploads_2026_02_20260204-cp-essca-campus-malaga.pdf",
            "https://www.essca.eu/app/uploads/2026/02/20260204-cp-essca-campus-malaga.pdf",
            "Présente à Malaga depuis 2023, l’ESSCA School of Management inaugure son nouveau campus malaguène")
EIGSI = ("eigsi_cp_casablanca_2017.pdf", "https://www.eigsi.fr/wp-content/uploads/CP-EIGSI-Casablanca-2017.pdf",
         "Deux campus et une organisation basée sur une gouvernance unique")
RELIEES = {"psup:28455": ("Y0uj4", "ESSEC Business School", ESSEC_SG),
           "psup:31987": ("Y0uj4", "ESSEC Business School", ESSEC_RA),
           "psup:43117": ("Y0uj4", "ESSEC Business School", ESSEC_RA),
           "psup:39294": ("NAzKJ", "Ecole de management de Normandie", EMN),
           "psup:48015": ("19ezc", "ESSCA School of Management", ESSCA_BU),
           "psup:50455": ("19ezc", "ESSCA School of Management", ESSCA_MA),
           "psup:47581": ("1UWns", "EIGSI La Rochelle", EIGSI),
           "psup:528": ("1UWns", "EIGSI La Rochelle", EIGSI)}
NON_RELIEES = {
    "psup:28555": "TBS Education : aucun identifiant Paysage sur les fiches de l'école en France dans la base (Toulouse, Paris)",
    "psup:31816": "TBS Education : aucun identifiant Paysage sur les fiches de l'école en France dans la base (Toulouse, Paris)",
    "psup:48258": "Y Schools (SCBS Troyes, paysage WadM1) : aucune page officielle de l'école trouvée le 28/10 (presse seulement)",
    "psup:45703": "Y Schools (EIME) : aucune page officielle de l'école trouvée le 28/10 (presse seulement)",
    "psup:25295": "IFSI de Monaco : aucun établissement en France dont il serait un campus",
    "psup:32547": "lycée français de Rabat (réseau AEFE) : pas un campus d'un établissement de la base",
    "psup:32548": "lycée français de Rabat (réseau AEFE) : pas un campus d'un établissement de la base",
    "psup:32549": "lycée français de Rabat (réseau AEFE) : pas un campus d'un établissement de la base",
    "psup:32550": "lycée français de Rabat (réseau AEFE) : pas un campus d'un établissement de la base",
    "psup:41055": "Papeete (Polynésie française) : collectivité française, rangée « Etranger » par le lieu de la base ; "
                  "défaut de lieu à corriger, pas un campus à l'étranger",
}
NOTE = "B262, relevé du 28/10/2026 (ordre 2026-10-28-0840), proposé à la relecture de Jarvis"


def texte(p: Path) -> str:
    if p.suffix == ".pdf":
        s = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True, check=True).stdout
    else:
        s = p.read_text(encoding="utf-8", errors="replace")
        s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S)
        s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s).strip()


def main(bruts: str) -> int:
    src = Path(bruts)
    lignes = []
    for fid, (paysage, etab, (nom, url, extrait)) in sorted(RELIEES.items()):
        if extrait not in texte(src / nom):
            raise ValueError(f"{fid} : extrait absent de {nom}")
        PAGES.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / nom, PAGES / nom)
        lignes.append({"id": fid, "paysage": paysage, "etablissement_france": etab, "statut": "propose", "url": url,
                       "page": nom, "sha256": hashlib.sha256((PAGES / nom).read_bytes()).hexdigest(), "extrait": extrait,
                       "relu_par": "", "relu_le": "", "note": NOTE})
    for fid, raison in sorted(NON_RELIEES.items()):
        lignes.append({"id": fid, "paysage": "", "etablissement_france": "", "statut": "non_relie", "url": "", "page": "",
                       "sha256": "", "extrait": "", "relu_par": "", "relu_le": "", "note": f"{NOTE} ; {raison}"})
    if len(lignes) != 18:
        raise ValueError(f"{len(lignes)} lignes pour 18 fiches à l'étranger sans Paysage (mesure du 28/10)")
    with SORTIE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    print({"reliees": len(RELIEES), "non_reliees": len(NON_RELIEES)})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
