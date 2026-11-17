"""Poursuites d'études nationales de l'Onisep (vague 2, ordre 2026-11-16-1340 ; GO de Jarvis du 16/11).

Conception : docs/catalogue/CONCEPTION-V2-poursuites-onisep.md, tirage relu docs/catalogue/relecture/ (30 sur 30 justes).
Source : Idéo-Fiches formations de l'Onisep (`onisep_ideo_fiches_formations`, ODbL, citée), bloc `poursuites_etudes`
de chaque fiche : liens NATIONAUX d'un diplôme (FOR) vers un autre (FOR). Jamais d'une fiche vers une fiche.

Ce qui est posé, et rien d'autre :
- un nœud `dn:lp:<mention normée>` par mention de licence pro née de SISE, et le lien `releve_de` de chaque licence pro
  née de SISE vers lui (règle `sise_lp_mention`, égalité exacte de la mention normée) ;
- un lien de nature `poursuite_onisep` d'un nœud de diplôme national vers un autre (règle `onisep_poursuite`, statut
  `exact_code`), quand les deux bouts sont en base :
    - départ : le nœud `dn:` qui porte l'identifiant `onisep_for` de la fiche Onisep (posé par le lot métiers) ;
    - arrivée : le nœud `dn:` qui porte l'identifiant `onisep_for` de la poursuite ; sinon, pour une « licence pro
      mention X », le nœud `dn:lp:` de la mention normée X (qui reçoit alors cet `onisep_for`).
  La preuve porte les deux FOR et le libellé verbatim de la poursuite.

Leviers de falsification (jamais en usage normal), ORIENTIA_SABOTAGE_ONISEP = onisep_hors_brut (un lien absent du brut),
onisep_mauvais_depart (un lien part d'un nœud sans l'identifiant de son départ), onisep_lp_approchee (une arrivée en
licence pro par le début de la mention). Chacun doit faire refuser la construction (T-ONISEP-POURSUITE).
"""
from __future__ import annotations

import os
import re
import sqlite3
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

from src.collect.insertion import norme_libelle

SOURCE = "onisep_ideo_fiches_formations"
REGLE = "onisep_poursuite"
REGLE_LP = "sise_lp_mention"
NATURE = "poursuite_onisep"
SABOTAGES = ("onisep_hors_brut", "onisep_mauvais_depart", "onisep_lp_approchee")
LP = re.compile(r"licence pro(?:fessionnelle)? mention (.*)$")


def sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_ONISEP") or None
    if s is not None and s not in SABOTAGES:
        raise ValueError(f"ORIENTIA_SABOTAGE_ONISEP={s!r} inconnu ; connus : {', '.join(SABOTAGES)}")
    return s


def source_ligne(verrou: dict) -> dict:
    v = verrou[SOURCE]
    return {"source_id": SOURCE, "libelle": v["producteur"], "url": v["url"], "licence": v["licence"],
            "collecte": v["telecharge_le"], "sha256": v["sha256"], "lignes": v.get("lignes")}


def lire_poursuites(chemin: Path) -> list[tuple[str, str, str, str]]:
    """(FOR de départ, libellé de départ, FOR d'arrivée, libellé verbatim d'arrivée), dans l'ordre du brut."""
    with zipfile.ZipFile(chemin) as z:
        noms = [n for n in z.namelist() if n.endswith(".xml")]
        if len(noms) != 1:
            raise ValueError(f"{chemin} : {len(noms)} fichiers XML, un seul attendu")
        racine = ET.fromstring(z.read(noms[0]))
    out = []
    for x in racine:
        for p in x.iter("formation_poursuite_Etudes"):
            out.append((x.findtext("identifiant"), x.findtext("libelle_complet"), p.get("id"), (p.text or "").strip()))
    return out


def mention_lp(texte: str) -> str | None:
    m = LP.match(texte or "")
    return norme_libelle(m.group(1)) if m else None


class PoursuitesOnisep:
    def __init__(self, constructeur, formations: list[dict], poursuites: list[tuple[str, str, str, str]]) -> None:
        self.c, self.g = constructeur, constructeur.g
        self.formations = formations
        self.poursuites = poursuites
        self.sabotage = sabotage()
        self.comptes: Counter = Counter()

    def construire(self) -> None:
        version = self.c.version(REGLE)
        # Nœuds de mention des licences pro nées de SISE.
        lp: dict[str, list[str]] = defaultdict(list)
        for f in self.formations:
            if f.get("espace") == "univ" and f.get("type_libelle") == "Licence professionnelle":
                lp[norme_libelle(f["filiere"])].append(f["id"])
        version_lp = self.c.version(REGLE_LP)
        for mention, ids in sorted(lp.items()):
            noeud = f"dn:lp:{mention}"
            self.g.ajouter_noeud(noeud, "diplome_national", f"Licence professionnelle mention {mention.lower()}",
                                 REGLE_LP, type_formation="licence_pro", attributs={"mention_norme": mention})
            self.g.ajouter_identifiant(noeud, "mention_officielle_norme", mention, "sise_diplomes_2024_25")
            for fid in sorted(ids):
                self.g.ajouter_lien(fid, noeud, REGLE_LP, version_lp, preuve=f"mention normée = {mention}")
                # Vague métiers (B451, relevé par Claudette 2 sur feat/train-1 le 17/11) : sans source, `lien_lu` (jointure
                # sur `source`) écartait ces 1 086 liens sans erreur, et `metiers(id=...)` ne trouvait pas le diplôme.
                self.g.lien[(fid, noeud, "releve_de")]["source_id"] = "sise_diplomes_2024_25"
        par_for: dict[str, list[str]] = defaultdict(list)
        for (noeud, systeme, valeur) in self.g.identifiant:
            if systeme == "onisep_for" and noeud.startswith("dn:"):
                par_for[valeur].append(noeud)
        for dep_for, _, arr_for, texte in self.poursuites:
            departs = sorted(par_for.get(dep_for, []))
            arrivees = sorted(par_for.get(arr_for, []))
            if not arrivees:
                m = mention_lp(texte)
                if self.sabotage == "onisep_lp_approchee" and m and not lp.get(m):
                    proches = sorted(k for k in lp if k.startswith(m[:12]))
                    m = proches[0] if proches else m
                if m and m in lp:
                    arrivees = [f"dn:lp:{m}"]
                    self.g.ajouter_identifiant(arrivees[0], "onisep_for", arr_for, SOURCE)
            if not departs or not arrivees:
                self.comptes["hors base (départ ou arrivée)"] += 1
                continue
            if len(departs) > 1 or len(arrivees) > 1:
                self.comptes["refusé, plusieurs nœuds pour un FOR"] += 1
                continue
            de, vers = departs[0], arrivees[0]
            if self.sabotage == "onisep_mauvais_depart":
                de = next((n for n in sorted(self.g.noeud) if n.startswith("dn:") and n != de
                           and (n, "onisep_for", dep_for) not in self.g.identifiant), de)
            self._lien(de, vers, version, f"{dep_for} -> {arr_for} : {texte}")
        if self.sabotage == "onisep_hors_brut" and self.comptes["liens"]:
            a, b = sorted(n for n in self.g.noeud if n.startswith("dn:bts:"))[:2]
            self._lien(a, b, version, "FOR.0 -> FOR.0 : inventé")

    def _lien(self, de: str, vers: str, version: str, preuve: str) -> None:
        if (de, vers, NATURE) in self.g.lien:
            self.comptes["doublon du brut ignoré"] += 1
            return
        self.g.ajouter_lien(de, vers, REGLE, version, nature=NATURE, preuve=preuve)
        self.g.lien[(de, vers, NATURE)]["source_id"] = SOURCE
        self.comptes["liens"] += 1

    def meta(self) -> dict:
        return {"regle": REGLE, "source": SOURCE, "sabotage": self.sabotage, "comptes": dict(sorted(self.comptes.items()))}


def controler(con: sqlite3.Connection, poursuites: list[tuple[str, str, str, str]]) -> dict[str, list]:
    """T-ONISEP-POURSUITE, lu sur la base construite :
    - un lien de la nature va d'un `dn:` vers un `dn:`, avec la source Onisep ;
    - son couple (FOR de départ, FOR d'arrivée), lu dans la preuve, est un couple du brut ;
    - le départ porte l'identifiant `onisep_for` du FOR de départ, l'arrivée celui du FOR d'arrivée ;
    - une arrivée `dn:lp:` a pour mention normée exactement celle du libellé verbatim ;
    - une licence pro reliée à un `dn:lp:` a exactement sa mention normée ;
    - un identifiant `onisep_for` d'un nœud `dn:lp:` vient d'une poursuite du brut de même mention normée."""
    brut = {(d, a): t for d, _, a, t in poursuites}
    ids = {(n, v) for n, v in con.execute("SELECT noeud_id, valeur FROM identifiant WHERE systeme = 'onisep_for'")}
    fautes = []
    for de, vers, preuve, source in con.execute(
            "SELECT de, vers, preuve, source_id FROM lien WHERE nature = ?", (NATURE,)):
        m = re.match(r"(FOR\.\d+) -> (FOR\.\d+) : (.*)$", preuve or "", re.S)
        if not (de.startswith("dn:") and vers.startswith("dn:")) or source != SOURCE or not m:
            fautes.append((de, vers, "lien hors forme"))
            continue
        d, a, texte = m.groups()
        if (d, a) not in brut or brut[(d, a)] != texte:
            fautes.append((de, vers, "couple absent du brut"))
        elif (de, d) not in ids or (vers, a) not in ids:
            fautes.append((de, vers, "bout sans l'identifiant Onisep de la poursuite"))
        elif vers.startswith("dn:lp:") and mention_lp(texte) != vers[len("dn:lp:"):]:
            fautes.append((de, vers, "licence pro rattachée par une mention différente"))
    # L'identifiant Onisep posé sur un nœud de licence pro vient d'une poursuite du brut de même mention exacte (un
    # raccord approché masqué par un lien déjà présent laisserait sinon un FOR faux sur le nœud).
    textes: dict[str, set] = defaultdict(set)
    for _, _, a, t in poursuites:
        textes[a].add(mention_lp(t))
    for noeud, for_ in sorted(ids):
        if noeud.startswith("dn:lp:") and noeud[len("dn:lp:"):] not in textes.get(for_, set()):
            fautes.append((noeud, for_, "identifiant Onisep d'une autre mention"))
    for fid, vers, filiere in con.execute(
            "SELECT l.de, l.vers, f.filiere FROM lien l JOIN formation f ON f.id = l.de WHERE l.regle_id = ?", (REGLE_LP,)):
        if norme_libelle(filiere) != vers[len("dn:lp:"):]:
            fautes.append((fid, vers, "fiche reliée à une autre mention"))
    return {"T-ONISEP-POURSUITE": fautes[:5]} if fautes else {}
