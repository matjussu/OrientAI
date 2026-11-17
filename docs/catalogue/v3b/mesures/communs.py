"""Lecture commune des fichiers bruts de la mesure V3b (écoles privées reconnues).

Lecture seule. Chemin des bruts passé par la variable V3B_BRUTS (défaut : le dossier de référence du 17/11).
Les familles reprennent la classification de la carte v0 (`docs/couverture/carte_v0/mesures/compare_onisep.py`),
importée telle quelle pour que les comptes se recoupent avec ceux de la carte.
"""
from __future__ import annotations

import csv
import hashlib
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(DEPOT / "docs/couverture/carte_v0/mesures"))
from compare_onisep import famille_onisep  # noqa: E402

BRUTS = Path(os.environ.get("V3B_BRUTS", Path.home() / "projets/_orientai-ref/v3b-mesures-2026-11-17/bruts"))

FICHIERS = {
    "actions": "ideo_es_2026-10-20.csv",            # Onisep 1a, version du 20/10/2026
    "formations": "onisep_5fa591127f501.csv",       # Onisep 1b, téléchargé le 17/11/2026
    "structures": "onisep_5fa586da5c4b6.csv",       # Onisep 1c, téléchargé le 17/11/2026
    "passage": "onisep_6152ccdf850ef.csv",          # Onisep 1g, téléchargé le 17/11/2026
    "fiches": "ideo_fiches_formations.xml",         # Onisep 1d, version du 06/11/2026 (copie du 16/11)
    "rncp_standard": "rncp/Standard.csv",           # RNCP, export CSV du 17/11/2026 (fichiers datés du 16/11)
    "rncp_certificateurs": "rncp/Certificateurs.csv",
    "rncp_rome": "rncp/Rome.csv",
    "rncp_voies": "rncp/VoixdAcces.csv",
    "rncp_partenaires": "rncp/Partenaires.csv",
}

# Les familles demandées par l'ordre (Jarvis, 17/11), avec leur étiquette de la carte v0.
FAMILLES = {
    "titre RNCP (école spécialisée)": lambda r: famille_onisep(r) == "école spécialisée, titre RNCP",
    "diplôme visé (école spécialisée)": lambda r: famille_onisep(r) == "école spécialisée, diplôme visé",
    "grade de licence (école spécialisée)": lambda r: famille_onisep(r) == "école spécialisée, grade de licence",
    "grade de master (école spécialisée)": lambda r: famille_onisep(r) == "école spécialisée, grade de master",
    "école de commerce visé bac+4/5": lambda r: (r["FOR type"] or "").strip()
    == "diplôme d'école de commerce visé de niveau bac + 4 ou 5",
    "école d'ingénieurs": lambda r: famille_onisep(r) == "école d'ingénieurs",
}
# Pour situer, sans mesure détaillée : familles voisines, hors de la demande.
VOISINES = {
    "école de commerce visé bac+3": lambda r: (r["FOR type"] or "").strip() == "diplôme d'école de commerce visé (bac + 3)",
    "bachelor (sciences et ingénierie, agro)": lambda r: famille_onisep(r) == "bachelor (grade de licence ou visa)",
    "label CGE (MS, MSc)": lambda r: famille_onisep(r) == "label CGE (MS, MSc)",
    "certificat d'école (non reconnu)": lambda r: famille_onisep(r) == "école spécialisée, certificat d'école (non reconnu)",
}


def chemin(nom: str) -> Path:
    return BRUTS / FICHIERS[nom]


def empreinte(nom: str) -> str:
    return hashlib.sha256(chemin(nom).read_bytes()).hexdigest()[:12]


def lire_csv(nom: str) -> list[dict]:
    with open(chemin(nom), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def for_id(url: str | None) -> str | None:
    m = re.search(r"(FOR\.\d+)", url or "")
    return m.group(1) if m else None


def num_rncp(texte: str | None) -> str | None:
    """« 39221 », « RNCP39221 » ou une URL francecompetences.fr/.../rncp/39221/ -> « RNCP39221 »."""
    t = (texte or "").strip()
    m = re.search(r"rncp/(\d+)", t, re.I) or re.fullmatch(r"(?:RNCP)?\s*(\d+)", t, re.I)
    return f"RNCP{m.group(1)}" if m else None


def fiches_xml() -> dict[str, ET.Element]:
    racine = ET.parse(chemin("fiches")).getroot()
    return {f.findtext("identifiant"): f for f in racine}


def bac_plus(texte: str | None) -> int | None:
    m = re.search(r"bac\s*\+\s*(\d+)", texte or "")
    return int(m.group(1)) if m else None


def annees(texte: str | None) -> int | None:
    m = re.search(r"(\d+)\s*ans?\b", texte or "")
    return int(m.group(1)) if m else None
