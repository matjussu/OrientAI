"""SOP Router — Sprint 10 chantier A.

Route une question user vers la SOP (Standard Operating Procedure) la plus
pertinente du corpus `data/sop_orientation/*.md`. Pattern **Option 3 hybride**
(validé sync architecture 2026-04-29) :

1. **Intent exact match déterministe** : si `profile_delta.intent` matche
   exactement le frontmatter `intent` d'une SOP → return cette SOP top-1.
2. **FAISS fallback sémantique** : sinon embed la question + retrieve top-1
   sur `sop.index` via similarity sémantique.
3. **Safety net threshold** : si la similarity top-1 est inférieure à un
   seuil (défaut 0.7), return None plutôt qu'une SOP non-pertinente.

La SOP retournée est ensuite injectée par le pipeline OrientIA en
**system prompt augmenté** (méthodologie de raisonnement, distinct du
few-shot Q&A Golden chantier D et du context block fiches factuel).

Spec ordre Jarvis : 2026-04-29-1146-claudette-orientia-sprint10-finalisation-rag-complet (chantier A-3).
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from src.rag.intent_taxonomy import find_by_canonical


_logger = logging.getLogger(__name__)


# Threshold safety net — si top-1 similarity < ce seuil, on retourne None
# (mieux pas de SOP qu'une SOP hors-sujet). À calibrer empiriquement Run F+G.
DEFAULT_SAFETY_THRESHOLD = 0.7


# ────────────────────────── Datatypes ──────────────────────────


@dataclass
class SopRecord:
    """Frontmatter + content d'une SOP du corpus.

    Attributes:
        id: identifiant slug du fichier (ex 'sop-l1-droit-rate').
        path: chemin absolu vers le fichier .md source.
        intent: canonical name dans intent_taxonomy. Null si SOP générique
            (utilisée uniquement via FAISS fallback).
        category: catégorie YAML (lyceen_post_bac / etudiant_reorientation /
            etc — cf intent_taxonomy.CATEGORIES).
        niveau_min, niveau_max: range Bac+N pour filtrer côté metadata si
            la question user a un niveau extrait. Null = pas de contrainte.
        secteur: liste secteurs canoniques applicables (cf metadata_filter).
            Vide = pas de contrainte.
        sources: liste de références bibliographiques (ONISEP, CIDJ, témoignages).
        content: corps Markdown brut (3 sections : Posture / Arbre IF/THEN / Pièges).
    """

    id: str
    path: Path
    intent: str | None
    category: str
    niveau_min: int | None = None
    niveau_max: int | None = None
    secteur: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    content: str = ""

    def to_system_prompt_block(self) -> str:
        """Render le SOP en bloc system prompt pour Mistral.

        Le bloc est destiné à être injecté en **system_aug** (méthodologie
        de raisonnement) — distinct du few-shot Q&A Golden et du context
        block fiches.
        """
        header = f"=== MÉTHODE DE RAISONNEMENT EXPERT (SOP {self.id}) ==="
        intent_label = (
            f"Intent ciblé : {self.intent}" if self.intent else "SOP générique"
        )
        body = self.content.strip()
        footer = "=== FIN MÉTHODE DE RAISONNEMENT ==="
        return f"{header}\n{intent_label}\nCatégorie : {self.category}\n\n{body}\n\n{footer}\n"


# ────────────────────────── Loader Markdown frontmatter ──────────────────────────


# Pattern frontmatter YAML simple (compatible parser textualize_formations)
_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.DOTALL)


def _parse_yaml_simple(yaml_text: str) -> dict[str, Any]:
    """Parser YAML naïf (suffisant pour frontmatter SOP fixe).

    Supporte :
    - `key: value` (string trim)
    - `key: null` → None
    - `key: 5` → int
    - `key: [a, b, c]` → list[str]
    - `key: "quoted string"` → strip quotes

    NE supporte PAS : nested objects, multi-line strings, etc.
    Pour les SOP avec frontmatter simple, c'est suffisant et évite la
    dépendance PyYAML.
    """
    result: dict[str, Any] = {}
    for line in yaml_text.splitlines():
        line = line.rstrip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            continue
        key, _, val = line.partition(":")
        key = key.strip()
        val = val.strip()
        # Strip quotes
        if (val.startswith('"') and val.endswith('"')) or (
            val.startswith("'") and val.endswith("'")
        ):
            val = val[1:-1]
        if val == "null" or val == "":
            result[key] = None
        elif val == "true":
            result[key] = True
        elif val == "false":
            result[key] = False
        elif re.match(r"^-?\d+$", val):
            result[key] = int(val)
        elif val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            if inner:
                items = [s.strip().strip('"').strip("'") for s in inner.split(",")]
                result[key] = [s for s in items if s]
            else:
                result[key] = []
        else:
            result[key] = val
    return result


def parse_sop_file(path: Path) -> SopRecord | None:
    """Parse un fichier SOP .md et retourne un SopRecord.

    Format attendu :
    ```
    ---
    id: sop-l1-droit-rate
    intent: reorientation_l1_droit
    category: etudiant_reorientation
    niveau_min: 2
    niveau_max: 5
    secteur: [droit, juridique]
    sources: ["ONISEP 2026", "CIDJ témoignages 2025"]
    ---

    ## Posture & Empathie
    ...

    ## Arbre IF/THEN
    ...

    ## Pièges à éviter
    ...
    ```

    Returns None si parsing échoue (frontmatter manquant ou mal formé).
    """
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8")
    m = _FRONTMATTER_RE.match(text)
    if not m:
        _logger.warning("SOP %s : frontmatter YAML manquant ou mal formé", path)
        return None
    front = _parse_yaml_simple(m.group(1))
    body = m.group(2).strip()

    sid = front.get("id") or path.stem
    intent = front.get("intent")
    category = front.get("category") or "unknown"

    # Validation taxonomie : si intent défini, doit exister
    if intent is not None and find_by_canonical(intent) is None:
        _logger.warning(
            "SOP %s : intent '%s' inconnu dans la taxonomie — SOP loaded "
            "mais ne sera pas accessible via intent exact match",
            path, intent,
        )

    return SopRecord(
        id=sid,
        path=path,
        intent=intent,
        category=category,
        niveau_min=front.get("niveau_min"),
        niveau_max=front.get("niveau_max"),
        secteur=front.get("secteur") or [],
        sources=front.get("sources") or [],
        content=body,
    )


def load_sop_corpus(corpus_dir: Path) -> list[SopRecord]:
    """Charge tous les `.md` valides du dossier `data/sop_orientation/`.

    Returns liste vide si dossier inexistant. Logs warning pour chaque
    fichier mal formé sans planter (SOP corpus = best effort).
    """
    if not corpus_dir.exists() or not corpus_dir.is_dir():
        _logger.warning("SOP corpus dir absent : %s", corpus_dir)
        return []
    records: list[SopRecord] = []
    for path in sorted(corpus_dir.glob("*.md")):
        rec = parse_sop_file(path)
        if rec:
            records.append(rec)
    _logger.info("SOP corpus loaded : %d records depuis %s", len(records), corpus_dir)
    return records


# ────────────────────────── Router Option 3 hybride ──────────────────────────


@dataclass
class RoutingDecision:
    """Décision de routing pour audit/observabilité.

    Attributes:
        sop: la SopRecord retournée (None si pas de match).
        method: 'intent_exact' | 'faiss_fallback' | 'safety_net_none'.
        score: similarity score (1.0 pour intent_exact match déterministe,
            float ∈ [0, 1] pour FAISS fallback).
        reason: phrase courte explicative pour audit.
    """

    sop: SopRecord | None
    method: str
    score: float
    reason: str


def route_sop(
    profile_delta: dict[str, Any],
    question: str,
    sop_records: list[SopRecord],
    sop_index=None,  # type: faiss.Index | None
    embed_fn=None,  # callable: (str) -> np.ndarray
    safety_threshold: float = DEFAULT_SAFETY_THRESHOLD,
) -> RoutingDecision:
    """Route une question user vers la SOP la plus pertinente — Option 3 hybride.

    Args:
        profile_delta: output AnalystAgent (dict avec clé 'intent' optionnelle).
        question: la question user (utilisée pour FAISS fallback).
        sop_records: corpus chargé (ordonné — l'idx i correspond à
            l'embedding i dans sop_index).
        sop_index: FAISS index optionnel (None → fallback désactivé).
        embed_fn: fonction d'embedding (None → fallback désactivé).
        safety_threshold: seuil safety net (défaut 0.7). En-dessous, return None.

    Returns:
        RoutingDecision avec sop=None si aucun match.

    Stratégie :
    1. Intent exact match déterministe — si `profile_delta.intent` ∈ taxonomie
       ET correspond à une SOP du corpus → return immediate (score=1.0).
    2. FAISS fallback — embed question, top-1 cosine sim sur sop.index.
       Si score >= safety_threshold → return SOP top-1.
    3. Safety net — sinon return None (pas de SOP plutôt que SOP hors-sujet).
    """
    if not sop_records:
        return RoutingDecision(sop=None, method="empty_corpus", score=0.0,
                               reason="No SOP records loaded")

    # ─── Stage 1 : intent exact match déterministe ───
    profile_intent = profile_delta.get("intent")
    if profile_intent:
        for sop in sop_records:
            if sop.intent == profile_intent:
                return RoutingDecision(
                    sop=sop, method="intent_exact", score=1.0,
                    reason=f"Intent match exact : '{profile_intent}'",
                )

    # ─── Stage 2 : FAISS fallback sémantique ───
    if sop_index is None or embed_fn is None:
        return RoutingDecision(
            sop=None, method="no_fallback_available", score=0.0,
            reason="Pas d'intent match + sop_index/embed_fn absents → pas de fallback",
        )

    if not question:
        return RoutingDecision(
            sop=None, method="no_question_for_fallback", score=0.0,
            reason="Pas d'intent match + question vide → pas de fallback FAISS",
        )

    try:
        q_emb = embed_fn(question)
        q_arr = np.array([q_emb], dtype="float32")
        distances, indices = sop_index.search(q_arr, 1)
    except Exception as e:
        _logger.warning("SOP FAISS fallback erreur : %s", e)
        return RoutingDecision(
            sop=None, method="faiss_error", score=0.0,
            reason=f"FAISS search erreur : {type(e).__name__}",
        )

    if indices.size == 0 or indices[0][0] < 0:
        return RoutingDecision(
            sop=None, method="faiss_empty", score=0.0,
            reason="FAISS search retourne pas de résultat",
        )

    top_idx = int(indices[0][0])
    if top_idx >= len(sop_records):
        _logger.warning("SOP FAISS idx %d > len records %d", top_idx, len(sop_records))
        return RoutingDecision(
            sop=None, method="faiss_idx_oob", score=0.0,
            reason="FAISS idx hors range vs records",
        )

    # Convertir distance L2 en pseudo-similarity ∈ [0, 1]
    # FAISS Flat L2 retourne ||q-v||² ; pour Mistral-embed normalisé,
    # similarity ≈ 1 / (1 + dist). Calibration empirique seuil 0.7 = sim
    # raisonnable, à ajuster Run F+G.
    distance = float(distances[0][0])
    score = 1.0 / (1.0 + distance)

    # ─── Stage 3 : safety net threshold ───
    if score < safety_threshold:
        return RoutingDecision(
            sop=None, method="safety_net_none", score=score,
            reason=f"FAISS top-1 score {score:.3f} < threshold {safety_threshold} → no SOP rather than off-topic",
        )

    return RoutingDecision(
        sop=sop_records[top_idx], method="faiss_fallback", score=score,
        reason=f"FAISS top-1 sim {score:.3f} ≥ threshold {safety_threshold}",
    )
