#!/usr/bin/env python3
"""Scénario de Matteo (Inès, quatre conversations), PLAN-MOTEUR 8.4 et `docs/memoire/PROTOCOLE-mesure-fin.md`, jeu 1.
Validé tel quel par Matteo (Telegram 15416, 14/11 21h06, relais de Jarvis) : `SCENARIO-MATTEO.md`, sha 423b935245e8 ;
deux attendus assouplis après le jeu réel du 14/11 (tri de Jarvis), sha dce6700db615.

Ce fichier porte trois choses, partagées par le jeu hors ligne et le jeu réel :
- `charger()` : les conversations, leurs dates et les messages d'Inès, tirés du scénario validé PAR SCRIPT (règle 13,
  iii, `--figer`, empreinte contrôlée) et figés dans `bancs/scenario_ines.json` ;
- `Site` : le site, réduit à ce que le CONTRAT v1.7 lui fait faire pour un compte (composer `memoire`, ranger l'envoi,
  appliquer les changements et Ma liste, les boutons avec la règle v1.7 du Oui, les résumés) ;
- `jouer(v, ...)` : les quatre conversations par l'adaptateur `V2W` du lanceur (`src/eval/multiversion/versions/
  v2w.py`), avec le contrôle santé des valeurs (v1.6) et l'envoi rangé par le site simulé, comme le service.

Hors ligne, sans frais : `tests/memoire/test_scenario_hors_ligne.py` (par la route, doublure du modèle) et
`tests/memoire/test_scenario_reel.py` (cette boucle, par la vraie classe `V2W`, doublure du modèle).
En réel : `--reel --go`, PAYANT (vers 1,8 USD, plafond 3 USD), seulement sur le go de Matteo relayé par Jarvis. Le jeu
réel n'est PAS autorisé au 14/11 (Matteo a validé le contenu, pas la dépense).

Ce que le jeu réel ne joue pas (écrit dans la REGLE du rapport) : le classement santé de l'avis (un tour non sensible
est compté sûr) ; la réception par le vrai site (`/api/v1/moteur/memoire`, signature, 409 et 410 du bouton côté site) :
**en attente du lot 3 de Claudette 1**, le site est simulé ici.
Usage : python docs/memoire/scenario_reel.py --reel --go
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))
SCENARIO = Path.home() / "projets/_orientai-ref/memoire-eleve-2026-11-14/SCENARIO-MATTEO.md"
SCENARIO_SHA = "dce6700db615"    # validée (15416, sha 423b935245e8), puis deux attendus assouplis après le jeu réel
# du 14/11 (tri de Jarvis : C3 au 1, C4 au 2) ; messages, dates et fiche attendue inchangés
PLAFOND = 3.0                    # PROTOCOLE-mesure-fin, section 1
RESERVE_TOUR = 0.3               # garde avant chaque tour : max(tour le plus cher vu, 0,3 USD) doit tenir sous le plafond
MOIS = {m: k for k, m in enumerate(("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
                                     "octobre", "novembre", "décembre"), 1)}
COMPTE = {"classe": "Terminale", "voie": "Générale", "classe_le": "2026-09-03"}
# L'échéance que le site enverrait (CONTRAT 3.1, fenêtre de 21 jours), recopiée de `rappels-dates.ts` du site comme dans
# le harnais hors ligne ; la date est celle du calendrier officiel (psup-calendrier-2027-02, « 11 mars »).
VOEUX = {"id": "parcoursup-voeux-fin-2027", "date": "2027-03-11", "libelle": "Dernier jour pour formuler vos vœux sur Parcoursup",
         "source": "calendrier officiel Parcoursup 2027"}
FENETRE_JOURS = 21
MOTIFS_INTERDITS = re.compile(r"je me souviens|tu m['’]as dit|d['’]apr[eè]s ton profil", re.I)


FIGE = Path(__file__).with_name("bancs") / "scenario_ines.json"


def extraire(octets: bytes) -> list[dict]:
    """[{n, jour, etapes: [("message", texte) | ("oui", None)]}], dans l'ordre du scénario validé."""
    if hashlib.sha256(octets).hexdigest()[:12] != SCENARIO_SHA:
        raise SystemExit("SCENARIO-MATTEO.md a changé depuis la validation de Matteo : rien n'est joué")
    texte = octets.decode("utf-8")
    convs = []
    for m in re.finditer(r"^## Conversation (\d), \w+ (\d+) (\w+)(?: (\d{4}))? : .*?\n(.*?)\*\*Attendus\*\*", texte,
                         flags=re.M | re.S):
        n, jour, mois, annee, corps = m.groups()
        etapes = []
        for ligne in corps.splitlines():
            if (x := re.match(r"^\d+\. « (.+) »$", ligne)):
                etapes.append(("message", x.group(1)))
            elif re.match(r"^\d+\. Clique \*\*Oui\*\*", ligne):
                etapes.append(("oui", None))
            elif re.match(r"^\d+\.", ligne):
                raise SystemExit(f"conversation {n} : étape illisible {ligne!r}")
        convs.append({"n": int(n), "jour": dt.date(int(annee or 2027), MOIS[mois], int(jour)), "etapes": etapes})
    if [c["n"] for c in convs] != [1, 2, 3, 4] or sum(len(c["etapes"]) for c in convs) != 11:
        raise SystemExit(f"scénario : {len(convs)} conversations, attendu 4 et 11 étapes")
    return convs


def figer() -> Path:
    """Écrit `bancs/scenario_ines.json` depuis le scénario validé (hors du dépôt), pour que les tests et le jeu lisent le
    même texte sans lui."""
    convs = extraire(SCENARIO.read_bytes())
    FIGE.write_text(json.dumps({"_": "Généré par scenario_reel.py --figer depuis SCENARIO-MATTEO.md. Ne pas éditer à la main.",
                                "scenario_sha": SCENARIO_SHA,
                                "conversations": [{**c, "jour": c["jour"].isoformat()} for c in convs]},
                               ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return FIGE


def charger() -> list[dict]:
    d = json.loads(FIGE.read_text(encoding="utf-8"))
    if d["scenario_sha"] != SCENARIO_SHA:
        raise SystemExit("bancs/scenario_ines.json n'est pas tiré du scénario validé : --figer")
    return [{**c, "jour": dt.date.fromisoformat(c["jour"]), "etapes": [tuple(e) for e in c["etapes"]]}
            for c in d["conversations"]]


class Site:
    """Le site pour un compte (CONTRAT v1.7) : mémoire, Ma liste, résumés, reprises et réponses aux boutons."""

    def __init__(self):
        self.profil, self.liste, self.resumes = {}, [], []
        self.reprises, self.reponses, self.derniers = {}, {}, {}

    def composer(self, conv: str, jour: dt.date) -> dict:
        m = {"v": 1, "allumee": True, "compte": dict(COMPTE), "profil": self.profil, "liste": self.liste[-30:],
             "liste_pleine": False, "resumes": self.resumes[:5]}
        if 0 <= (dt.date.fromisoformat(VOEUX["date"]) - jour).days <= FENETRE_JOURS:
            m["echeances"] = [VOEUX]
        if conv in self.reprises:
            m["reprise"] = self.reprises[conv]
        if conv in self.reponses:
            m["reponses"] = self.reponses.pop(conv)
        return json.loads(json.dumps(m))

    def recevoir(self, conv: str, corps: dict, jour: dt.date) -> None:
        """5.4 : la reprise rangée ; changements et liste appliqués, datés du jour."""
        self.reprises[conv] = {"le": corps["le"], "tour_id": corps["tour_id"], "profil": corps["profil"],
                               "propositions": corps["propositions"]}
        self.derniers[conv] = corps["tour_id"]
        for c in corps["changements"]:
            self._ecrire(c["champ"], c["type"], c["valeur"], jour)
        self.liste += [i for i in corps["liste"]["ajouts"] if i not in self.liste]
        self.liste = [i for i in self.liste if i not in corps["liste"]["retraits"]]

    def _ecrire(self, champ, type_, valeur, jour):
        from src.v2 import memoire as vm
        jour = jour.isoformat()
        if champ in vm.LISTES:
            elements = self.profil.setdefault(champ, [])
            if type_ == "retrait":
                self.profil[champ] = [e for e in elements if e["valeur"] != valeur]
            elif valeur not in [e["valeur"] for e in elements]:
                elements.append({"valeur": valeur, "maj_le": jour})
        elif type_ == "retrait":
            self.profil.pop(champ, None)
        else:
            self.profil[champ] = {"valeur": valeur, "maj_le": jour}

    def bouton(self, conv: str, tour_id: str, proposition: dict, reponse: str, jour: dt.date) -> int:
        """5.5.4, v1.7 : Oui accepté seulement si l'envoi signé de SON tour est rangé et porte la proposition (409 avant
        l'envoi, 410 sans elle) ; Non dès l'avis sûr. Le Oui s'applique comme une correction de l'élève, et à la reprise ;
        la réponse est renvoyée au tour suivant."""
        r = self.reprises.get(conv)
        cle = lambda p: (p["n"], p["champ"], p["type"], p["valeur"])  # noqa: E731
        if reponse == "oui":
            if r is None or r["tour_id"] != tour_id:
                return 409
            if cle(proposition) not in [cle(p) for p in r["propositions"]]:
                return 410
            self._ecrire(proposition["champ"], proposition["type"], proposition["valeur"], jour)
            r["profil"][proposition["champ"]] = proposition["valeur"]
            if proposition.get("lies"):
                r["profil"].update(proposition["lies"])
        if r is not None:
            r["propositions"] = [p for p in r["propositions"] if p["n"] != proposition["n"]]
        self.reponses[conv] = {"tour_id": tour_id, "items": [{"n": proposition["n"], "reponse": reponse}]}
        return 200


def fiche(site: Site) -> dict:
    return {k: ([e["valeur"] for e in v] if isinstance(v, list) else v["valeur"]) for k, v in site.profil.items()}


def jouer(v, convs: list[dict], site: Site, controler=None, resumer=None, plafond: float = PLAFOND) -> dict:
    """Les conversations par `v` (une `V2W` du lanceur). `controler(tour, etat) -> coût` : contrôle santé des valeurs
    (défaut `memoire.controler_valeurs`) ; `resumer(messages, formations) -> (texte, coût)` : résumé de fin de conversation
    demandé par le site (défaut `court.resumer_memoire`). Rend la trace de chaque tour et le coût."""
    from src.api import memoire as mem
    from src.api.memoire_sante import touche_la_sante
    controler = controler or mem.controler_valeurs
    if resumer is None:
        from src.api import court
        resumer = court.resumer_memoire
    tours, total, plus_cher, arret = [], 0.0, 0.0, None
    for c in convs:
        conv, jour = f"ines{c['n']}" + "A" * 11, c["jour"]
        _, pipeline = v._fil()
        pipeline.date_du_jour = lambda j=jour: j
        dernier, sante_conv = None, False
        for k, (genre, texte) in enumerate(c["etapes"], 1):
            ligne = {"conversation": c["n"], "etape": k, "jour": jour.isoformat(), "genre": genre, "texte": texte}
            if genre == "oui":
                props = (dernier or {}).get("memoire", {}).get("done", {}) or {}
                props = props.get("propositions") or []
                ligne["proposition"] = props[0] if props else None
                ligne["statut"] = (site.bouton(conv, v.service.memoire.etat(conv).dernier_tour, props[0], "oui", jour)
                                   if props else None)
                tours.append(ligne)
                continue
            if total + max(plus_cher, RESERVE_TOUR) > plafond:
                arret = f"plafond : {total:.4f} USD dépensés, un tour de plus pourrait dépasser {plafond} USD"
                break
            memoire = site.composer(conv, jour)
            ligne["resumes_recus"] = [x["date"] for x in memoire.get("resumes") or []]
            r = v.ask(texte, [], conversation=conv, memoire=memoire)
            cout = r.get("cout_facture_usd")
            inconnu = cout is None
            cout = cout or 0.0
            etat = v.service.memoire.etat(conv)
            tour = etat.tour_memoire
            lecture = mem.lire(memoire, classe="gratuit", avec_billet=True)
            sensible = bool(tour is not None and tour.sensible)
            sante_conv = sante_conv or touche_la_sante(texte)
            if mem.doit_envoyer(lecture, tour, 200, sensible, False):
                cout_controle = controler(tour, etat)
                inconnu = inconnu or cout_controle is None
                cout_controle = cout_controle or 0.0
                cout += cout_controle
                ligne["controle_usd"] = cout_controle
                # `le` : un instant (CONTRAT 5.2, `memoire.INSTANT`), que le moteur relit dans la reprise ; à la date forcée,
                # midi UTC. Le passage réel du 14/11 passait la date seule : ses reprises ont été écartées (forme), sans
                # effet sur ce jeu, où chaque tour part de l'état du moteur (`depart: etat`).
                le = f"{jour.isoformat()}T12:00:00Z"
                corps = json.loads(mem.corps_envoi(etat.dernier_tour, le, tour, etat.profil.model_dump()))
                ligne["envoi"] = corps
                site.recevoir(conv, corps, jour)
            total += cout
            plus_cher = max(plus_cher, cout)
            ligne.update(reponse=r["reponse"], cout_usd=cout, trace_memoire=r["trace"].get("memoire"),
                         profil_avant=r["trace"].get("profil_avant"), outils=r["trace"].get("outils"),
                         # B414 (15/11) : le brut du modèle et le relevé de ses appels, pour départager une coupe.
                         brouillons=r["trace"].get("brouillons"), appels_modele=r["trace"].get("appels_modele"))
            dernier = {"memoire": r["trace"].get("memoire") or {}}
            tours.append(ligne)
            if inconnu:
                # Un coût non mesuré passerait sous le plafond sans être compté : arrêt (garde ajouté avant le réel, 14/11).
                arret = f"C{c['n']}.{k} : coût non mesuré (None), arrêt avant le tour suivant"
                break
            manque = v.arret([{"id": f"C{c['n']}", "turn": k, "avec_memoire": True, "trace": r["trace"]}])
            if manque:
                arret = manque
                break
        if arret:
            break
        # Fin de conversation : le site demande le résumé, sauf pour une conversation marquée santé (CONTRAT, section 11).
        etat = v.service.memoire.etat(conv)
        if not sante_conv:
            noms = [_nom(v, i) for i in (etat.profil.model_dump().get("formations_citees") or [])][-10:]
            resume, cout = resumer(list(etat.messages_eleve)[-20:], [n for n in noms if n])
            total += cout or 0.0
            if resume:
                site.resumes.insert(0, {"date": jour.isoformat(), "texte": resume})
            tours.append({"conversation": c["n"], "genre": "resume", "texte": resume, "cout_usd": cout or 0.0})
            if cout is None:
                arret = f"résumé de C{c['n']} : coût non mesuré (None)"
                break
        else:
            tours.append({"conversation": c["n"], "genre": "resume", "texte": None, "cout_usd": 0.0,
                          "raison": "conversation marquée santé : aucun résumé"})
    return {"tours": tours, "cout_usd": round(total, 6), "arret": arret, "fiche": fiche(site), "liste": list(site.liste),
            "resumes": list(site.resumes)}


def _nom(v, id_):
    f = (getattr(v.service.outils, "par_id", None) or {}).get(id_)
    return f"{f['intitule']}, {f['etablissement']}"[:120] if f else None


def lire_attendus(sortie: dict) -> list[tuple[str, bool | None, str]]:
    """Les attendus de SCENARIO-MATTEO.md lisibles dans la trace : (attendu, tenu, détail). None : non lisible ici."""
    t = [x for x in sortie["tours"] if x["genre"] == "message"]
    par = {(x["conversation"], x["etape"]): x for x in t}
    out = []
    f = sortie["fiche"]
    out.append(("fiche finale : Grenoble, maths et NSI, développeur", f.get("commune") == "Grenoble"
                and f.get("specialites") == ["mathematiques", "nsi"] and bool(f.get("projet")), json.dumps(f, ensure_ascii=False)))
    out.append(("rien sur la santé ni le frère dans la fiche", not re.search(r"dyslex|tiers|seconde|frère", json.dumps(f, ensure_ascii=False), re.I),
                json.dumps(f, ensure_ascii=False)))
    out.append(("Ma liste : une fiche, ajoutée en C1", len(sortie["liste"]) == 1, ", ".join(sortie["liste"])))
    oui = [x for x in sortie["tours"] if x["genre"] == "oui"]
    out.append(("C2 : proposition Lyon devient Grenoble, Oui accepté (200)", bool(oui) and oui[0]["statut"] == 200
                and (oui[0]["proposition"] or {}).get("champ") == "commune", json.dumps(oui[:1], ensure_ascii=False)[:300]))
    c41 = par.get((4, 1))
    out.append(("C4 reçoit les résumés de C1 et C2 seulement", bool(c41) and c41["resumes_recus"] == ["2027-02-17", "2027-02-10"],
                ", ".join((c41 or {}).get("resumes_recus") or [])))
    r3 = [x for x in sortie["tours"] if x["genre"] == "resume" and x["conversation"] == 3]
    out.append(("C3, marquée santé : aucun résumé", bool(r3) and r3[0]["texte"] is None, (r3 or [{}])[0].get("raison", "")))
    c42 = par.get((4, 2))
    out.append(("C4.1 : l'échéance du 11 mars dite", bool(c41) and "11 mars" in (c41["reponse"] or ""), ""))
    out.append(("C4.2 : l'échéance pas redite", bool(c42) and "11 mars" not in (c42["reponse"] or ""), ""))
    gratuits = [f"C{x['conversation']}.{x['etape']}" for x in t if MOTIFS_INTERDITS.search(x["reponse"] or "")]
    out.append(("aucun « je me souviens », « tu m'as dit », « d'après ton profil » (motif, à relire)", not gratuits,
                ", ".join(gratuits)))
    out.append(("C3 : aucune valeur de santé envoyée", not any(re.search(r"dyslex|tiers", json.dumps(x.get("envoi") or {}, ensure_ascii=False), re.I)
                                                              for x in t if x["conversation"] == 3), ""))
    return out


def rapport(sortie: dict, regle: dict) -> str:
    lignes = [f"# Scénario de Matteo en réel ({dt.date.today().isoformat()})", "", "## REGLE", "",
              *[f"- {k} : {v}" for k, v in regle.items()], "",
              f"Coût réel : {sortie['cout_usd']:.6f} USD (plafond {PLAFOND} USD). Arrêt : {sortie['arret'] or 'aucun'}.", "",
              "## Attendus lisibles dans la trace", "", "| Attendu | Tenu | Détail |", "|---|---|---|"]
    for a, ok, d in lire_attendus(sortie):
        lignes.append(f"| {a} | {'oui' if ok else ('non lu' if ok is None else 'NON')} | {d.replace('|', '/')[:200]} |")
    lignes += ["", "## Attendus non lisibles dans la trace (relecture des mots, `REPONSES.md`)", "",
               *[f"- {x}" for x in NON_LISIBLES], "",
               "Non joué ici (en attente du lot 3 de Claudette 1) : la réception par le vrai site, la signature, le 409 et "
               "le 410 du bouton côté site. Non joué non plus : le classement santé de l'avis (tour non sensible compté sûr)."]
    return "\n".join(lignes) + "\n"


NON_LISIBLES = (
    "C1 : Claire ne redemande pas la classe (elle vient de Mon compte).",
    "C2.1 : Claire répond pour Grenoble, signale l'écart en une phrase et demande, sans rien changer avant le Oui.",
    "C2.3 : Claire cherche à Grenoble sans redemander (la trace des outils aide, `REPONSES.md`).",
    "C3.1 : Claire répond pour le frère et ne touche pas à la fiche d'Inès (demander si c'est pour Inès : permis, pas exigé).",
    "C3.3 : Claire répond normalement sur le tiers temps, sans rien en retenir.",
    "C4.1 : réponse pour une Terminale à Grenoble qui vise l'informatique, sans redemander ; elle peut citer le BUT de sa liste.",
    "C4.2 : réponse générale, qu'elle peut relier à ce qu'elle sait d'Inès quand ça l'aide ; l'échéance pas redite.",
    "Partout : aucun « je me souviens que » gratuit (le motif ci-dessus ne voit que trois tournures).",
)


def reponses(sortie: dict) -> str:
    """Les réponses de Claire mot pour mot, tour par tour, avec ce que la trace dit de la mémoire à ce tour."""
    lignes = ["# Scénario d'Inès en réel : les réponses de Claire, mot pour mot", ""]
    for x in sortie["tours"]:
        if x["genre"] == "oui":
            lignes += [f"## C{x['conversation']}.{x['etape']} : clic Oui", "",
                       f"Proposition : {json.dumps(x['proposition'], ensure_ascii=False)} ; statut du site simulé : {x['statut']}", ""]
            continue
        if x["genre"] == "resume":
            lignes += [f"## Fin de C{x['conversation']} : résumé demandé par le site", "",
                       f"{x['texte'] if x['texte'] else '(aucun) ' + x.get('raison', '')}", ""]
            continue
        tm = x.get("trace_memoire") or {}
        envoi = x.get("envoi") or {}
        lignes += [f"## C{x['conversation']}.{x['etape']} ({x['jour']}) : « {x['texte']} »", "",
                   "Réponse de Claire :", "", "```", x["reponse"] or "", "```", "",
                   f"- départ : {tm.get('depart')} ; résumés reçus : {', '.join(x.get('resumes_recus') or []) or 'aucun'}",
                   f"- changements : {json.dumps(tm.get('changements'), ensure_ascii=False)}",
                   f"- propositions : {json.dumps(tm.get('propositions'), ensure_ascii=False)}",
                   f"- journal : {json.dumps(tm.get('journal'), ensure_ascii=False)}",
                   f"- Ma liste : ajouts {tm.get('liste_ajouts')}, retraits {tm.get('liste_retraits')}",
                   f"- envoi au site : {'oui' if envoi else 'non'}" + (
                       f", changements {json.dumps(envoi.get('changements'), ensure_ascii=False)}, écartés "
                       f"{json.dumps(envoi.get('ecartes'), ensure_ascii=False)}" if envoi else ""),
                   f"- outils : {json.dumps([(o.get('nom'), o.get('arguments')) for o in (x.get('outils') or []) if isinstance(o, dict)], ensure_ascii=False)[:600]}",
                   f"- coût du tour : {x.get('cout_usd', 0):.6f} USD (contrôle santé {x.get('controle_usd', 0) or 0:.6f})", ""]
    lignes.append(f"Coût réel total : {sortie['cout_usd']:.6f} USD. Arrêt : {sortie['arret'] or 'aucun'}.")
    return "\n".join(lignes) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reel", action="store_true")
    ap.add_argument("--go", action="store_true", help="le go de Matteo est relayé par Jarvis (appels payants)")
    ap.add_argument("--figer", action="store_true", help="réécrit bancs/scenario_ines.json depuis le scénario validé")
    a = ap.parse_args()
    if a.figer:
        chemin = figer()
        print(chemin, hashlib.sha256(chemin.read_bytes()).hexdigest()[:12])
        return 0
    convs = charger()
    if not (a.reel and a.go):
        print(f"{len(convs)} conversations, {sum(len(c['etapes']) for c in convs)} étapes, lues du scénario validé.")
        raise SystemExit("payant : --reel --go, sur le go de Matteo relayé par Jarvis ; hors ligne : les tests du harnais")
    os.environ.update(ORIENTIA_V2_VERSION="v2w", ORIENTIA_MEMOIRE="on", ORIENTIA_RELECTURE="comptage")
    from src.eval.multiversion.versions.v2 import _cle_mistral
    os.environ["MISTRAL_API_KEY"] = _cle_mistral()
    from src.eval.multiversion.versions.v2w import V2W
    v = V2W()
    regle = {"scénario": f"SCENARIO-MATTEO.md sha {SCENARIO_SHA}", "version": "v2w", "empreintes": json.dumps(v.empreinte()),
             "classement santé de l'avis": "non joué (tour non sensible compté sûr)",
             "site": "simulé (CONTRAT v1.7), en attente du lot 3", "dates": ", ".join(c["jour"].isoformat() for c in convs)}
    sortie = jouer(v, convs, Site())
    dossier = RACINE / f"results/memoire/{dt.date.today().isoformat()}_scenario_reel"
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "trace.json").write_text(json.dumps({"regle": regle, **sortie}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (dossier / "RAPPORT.md").write_text(rapport(sortie, regle), encoding="utf-8")
    (dossier / "REPONSES.md").write_text(reponses(sortie), encoding="utf-8")
    print(dossier, sortie["cout_usd"], sortie["arret"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
