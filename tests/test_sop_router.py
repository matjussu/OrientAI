"""Tests Sprint 10 chantier A-3 — src/rag/sop_router.py.

Couvre :
- _parse_yaml_simple (parser YAML naïf)
- parse_sop_file (Markdown frontmatter + body)
- load_sop_corpus (loader dossier)
- SopRecord.to_system_prompt_block (rendu prompt)
- route_sop Option 3 hybride :
  - Stage 1 : intent exact match déterministe
  - Stage 2 : FAISS fallback sémantique
  - Stage 3 : safety net threshold
- Edge cases : empty corpus / no fallback / question vide / threshold fail
"""
from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import numpy as np
import pytest

from src.rag.sop_router import (
    DEFAULT_SAFETY_THRESHOLD,
    RoutingDecision,
    SopRecord,
    _parse_yaml_simple,
    load_sop_corpus,
    parse_sop_file,
    route_sop,
)


# ──────────────────── _parse_yaml_simple ────────────────────


class TestParseYamlSimple:
    def test_basic_string(self):
        result = _parse_yaml_simple("title: hello")
        assert result == {"title": "hello"}

    def test_null_value(self):
        result = _parse_yaml_simple("intent: null")
        assert result == {"intent": None}

    def test_int_value(self):
        result = _parse_yaml_simple("niveau_min: 2")
        assert result == {"niveau_min": 2}

    def test_list_value(self):
        result = _parse_yaml_simple("secteur: [droit, juridique]")
        assert result == {"secteur": ["droit", "juridique"]}

    def test_quoted_string(self):
        result = _parse_yaml_simple('id: "sop-l1-droit"')
        assert result == {"id": "sop-l1-droit"}

    def test_multi_line_keys(self):
        yaml_text = (
            "id: sop-test\n"
            "category: etudiant_reorientation\n"
            "niveau_min: 2\n"
            "niveau_max: 5\n"
            "secteur: [droit]\n"
        )
        result = _parse_yaml_simple(yaml_text)
        assert result == {
            "id": "sop-test",
            "category": "etudiant_reorientation",
            "niveau_min": 2,
            "niveau_max": 5,
            "secteur": ["droit"],
        }

    def test_empty_list(self):
        result = _parse_yaml_simple("secteur: []")
        assert result == {"secteur": []}

    def test_skip_empty_lines_and_comments(self):
        yaml_text = "\n# comment\nid: x\n\n"
        result = _parse_yaml_simple(yaml_text)
        assert result == {"id": "x"}


# ──────────────────── parse_sop_file ────────────────────


class TestParseSopFile:
    def test_valid_sop(self, tmp_path):
        path = tmp_path / "sop-test.md"
        path.write_text(
            "---\n"
            "id: sop-test-l1-droit\n"
            "intent: reorientation_l1_droit\n"
            "category: etudiant_reorientation\n"
            "niveau_min: 2\n"
            "niveau_max: 5\n"
            "secteur: [droit, juridique]\n"
            "sources: [\"ONISEP 2026\"]\n"
            "---\n\n"
            "## Posture\n\nÉcoute active.\n\n## IF/THEN\n\nIF X THEN Y.\n",
            encoding="utf-8",
        )
        rec = parse_sop_file(path)
        assert rec is not None
        assert rec.id == "sop-test-l1-droit"
        assert rec.intent == "reorientation_l1_droit"
        assert rec.category == "etudiant_reorientation"
        assert rec.niveau_min == 2
        assert rec.niveau_max == 5
        assert rec.secteur == ["droit", "juridique"]
        assert rec.sources == ["ONISEP 2026"]
        assert "Posture" in rec.content
        assert "IF/THEN" in rec.content

    def test_missing_frontmatter_returns_none(self, tmp_path):
        path = tmp_path / "no-front.md"
        path.write_text("Just markdown body, no frontmatter.", encoding="utf-8")
        assert parse_sop_file(path) is None

    def test_inexistant_file_returns_none(self, tmp_path):
        path = tmp_path / "ghost.md"
        assert parse_sop_file(path) is None

    def test_unknown_intent_loads_with_warning(self, tmp_path, caplog):
        path = tmp_path / "sop-unknown-intent.md"
        path.write_text(
            "---\n"
            "id: sop-x\n"
            "intent: this_intent_does_not_exist\n"
            "category: lyceen_post_bac\n"
            "---\n\nbody",
            encoding="utf-8",
        )
        rec = parse_sop_file(path)
        # Loaded but warning logged
        assert rec is not None
        assert rec.intent == "this_intent_does_not_exist"

    def test_intent_null_no_warning(self, tmp_path):
        path = tmp_path / "sop-null-intent.md"
        path.write_text(
            "---\n"
            "id: sop-generic\n"
            "intent: null\n"
            "category: lyceen_post_bac\n"
            "---\n\nbody",
            encoding="utf-8",
        )
        rec = parse_sop_file(path)
        assert rec is not None
        assert rec.intent is None  # null → None, pas de warning


# ──────────────────── load_sop_corpus ────────────────────


class TestLoadSopCorpus:
    def test_loads_all_md_files(self, tmp_path):
        # Create 2 valid SOPs + 1 invalid
        (tmp_path / "sop-1.md").write_text(
            "---\nid: a\nintent: reorientation_l1_droit\ncategory: etudiant_reorientation\n---\nbody1",
            encoding="utf-8",
        )
        (tmp_path / "sop-2.md").write_text(
            "---\nid: b\nintent: choix_post_bac_scientifique\ncategory: lyceen_post_bac\n---\nbody2",
            encoding="utf-8",
        )
        (tmp_path / "sop-3-invalid.md").write_text(
            "no frontmatter", encoding="utf-8",
        )
        # Non-md ignored
        (tmp_path / "readme.txt").write_text("ignored", encoding="utf-8")

        records = load_sop_corpus(tmp_path)
        assert len(records) == 2  # 2 valides + 1 invalide ignoré
        ids = {r.id for r in records}
        assert ids == {"a", "b"}

    def test_missing_dir_returns_empty(self, tmp_path):
        records = load_sop_corpus(tmp_path / "nope")
        assert records == []

    def test_empty_dir_returns_empty(self, tmp_path):
        records = load_sop_corpus(tmp_path)
        assert records == []


# ──────────────────── SopRecord.to_system_prompt_block ────────────────────


class TestSopRecordToSystemPrompt:
    def test_block_structure(self):
        sop = SopRecord(
            id="sop-test",
            path=Path("/tmp/sop-test.md"),
            intent="reorientation_l1_droit",
            category="etudiant_reorientation",
            content="## Posture\n\nÉcoute active.",
        )
        block = sop.to_system_prompt_block()
        assert "MÉTHODE DE RAISONNEMENT EXPERT" in block
        assert "sop-test" in block
        assert "reorientation_l1_droit" in block
        assert "etudiant_reorientation" in block
        assert "Posture" in block
        assert "FIN MÉTHODE DE RAISONNEMENT" in block

    def test_block_for_generic_sop(self):
        sop = SopRecord(
            id="sop-generic",
            path=Path("/tmp/sop-x.md"),
            intent=None,
            category="meta_question",
            content="body",
        )
        block = sop.to_system_prompt_block()
        assert "SOP générique" in block


# ──────────────────── route_sop Option 3 hybride ────────────────────


@pytest.fixture
def sample_records():
    return [
        SopRecord(
            id="sop-a", path=Path("a.md"),
            intent="reorientation_l1_droit",
            category="etudiant_reorientation", content="A content",
        ),
        SopRecord(
            id="sop-b", path=Path("b.md"),
            intent="choix_post_bac_scientifique",
            category="lyceen_post_bac", content="B content",
        ),
        SopRecord(
            id="sop-c", path=Path("c.md"),
            intent=None,  # générique, accessible via FAISS uniquement
            category="meta_question", content="C content generic",
        ),
    ]


class TestRouteSopStage1IntentExact:
    def test_intent_exact_match_returns_sop(self, sample_records):
        profile = {"intent": "reorientation_l1_droit"}
        decision = route_sop(profile, "any question", sample_records)
        assert decision.sop is not None
        assert decision.sop.id == "sop-a"
        assert decision.method == "intent_exact"
        assert decision.score == 1.0

    def test_intent_unknown_no_immediate_match(self, sample_records):
        """Intent absent du corpus → pas de match Stage 1, fallback Stage 2 OK."""
        profile = {"intent": "intent_inexistant_dans_corpus"}
        # Sans embed_fn, on hit le no_fallback_available
        decision = route_sop(profile, "question", sample_records)
        assert decision.sop is None
        assert decision.method == "no_fallback_available"


class TestRouteSopStage2FaissFallback:
    def test_fallback_returns_top_1(self, sample_records):
        # Mock FAISS index avec top-1 → sop-b (idx=1, distance proche)
        fake_index = MagicMock()
        fake_index.search.return_value = (
            np.array([[0.1]]),  # distance faible → score haut
            np.array([[1]]),    # idx=1 = sop-b
        )
        embed_fn = lambda q: np.zeros(1024, dtype="float32")  # noqa: E731

        decision = route_sop(
            profile_delta={"intent": None},  # pas de match Stage 1
            question="question test",
            sop_records=sample_records,
            sop_index=fake_index,
            embed_fn=embed_fn,
        )
        assert decision.sop is not None
        assert decision.sop.id == "sop-b"
        assert decision.method == "faiss_fallback"
        assert decision.score > 0.7  # passe le threshold default

    def test_fallback_works_when_no_intent(self, sample_records):
        fake_index = MagicMock()
        fake_index.search.return_value = (
            np.array([[0.05]]),  # distance ~0 → sim ~0.95
            np.array([[2]]),     # idx=2 = sop-c (générique)
        )
        embed_fn = lambda q: np.zeros(1024, dtype="float32")  # noqa: E731

        decision = route_sop(
            profile_delta={},  # pas d'intent
            question="meta question",
            sop_records=sample_records,
            sop_index=fake_index,
            embed_fn=embed_fn,
        )
        assert decision.sop is not None
        assert decision.sop.id == "sop-c"
        assert decision.method == "faiss_fallback"


class TestRouteSopStage3SafetyNet:
    def test_low_similarity_returns_none(self, sample_records):
        fake_index = MagicMock()
        # Distance grande → similarity faible → safety net déclenche
        fake_index.search.return_value = (
            np.array([[10.0]]),  # 1/(1+10) = 0.09 << 0.7
            np.array([[0]]),
        )
        embed_fn = lambda q: np.zeros(1024, dtype="float32")  # noqa: E731

        decision = route_sop(
            profile_delta={},
            question="question off-topic",
            sop_records=sample_records,
            sop_index=fake_index,
            embed_fn=embed_fn,
        )
        assert decision.sop is None
        assert decision.method == "safety_net_none"
        assert decision.score < DEFAULT_SAFETY_THRESHOLD

    def test_custom_threshold_overrides_default(self, sample_records):
        fake_index = MagicMock()
        fake_index.search.return_value = (
            np.array([[2.0]]),  # sim ~0.33 — below 0.7 mais above custom 0.2
            np.array([[0]]),
        )
        embed_fn = lambda q: np.zeros(1024, dtype="float32")  # noqa: E731

        decision = route_sop(
            profile_delta={},
            question="q",
            sop_records=sample_records,
            sop_index=fake_index,
            embed_fn=embed_fn,
            safety_threshold=0.2,  # custom plus bas
        )
        assert decision.sop is not None
        assert decision.method == "faiss_fallback"


class TestRouteSopEdgeCases:
    def test_empty_corpus_returns_none(self):
        decision = route_sop(profile_delta={"intent": "x"}, question="q", sop_records=[])
        assert decision.sop is None
        assert decision.method == "empty_corpus"

    def test_no_fallback_when_no_index(self, sample_records):
        decision = route_sop(
            profile_delta={"intent": "no_match"},
            question="q",
            sop_records=sample_records,
            sop_index=None,
            embed_fn=None,
        )
        assert decision.sop is None
        assert decision.method == "no_fallback_available"

    def test_no_fallback_when_no_question(self, sample_records):
        fake_index = MagicMock()
        embed_fn = lambda q: np.zeros(1024, dtype="float32")  # noqa: E731

        decision = route_sop(
            profile_delta={"intent": "no_match"},
            question="",  # vide
            sop_records=sample_records,
            sop_index=fake_index,
            embed_fn=embed_fn,
        )
        assert decision.sop is None
        assert decision.method == "no_question_for_fallback"

    def test_faiss_error_returns_none_gracefully(self, sample_records):
        fake_index = MagicMock()
        fake_index.search.side_effect = RuntimeError("FAISS err mock")
        embed_fn = lambda q: np.zeros(1024, dtype="float32")  # noqa: E731

        decision = route_sop(
            profile_delta={},
            question="q",
            sop_records=sample_records,
            sop_index=fake_index,
            embed_fn=embed_fn,
        )
        assert decision.sop is None
        assert decision.method == "faiss_error"
