"""Prototype A : un appel décide des recherches, le code les exécute et lit les fiches, un appel rédige.

Ordre 2026-11-02-1500 (go de Matteo 14009 et 14012), étude `_orientai-ref/seance-moteur-2026-11-02/ETUDE-architecture.md`,
section 7. Ce n'est pas du code de prod : aucune version de `src/api/v2.py` ne le sert.

Pourquoi hors de `src/v2` : l'empreinte `src_v2_sha` ne lit que les fichiers de `src/v2` (`src/api/v2.py`, `sha_src_v2`).
Ce module laisse donc l'empreinte de la prod v2t intacte (f9853139b994, relue au démarrage du service le 02/11), et les
trois bras de l'éclaireur (prod v2t, A avec réflexion, A sans réflexion) tournent sur le même service, démarré une fois,
empreintes vérifiées.

Le tour :
1. **plan** : le premier appel, avec les outils et une note qui lui demande toutes ses recherches en une fois. Son
   réglage de réflexion est `effort_plan` (None : celui de la prod, réfléchi). La sonde du 26/10 (lot vitesse 2,
   `docs/vitesse/lot2/RAPPORT-analyse-vitesse-2.md` de feat/vitesse-lot2, section 3) a vu « none » au premier appel
   sauter la recherche de procédure 2 fois sur 2 où le réglage par défaut la demandait : la réflexion reste au plan.
2. **le code** exécute toutes les recherches du plan (même chemin que la boucle de la prod, `_executer`), puis lit
   d'office les fiches des formations retrouvées par `trouver_formation` (`_lire_d_office`).
3. **rédaction** : un appel, réglage `effort_redaction` (None : réfléchi, bras A1 ; "none" : sans réflexion, bras A2).
   Il garde le droit à UNE série de recherches de plus (`RELANCES_MAX`), pour les tours qui relancent (16 % du banc
   vertical, étude section 3) ; après elle, un dernier appel rédige sans outils.
4. **aucune réécriture** (décision de Matteo 14012, « on laisse GLM écrire les chiffres comme il souhaite ») : le
   brouillon est contrôlé pour la trace seulement, puis rendu tel quel par `_fin`, comme en prod (citations, sources,
   désignation, aide).

Combo (`plan_decide`, ordre 2026-11-03-1116, Matteo 14091 et 14093) : le modèle du plan décide de TOUTES les recherches, le
modèle de la rédaction écrit sans outils. Deux corrections par mécanisme, mesurées à l'essai du 02/11
(`results/un_coup/2026-11-02_modeles/tours.jsonl`, bras m) :
- la seconde série est décidée par le modèle du plan (`_decider`). V-INF-05.0 : Flash a appelé `lire_fiche {"detail": true}`
  sans id, la rédaction est repartie sans outils, et l'élève n'a eu aucun chiffre d'EPITA ni de l'Efrei ;
- un plan sans aucune recherche repasse une fois (`_repasser`). V-INF-17.0 : le plan n'a demandé que le profil, et la
  réponse est une liste de voies écrite de mémoire. Le modèle peut confirmer : 5 tours sur 143 de la recette v2t n'appellent
  pas de recherche (présentations, question sur la conversation, stress), `docs/un_coup/combo/REGLE.md`, section 3.

Chaque appel au cerveau porte dans la trace son rôle, son début depuis le début du tour (`debut_s`) et son réglage de
réflexion ; le journal par appel du client (`src/api/cerveau.py`) porte ses jetons et `premier_texte_s`.
"""
from __future__ import annotations

import json
import os
import time
from typing import Callable

from src.eval.grille_d import texte_reponse
from src.v2 import prompt as prompts
from src.v2.pipeline import (DETAIL_DEMANDE, GRATUITS_MAX, IDS_CITES, MESSAGE_PLAFOND, PLAFOND_OUTILS, RELANCE_VIDE,
                             Echeance, EtatConversation, Pipeline, _sabotage, noter_resultat, phrase_etape,
                             phrase_resultat, trouve)

NOTE_PLAN = (
    "Déroulement de ce message : tu demandes d'abord, en une seule fois et ensemble, toutes les recherches et lectures "
    "dont ta réponse aura besoin (mettre_a_jour_profil compris si l'élève s'est décrit). Le système les exécute, puis "
    "lit lui-même les fiches des formations que tes recherches identifient clairement (en détail si l'élève parle de "
    "coût, de budget ou d'alternance). Tu rédiges ensuite ta réponse avec tous ces résultats. Si la question ne demande "
    "aucune recherche, réponds directement.")
NOTE_REDACTION = (
    "Tes recherches ont été exécutées, et le système a lu les fiches des formations qu'elles identifient clairement "
    "(résultats ci-dessus). Une recherche qui rend plusieurs candidats à égalité, ou une longue liste, n'a pas été lue. "
    "Rédige maintenant ta réponse à l'élève à partir de ces résultats. Si un résultat t'oblige à chercher ou à lire "
    "encore (un nom à corriger, une recherche à élargir, une fiche indispensable non lue), tu peux demander une seule "
    "série de recherches ou de lectures de plus, toutes ensemble ; sinon, rédige directement.")
NOTE_FIN = ("Tes recherches sont terminées : tu ne peux plus appeler d'outil. Rédige maintenant ta réponse finale à "
            "l'élève avec ce que tu as, sans annoncer de recherche à venir.")
# Combo : l'appel qui décide de la seconde série, sur le modèle du plan. Mêmes critères que NOTE_REDACTION, sans la
# rédaction. Son texte éventuel est ignoré par le code : « PRET » n'est lu par personne, il évite seulement d'écrire une
# réponse que personne ne lira. Cette note et celle de la repasse ne vont jamais au modèle de la rédaction.
NOTE_DECISION = (
    "Tes recherches ont été exécutées, et le système a lu les fiches des formations qu'elles identifient clairement "
    "(résultats ci-dessus). Une recherche qui rend plusieurs candidats à égalité, ou une longue liste, n'a pas été lue. "
    "La réponse à l'élève sera rédigée après cet appel, à partir de ces résultats, sans autre recherche possible : ne la "
    "rédige pas ici. Si un résultat oblige à chercher ou à lire encore (un nom à corriger, une recherche à élargir, une "
    "fiche indispensable non lue), demande maintenant une seule série de recherches ou de lectures de plus, toutes "
    "ensemble. Sinon, réponds seulement : PRET.")
NOTE_REPASSE = (
    "Tu n'as demandé aucune recherche. La réponse à l'élève sera rédigée après cet appel, à partir des résultats des "
    "outils. Si elle doit parler de formations, de voies, d'écoles, de chiffres ou de démarches, demande maintenant, en "
    "une seule fois et ensemble, les recherches dont elle aura besoin. Si ce message n'en demande vraiment aucune, "
    "réponds seulement : PRET.")
# Les appels qui décident des recherches partent sur le modèle du plan, tous les autres sur celui de la rédaction.
ROLES_PLAN = ("plan", "plan_repasse", "decision")
# Mesure demandée par Matteo (14017, relayée par Jarvis le 02/11) dans les deux bras A, pas dans la prod : chaque chiffre
# porte l'identifiant de sa formation. Référence mesurée par Claudette 1 : 37 à 41 % de chiffres sans identifiant selon
# les versions, 39 % en v2t. Ajoutée aux deux consignes de rédaction ; l'effet de la consigne et celui de l'architecture ne
# se séparent pas sur l'éclaireur.
PHRASE_IDENTIFIANT = ("Chaque chiffre que tu donnes sur une formation porte, dans la même phrase, l'identifiant de cette "
                      "formation entre doubles crochets, tel que l'outil le rend, par exemple [[psup:2495]].")
RELANCES_MAX = 1
# Lecture d'office, réglée sur le test d'accès du 02/11 (`docs/un_coup/acces/acces.txt`, 44 tours des 12 questions,
# plans réels des bancs v2s, v2t, v2u rejoués sur la base v2t) :
# - `trouver_formation` : les candidats au meilleur score s'ils sont au plus LECTURE_GROUPE_MAX (le maximum d'un
#   `lire_fiche` à plusieurs ids). Mesure : une formation nommée donne 1 ou 2 candidats au meilleur score (BUT info
#   d'Aubière 1, licence maths-info de l'UCA 2, portail maths de Saint-Étienne 1) ; un nom d'école en donne 10 à 24
#   (EPITA 10, Efrei 13 à 24). Au-delà, la formation n'est pas identifiée et le code ne lit rien : les 5 premiers d'un
#   tel groupe sont rangés par identifiant, pas par proximité, et ne recoupaient que 5 des 10 fiches que la prod a
#   choisies pour un élève de Créteil (EPITA Lyon, campus Efrei hors d'Île-de-France ; V-INF-05.0, essai du 02/11).
#   La rédaction a la liste et peut relancer pour lire celles qu'elle choisit ;
# - `chercher_formations` et `chercher_masters` : tous les résultats d'une liste de LISTE_COURTE_MAX au plus, qui est la
#   formation nommée retrouvée par critères (master d'actuariat de Lyon 1 : 1 ; masters d'informatique de Gironde : 3 ;
#   manip radio près de Lyon : 2 ou 3). Une liste plus longue n'est pas lue : elle porte déjà ses chiffres, et la lire
#   en entier coûte plus qu'elle ne rapporte (-1,16 à -5,00 USD sur 165 tours, `BESOINS-L3.md` du lot vitesse 3, cité par
#   l'étude, section 3).
# Au plus LECTURE_TOUR_MAX fiches par série de recherches.
LECTURE_GROUPE_MAX = 5
LISTE_COURTE_MAX = 3
LECTURE_TOUR_MAX = 10
ID_LECTURE = "lecture{:02d}"    # 9 caractères alphanumériques, la forme qu'exige Mistral pour un id d'appel d'outil
# Levier de falsification (règle 9), `ORIENTIA_SABOTAGE_UN_COUP`, jamais posé hors des tests :
# `lecture_office_absente`, le code ne lit plus les fiches retrouvées et la rédaction part sans elles. « Aucune
# réécriture » est structurelle (aucun appel après le brouillon) : elle se vérifie au nombre d'appels, pas par un levier.
# `decision_par_redaction` : la rédaction garde les outils et décide de la seconde série (le défaut de V-INF-05.0 m).
# `plan_sans_repasse` : un plan sans recherche part à la rédaction (le défaut de V-INF-17.0 m).
# `consigne_fausse_au_plafond` : la rédaction sans outils s'entend dire qu'elle peut chercher (le défaut de V-INF-20.0 l4, B383).
SABOTAGES = ("lecture_office_absente", "decision_par_redaction", "plan_sans_repasse", "consigne_fausse_au_plafond")


def sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_UN_COUP") or None
    return s if s in SABOTAGES else None


class PipelineUnCoup(Pipeline):
    def __init__(self, *args, effort_plan: str | None = None, effort_redaction: str | None = None,
                 modele_plan: str | None = None, modele_redaction: str | None = None, plan_decide: bool = False, **kwargs):
        super().__init__(*args, **kwargs)
        self.effort_plan, self.effort_redaction = effort_plan, effort_redaction
        self.modele_plan, self.modele_redaction = modele_plan or self.modele, modele_redaction or self.modele
        self.plan_decide = plan_decide

    @classmethod
    def depuis(cls, base: Pipeline, effort_plan: str | None = None, effort_redaction: str | None = None,
               modele_plan: str | None = None, modele_redaction: str | None = None, client=None,
               plan_decide: bool = False) -> "PipelineUnCoup":
        """Le pipeline A construit sur la configuration exacte d'un pipeline de prod (`fabrique_mistral`) : mêmes
        client, outils, filtre, prompt, date, échéance et drapeaux ; seule la conduite du cerveau change. Sans
        `modele_*`, le modèle de la prod ; `client` : celui qui sait servir ces modèles (ordre 2026-11-02-1825) ;
        `plan_decide` : le combo (ordre 2026-11-03-1116)."""
        p = cls.__new__(cls)
        p.__dict__.update(base.__dict__)
        p.effort_plan, p.effort_redaction = effort_plan, effort_redaction
        p.modele_plan, p.modele_redaction = modele_plan or base.modele, modele_redaction or base.modele
        p.plan_decide = plan_decide
        if client is not None:
            p.client = client
        return p

    def repondre(self, message: str, etat: EtatConversation, on_etape: Callable[[dict], None] | None = None) -> dict:
        self._t0_tour = time.time()
        return super().repondre(message, etat, on_etape)

    # ── appels au cerveau ──

    def _appel_role(self, msgs: list[dict], outils: bool, trace: dict, role: str, effort: str | None):
        """Un appel au cerveau avec son modèle et son réglage de réflexion, inscrit dans la trace avec son rôle et son
        début. Les appels qui décident (`ROLES_PLAN`) ont le modèle du plan, tout le reste celui de la rédaction."""
        debut = round(time.time() - self._t0_tour, 2)
        ancien, self.reasoning_effort = self.reasoning_effort, effort
        ancien_modele, self.modele = self.modele, self.modele_plan if role in ROLES_PLAN else self.modele_redaction
        try:
            r = self._appel(msgs, outils, trace)
        finally:
            self.reasoning_effort, self.modele = ancien, ancien_modele
        texte, pensee = texte_reponse(r.choices[0].message)
        trace["appels_modele"][-1].update({"role": role, "debut_s": debut, "effort": effort,
                                           "caracteres_texte": len(texte), "raisonnement": pensee})
        return r.choices[0].message, texte

    def _cerveau(self, message: str, etat: EtatConversation, eleve, trace: dict,
                 on_etape: Callable[[dict], None] | None, historique: list[dict]) -> str:
        # Messages du premier appel : ceux de la prod (`Pipeline._cerveau`), plus la note du plan en fin de système.
        perimetre = getattr(self.outils, "perimetre", None)
        systeme = prompts.systeme(etat.profil.pour_le_modele(), self.prompt,
                                  perimetre.phrase() if perimetre is not None else None)
        if self.date_du_jour is not None:
            jour = self.date_du_jour()
            trace["date_du_jour"] = jour.isoformat()
            if _sabotage() != "sans_date":
                systeme = f"{systeme}\n\n{prompts.note_date(jour)}"
        systeme = f"{systeme}\n\n{NOTE_PLAN}"
        msgs = [{"role": "system", "content": systeme}, *historique, {"role": "user", "content": message}]
        niveau = (trace.get("filtre") or {}).get("mal_etre", "aucun") if self.routeur_v2j else "aucun"
        if niveau != "aucun":
            from src.v2.routeur import NOTE_MODELE
            doux = (trace.get("filtre") or {}).get("encart") == "doux"
            msgs.insert(1, {"role": "system", "content": NOTE_MODELE["leger_doux" if doux else niveau]})
        compteur = {"outils": 0}
        uc = trace["un_coup"] = {"modele_plan": self.modele_plan, "modele_redaction": self.modele_redaction,
                                 "effort_plan": self.effort_plan, "effort_redaction": self.effort_redaction,
                                 "plan": [], "relances": 0, "relance": [], "lectures_office": [],
                                 "plan_sans_recherche": False, "plan_decide": self.plan_decide, "repasse": None,
                                 "decision": None}

        m, texte = self._appel_role(msgs, True, trace, "plan", self.effort_plan)
        if self.plan_decide:
            brouillon = self._combo(m, texte, msgs, etat, trace, compteur, on_etape)
        elif not m.tool_calls:
            # Le plan répond sans aucune recherche : cette réponse est le brouillon, comme en prod.
            uc["plan_sans_recherche"] = True
            brouillon = texte if texte.strip() else self._relance_vide(msgs, trace)
        else:
            uc["plan"] = [tc.function.name for tc in m.tool_calls]
            msgs.append({"role": "assistant", "content": texte, "tool_calls": m.tool_calls})
            nouveaux = self._executer(m.tool_calls, msgs, etat, trace, compteur, on_etape)
            self._lire_d_office(nouveaux, msgs, etat, trace)
            msgs.append({"role": "user", "content": consigne(note_de_redaction(compteur))})
            brouillon = self._rediger(msgs, etat, trace, compteur, on_etape)
        if not brouillon.strip() and _sabotage() != "vide_sans_secours":
            # Comme la prod depuis la v2v (`Pipeline._cerveau`, levier du même nom) : une réponse vide sert le secours.
            raise Echeance("réponse vide après la relance")
        trace["brouillons"].append(brouillon)
        self._controler(brouillon, etat, eleve, trace)     # pour la trace seulement : aucune réécriture
        return brouillon

    # ── combo : le modèle du plan décide, le modèle de la rédaction écrit ──

    def _combo(self, m, texte: str, msgs: list[dict], etat: EtatConversation, trace: dict, compteur: dict,
               on_etape: Callable[[dict], None] | None) -> str:
        """Plan, repasse s'il ne demande aucune recherche, décision de la seconde série, puis rédaction sans outils."""
        uc = trace["un_coup"]
        brouillon_plan = ""
        if m.tool_calls:
            uc["plan"] = [tc.function.name for tc in m.tool_calls]
            self._serie(m, texte, msgs, etat, trace, compteur, on_etape)
        else:
            uc["plan_sans_recherche"], brouillon_plan = True, texte
        cherche = demande_recherche(m)
        if not cherche and sabotage() != "plan_sans_repasse":
            cherche = self._repasser(texte if not m.tool_calls else "", msgs, etat, trace, compteur, on_etape)
        if not cherche and brouillon_plan.strip():
            return brouillon_plan      # le modèle du plan a répondu et confirme qu'il ne faut rien chercher
        if sabotage() == "decision_par_redaction":
            msgs.append({"role": "user", "content": consigne(note_de_redaction(compteur))})
            return self._rediger(msgs, etat, trace, compteur, on_etape)
        if cherche:
            self._decider(msgs, etat, trace, compteur, on_etape)
        msgs.append({"role": "user", "content": consigne(NOTE_FIN)})
        role = "redaction_apres_relance" if uc["relances"] else "redaction"
        _, ecrit = self._appel_role(msgs, False, trace, role, self.effort_redaction)
        return ecrit if ecrit.strip() else self._relance_vide(msgs, trace)

    def _serie(self, m, texte: str, msgs: list[dict], etat: EtatConversation, trace: dict, compteur: dict,
               on_etape: Callable[[dict], None] | None) -> None:
        msgs.append({"role": "assistant", "content": texte, "tool_calls": m.tool_calls})
        self._lire_d_office(self._executer(m.tool_calls, msgs, etat, trace, compteur, on_etape), msgs, etat, trace)

    def _repasser(self, texte_plan: str, msgs: list[dict], etat: EtatConversation, trace: dict, compteur: dict,
                  on_etape: Callable[[dict], None] | None) -> bool:
        """Un plan sans recherche repasse une fois, avec le modèle du plan. La note ne reste pas dans les messages, ni le
        texte du plan s'il en a écrit un : la rédaction ne voit ni l'un ni l'autre. Rend : des recherches sont demandées."""
        uc = trace["un_coup"]
        avant = [{"role": "assistant", "content": texte_plan}] if texte_plan.strip() else []
        m, _ = self._appel_role([*msgs, *avant, {"role": "user", "content": NOTE_REPASSE}], True, trace, "plan_repasse",
                                self.effort_plan)
        noms = [tc.function.name for tc in m.tool_calls or []]
        uc["repasse"] = noms
        if noms:
            self._serie(m, "", msgs, etat, trace, compteur, on_etape)
        return demande_recherche(m)

    def _decider(self, msgs: list[dict], etat: EtatConversation, trace: dict, compteur: dict,
                 on_etape: Callable[[dict], None] | None) -> None:
        """La seconde série, décidée par le modèle du plan sur ce que la première a rendu. Sans demande, le texte de
        l'appel est ignoré. Plafond de recherches atteint : pas d'appel."""
        uc = trace["un_coup"]
        if compteur.get("recherches", 0) >= PLAFOND_OUTILS:
            uc["decision"] = "plafond"
            return
        m, _ = self._appel_role([*msgs, {"role": "user", "content": NOTE_DECISION}], True, trace, "decision",
                                self.effort_plan)
        if not m.tool_calls:
            uc["decision"] = "rien"
            return
        uc["decision"], uc["relances"] = "serie", 1
        uc["relance"] = [tc.function.name for tc in m.tool_calls]
        self._serie(m, "", msgs, etat, trace, compteur, on_etape)

    # ── un seul modèle, ou levier `decision_par_redaction` : la rédaction décide de la seconde série ──

    def _rediger(self, msgs: list[dict], etat: EtatConversation, trace: dict, compteur: dict,
                 on_etape: Callable[[dict], None] | None) -> str:
        uc = trace["un_coup"]
        permis = compteur.get("recherches", 0) < PLAFOND_OUTILS and uc["relances"] < RELANCES_MAX
        m, texte = self._appel_role(msgs, permis, trace, "redaction", self.effort_redaction)
        if m.tool_calls and permis:
            uc["relances"] += 1
            uc["relance"] = [tc.function.name for tc in m.tool_calls]
            msgs.append({"role": "assistant", "content": texte, "tool_calls": m.tool_calls})
            nouveaux = self._executer(m.tool_calls, msgs, etat, trace, compteur, on_etape)
            self._lire_d_office(nouveaux, msgs, etat, trace)
            msgs.append({"role": "user", "content": consigne(NOTE_FIN)})
            m, texte = self._appel_role(msgs, False, trace, "redaction_apres_relance", self.effort_redaction)
        return texte if texte.strip() else self._relance_vide(msgs, trace)

    def _relance_vide(self, msgs: list[dict], trace: dict) -> str:
        """Réponse vide sans outil : une relance sans outils, comme la boucle de la prod (`RELANCE_VIDE`)."""
        trace["relance_vide"] = True
        msgs.append({"role": "user", "content": RELANCE_VIDE})
        _, texte = self._appel_role(msgs, False, trace, "relance_vide", self.effort_redaction)
        return texte

    # ── le code exécute ──

    def _executer(self, tool_calls, msgs: list[dict], etat: EtatConversation, trace: dict, compteur: dict,
                  on_etape: Callable[[dict], None] | None) -> list[tuple[str, object]]:
        """Exécute les appels d'outils d'une réponse du modèle : même traitement, ligne pour ligne, que la boucle de la
        prod (`Pipeline._boucle`, corps de la boucle sur `m.tool_calls`), y compris le plafond de recherches et les
        appels gratuits. L'équivalence est testée (`tests/un_coup/test_pipeline_un_coup.py`). Rend (nom, résultat)."""
        rendus = []
        for tc in tool_calls:
            nom, brut = tc.function.name, tc.function.arguments
            if compteur.get("recherches", 0) >= PLAFOND_OUTILS:
                trace["plafond_atteint"] = True
                trace["outils"].append({"nom": nom, "arguments": brut, "execute": False, "erreur": "plafond"})
                msgs.append({"role": "tool", "name": nom, "tool_call_id": tc.id, "content": MESSAGE_PLAFOND})
                continue
            compteur["outils"] += 1
            try:
                args = json.loads(brut) if isinstance(brut, str) else (brut or {})
            except ValueError:
                args = {}
            n = compteur["outils"]
            etape = phrase_etape(nom, args, self.outils, trace["etapes"][-1] if trace["etapes"] else None)
            trace["etapes"].append(etape)
            if on_etape:
                on_etape({"moment": "debut", "n": n, "outil": nom, "texte": etape})
            t0 = time.time()
            if nom == "chercher_connaissance":
                res = self.outils.executer(nom, brut, etat, embed=self._embed)
                if not res.erreur:
                    etat.sections.update({i: self.outils.corpus.par_id[i] for i in res.meta.get("sections", [])})
            else:
                res = self.outils.executer(nom, brut, etat)
            noter_resultat(nom, res, etat, self.fil, self.metiers)
            gratuit = ((nom == "mettre_a_jour_profil" or bool(res.erreur))
                       and compteur.get("gratuits", 0) < GRATUITS_MAX and _sabotage() != "plafond_compte_tout")
            cle = "gratuits" if gratuit else "recherches"
            compteur[cle] = compteur.get(cle, 0) + 1
            if nom in IDS_CITES and not res.erreur:
                etat.profil.citer(res.ids)
            trace["outils"].append({"nom": nom, "arguments": args if args else brut, "execute": True,
                                    "ids_rendus": res.ids, "valeurs": res.valeurs, "meta": res.meta,
                                    "texte": res.texte,
                                    "erreur": res.erreur, "secondes": round(time.time() - t0, 3)})
            nb = trouve(nom, res)
            detail = {"n": n, "outil": nom, "texte": etape, "trouve": nb, "erreur": res.erreur,
                      "texte_fin": phrase_resultat(nom, res, nb)}
            trace.setdefault("etapes_detail", []).append(detail)
            if on_etape:
                on_etape({"moment": "fin", "n": n, "trouve": nb, "erreur": res.erreur, "texte": detail["texte_fin"]})
            msgs.append({"role": "tool", "name": nom, "tool_call_id": tc.id, "content": res.texte})
            rendus.append((nom, res))
        return rendus

    def _lire_d_office(self, rendus: list[tuple[str, object]], msgs: list[dict], etat: EtatConversation,
                       trace: dict) -> list[str]:
        """Lit les fiches des formations retrouvées par `trouver_formation` dans cette série, non encore lues, puis les
        donne au modèle comme une lecture qu'il aurait demandée (un appel `lire_fiche` et son résultat). Hors du
        plafond des recherches du modèle, comme la lecture d'office de la v2j (M5). Rend les ids lus."""
        ids = lecture_office(rendus, etat.ids_lus)
        if not ids or sabotage() == "lecture_office_absente":
            return []
        detail = bool(DETAIL_DEMANDE.search(" ".join(etat.messages_eleve)))
        lus, appels, resultats = [], [], []
        for k in range(0, len(ids), LECTURE_GROUPE_MAX):
            lot = ids[k:k + LECTURE_GROUPE_MAX]
            args = {"ids": lot, "detail": detail}
            t0 = time.time()
            res = self.outils.executer("lire_fiche", json.dumps(args), etat)
            noter_resultat("lire_fiche", res, etat, self.fil, self.metiers)
            trace["outils"].append({"nom": "lire_fiche", "arguments": args, "execute": True, "par_le_code": True,
                                    "ids_rendus": res.ids, "valeurs": res.valeurs, "meta": res.meta,
                                    "texte": res.texte, "erreur": res.erreur,
                                    "secondes": round(time.time() - t0, 3)})
            n = len(trace["un_coup"]["lectures_office"]) + len(appels) + 1
            ident = ID_LECTURE.format(n)
            appels.append({"id": ident, "type": "function",
                           "function": {"name": "lire_fiche", "arguments": json.dumps(args, ensure_ascii=False)}})
            resultats.append({"role": "tool", "name": "lire_fiche", "tool_call_id": ident, "content": res.texte})
            if not res.erreur:
                lus += lot
        msgs.append({"role": "assistant", "content": "", "tool_calls": appels})
        msgs += resultats
        trace["un_coup"]["lectures_office"].append({"ids": ids, "detail": detail, "lus": lus})
        return lus


def note_de_redaction(compteur: dict) -> str:
    """B383 : plafond de recherches atteint, la rédaction part sans outils, et sa consigne ne doit pas lui promettre le contraire.
    Mesure : V-INF-20.0 l4 du 02/11, le plan prend les 6 recherches, Large 4 appelle des outils non déclarés avec NOTE_REDACTION, puis
    recommence à la relance : réponse vide (`results/un_coup/2026-11-02_modeles/tours.jsonl`). Avec NOTE_FIN, Large 4 a écrit à la sonde du
    02/11 (`docs/un_coup/modeles/REGLE.md`, section 2 : texte rendu, 2 130 caractères) et sur ses 7 rédactions après relance du banc."""
    if compteur.get("recherches", 0) >= PLAFOND_OUTILS and sabotage() != "consigne_fausse_au_plafond":
        return NOTE_FIN
    return NOTE_REDACTION


def demande_recherche(m) -> bool:
    """Le modèle demande-t-il autre chose que l'enregistrement du profil ? Le critère de `recherches_modele` des lectures."""
    return any(tc.function.name != "mettre_a_jour_profil" for tc in m.tool_calls or [])


def consigne(note: str) -> str:
    """Une consigne de rédaction des bras A : la note, puis la phrase de l'identifiant (14017)."""
    return f"{note} {PHRASE_IDENTIFIANT}"


def lecture_office(rendus: list[tuple[str, object]], deja_lus: list[str]) -> list[str]:
    """Les fiches que le code lit d'office après une série de recherches (règle au-dessus de LECTURE_GROUPE_MAX), sans
    doublon, sans fiche déjà lue, au plus LECTURE_TOUR_MAX. Fonction pure, jouée telle quelle par le test d'accès
    (`docs/un_coup/acces/acces.py`)."""
    ids: list[str] = []
    for nom, res in rendus:
        if res.erreur:
            continue
        if nom == "trouver_formation":
            cands = (res.meta or {}).get("candidats") or []
            groupe = [c["id"] for c in cands if c["score"] == cands[0]["score"]] if cands else []
            choisis = groupe if len(groupe) <= LECTURE_GROUPE_MAX else []
        elif nom in ("chercher_formations", "chercher_masters"):
            choisis = list(res.ids) if len(res.ids) <= LISTE_COURTE_MAX else []
        else:
            continue
        ids += [i for i in choisis if i not in ids and i not in deja_lus]
    return ids[:LECTURE_TOUR_MAX]
