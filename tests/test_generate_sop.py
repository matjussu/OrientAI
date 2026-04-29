"""Tests Sprint 10 chantier A Phase 3 prep — scripts/generate_sop.py.

Couvre :
- build_sop_prompt : présence règles strictes (250-280 mots, 3 sections, IF/THEN, sources réelles)
- validate_sop_output : 5 cas (valid / hors range / sections manquantes / IF/THEN absent / intent mismatch)
- _fake_sop_response_for_debug : output compliant validate_sop_output
- select_intents_to_generate : --filter-intent + --all + checkpointing
- is_rate_limit_error : patterns 429
- generate_one_sop : workflow complet en mode dry-run
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import generate_sop as gs  # noqa: E402

from src.rag.intent_taxonomy import find_by_canonical


# ─────────────────── build_sop_prompt ───────────────────


class TestBuildSopPrompt:
    def test_prompt_contains_intent_info(self):
        intent = find_by_canonical("reorientation_l1_droit")
        prompt = gs.build_sop_prompt(intent)
        assert intent.canonical in prompt
        assert intent.category in prompt
        assert intent.description in prompt
        # Au moins 1 keyword cité
        assert any(kw in prompt for kw in intent.keywords)

    def test_prompt_imposes_format_strict(self):
        intent = find_by_canonical("choix_post_bac_scientifique")
        prompt = gs.build_sop_prompt(intent)
        # Frontmatter YAML 7 champs mentionné
        assert "Frontmatter YAML" in prompt
        assert "id:" in prompt
        assert "intent:" in prompt
        assert "category:" in prompt
        assert "niveau_min" in prompt
        assert "niveau_max" in prompt
        assert "secteur:" in prompt
        assert "sources:" in prompt

    def test_prompt_imposes_3_sections(self):
        intent = find_by_canonical("choix_post_bac_scientifique")
        prompt = gs.build_sop_prompt(intent)
        assert "Posture & Empathie" in prompt
        assert "Arbre IF/THEN" in prompt
        assert "Pièges à éviter" in prompt

    def test_prompt_imposes_word_count_range(self):
        intent = find_by_canonical("choix_post_bac_scientifique")
        prompt = gs.build_sop_prompt(intent)
        assert "250-280 mots" in prompt or "250-280" in prompt

    def test_prompt_imposes_anti_hallucination(self):
        intent = find_by_canonical("choix_post_bac_scientifique")
        prompt = gs.build_sop_prompt(intent)
        # Anti-hallu chiffrée présente
        assert "JAMAIS" in prompt
        assert "non sourcés" in prompt or "non sourcé" in prompt

    def test_prompt_lists_authorized_sources(self):
        intent = find_by_canonical("choix_post_bac_scientifique")
        prompt = gs.build_sop_prompt(intent)
        # Au moins 3 sources réelles citées
        sources = ["ONISEP", "CIDJ", "France Compétences", "France Travail"]
        assert sum(s in prompt for s in sources) >= 3

    def test_prompt_imposes_if_then_pattern(self):
        intent = find_by_canonical("choix_post_bac_scientifique")
        prompt = gs.build_sop_prompt(intent)
        assert "**IF**" in prompt
        assert "- THEN" in prompt

    def test_id_format_in_prompt(self):
        intent = find_by_canonical("reorientation_l1_droit")
        prompt = gs.build_sop_prompt(intent)
        # id: sop-reorientation-l1-droit (underscore → tiret)
        assert "sop-reorientation-l1-droit" in prompt


# ─────────────────── validate_sop_output ───────────────────


class TestValidateSopOutput:
    @pytest.fixture
    def intent(self):
        return find_by_canonical("reorientation_l1_droit")

    def _make_valid_text(self, intent, body_words=260):
        """Génère un text valide avec body de N mots."""
        # Build body avec 3 sections + word count contrôlé
        words_per_section = body_words // 3
        word = "test"

        body = f"""## Posture & Empathie

{(word + " ") * words_per_section}.

## Arbre IF/THEN

**IF** condition 1 :
- THEN action 1

**IF** condition 2 :
- THEN {(word + " ") * words_per_section}.

## Pièges à éviter

- **Piège 1** : {(word + " ") * words_per_section}."""
        return f"""---
id: sop-reorientation-l1-droit
intent: reorientation_l1_droit
category: etudiant_reorientation
niveau_min: 2
niveau_max: 5
secteur: [droit]
sources: ["ONISEP 2026"]
---

{body}"""

    def test_valid_minimal(self, intent):
        text = self._make_valid_text(intent, body_words=260)
        result = gs.validate_sop_output(text, intent)
        assert result.valid is True
        assert 230 <= result.body_word_count <= 320
        assert result.has_frontmatter
        assert result.has_3_sections
        assert result.has_if_then_pattern
        assert result.intent_matches
        assert result.errors == []

    def test_no_frontmatter_invalid(self, intent):
        text = "## Body sans frontmatter\nblah"
        result = gs.validate_sop_output(text, intent)
        assert result.valid is False
        assert result.has_frontmatter is False
        assert any("Frontmatter" in e for e in result.errors)

    def test_body_too_short_invalid(self, intent):
        text = self._make_valid_text(intent, body_words=100)  # very short
        result = gs.validate_sop_output(text, intent)
        assert result.valid is False
        # Le body words count peut quand même valider 3 sections + IF/THEN
        assert any("hors range" in e for e in result.errors) or result.body_word_count < 230

    def test_missing_pieges_section_invalid(self, intent):
        text = """---
id: sop-x
intent: reorientation_l1_droit
category: etudiant_reorientation
niveau_min: 2
niveau_max: 5
secteur: [droit]
sources: []
---

## Posture & Empathie

Posture text only.

## Arbre IF/THEN

**IF** cond :
- THEN action

(no third section here)
""" + ("padding " * 200)
        result = gs.validate_sop_output(text, intent)
        assert result.valid is False
        # Le mot 'Pièges' OU 'à éviter' est absent → has_pieges_section=False
        # → erreur "Sections manquantes" doit mentionner Pièges
        assert any("Pièges" in e for e in result.errors)

    def test_intent_mismatch_invalid(self, intent):
        text = """---
id: sop-x
intent: wrong_intent_canonical
category: etudiant_reorientation
niveau_min: 2
niveau_max: 5
secteur: []
sources: []
---

## Posture & Empathie
text """ + ("word " * 100) + """

## Arbre IF/THEN

**IF** cond :
- THEN action

## Pièges à éviter

- **Piège 1** : exemple """ + ("word " * 100)
        result = gs.validate_sop_output(text, intent)
        assert result.valid is False
        assert result.intent_matches is False

    def test_no_if_then_invalid(self, intent):
        text = """---
id: sop-x
intent: reorientation_l1_droit
category: etudiant_reorientation
niveau_min: 2
niveau_max: 5
secteur: []
sources: []
---

## Posture & Empathie

Posture text """ + ("word " * 100) + """

## Arbre IF/THEN

Sans pattern IF THEN bullet """ + ("word " * 50) + """

## Pièges à éviter

- **Piège 1** : """ + ("word " * 100)
        result = gs.validate_sop_output(text, intent)
        assert result.valid is False
        assert result.has_if_then_pattern is False


# ─────────────────── _fake_sop_response_for_debug ───────────────────


class TestFakeSopResponse:
    def test_fake_response_is_valid(self):
        """Le fake response doit passer la validation (smoke test du parser)."""
        intent = find_by_canonical("reorientation_l1_droit")
        text = gs._fake_sop_response_for_debug(intent)
        result = gs.validate_sop_output(text, intent)
        if not result.valid:
            print(f"DEBUG fake response not valid: {result.errors}")
            print(f"DEBUG body word count: {result.body_word_count}")
        assert result.valid is True, f"Fake response invalide : {result.errors}"

    def test_fake_response_includes_intent(self):
        intent = find_by_canonical("choix_post_bac_scientifique")
        text = gs._fake_sop_response_for_debug(intent)
        assert intent.canonical in text
        assert intent.category in text


# ─────────────────── is_rate_limit_error ───────────────────


class TestIsRateLimitError:
    @pytest.mark.parametrize(
        "stderr,stdout,expected",
        [
            ("rate limit exceeded", "", True),
            ("", "429 Too Many Requests", True),
            ("usage limit reached", "", True),
            ("out of usage", "", True),
            ("quota exceeded", "", True),
            ("normal output", "", False),
            ("", "", False),
        ],
    )
    def test_patterns(self, stderr, stdout, expected):
        assert gs.is_rate_limit_error(stderr, stdout) is expected


# ─────────────────── select_intents_to_generate ───────────────────


class TestSelectIntents:
    def test_filter_intent_returns_one(self, tmp_path):
        cfg = gs.GenerateConfig(output_dir=tmp_path, filter_intent="reorientation_l1_droit")
        intents = gs.select_intents_to_generate(cfg)
        assert len(intents) == 1
        assert intents[0].canonical == "reorientation_l1_droit"

    def test_filter_unknown_returns_empty(self, tmp_path):
        cfg = gs.GenerateConfig(output_dir=tmp_path, filter_intent="xyz_unknown")
        intents = gs.select_intents_to_generate(cfg)
        assert intents == []

    def test_all_returns_35_when_dir_empty(self, tmp_path):
        cfg = gs.GenerateConfig(output_dir=tmp_path)
        intents = gs.select_intents_to_generate(cfg)
        assert len(intents) == 35

    def test_all_skips_existing_sop(self, tmp_path):
        """Checkpointing : si sop-{intent}.md existe déjà → skip."""
        # Pre-create un fichier pour 1 intent
        (tmp_path / "sop-reorientation-l1-droit.md").write_text("existing", encoding="utf-8")
        cfg = gs.GenerateConfig(output_dir=tmp_path)
        intents = gs.select_intents_to_generate(cfg)
        assert len(intents) == 34  # 35 - 1
        assert "reorientation_l1_droit" not in [i.canonical for i in intents]


# ─────────────────── generate_one_sop end-to-end (dry-run) ───────────────────


class TestGenerateOneSopDryRun:
    def test_dry_run_writes_valid_file(self, tmp_path):
        intent = find_by_canonical("choix_post_bac_scientifique")
        cfg = gs.GenerateConfig(
            output_dir=tmp_path,
            dry_run_no_subprocess=True,
        )
        log = gs.generate_one_sop(intent, cfg)

        assert log["status"] == "ok"
        assert log["validation"]["valid"] is True
        out_path = tmp_path / "sop-choix-post-bac-scientifique.md"
        assert out_path.exists()

        # Re-validate file content
        text = out_path.read_text(encoding="utf-8")
        result = gs.validate_sop_output(text, intent)
        assert result.valid is True

    def test_dry_run_log_contains_validation_info(self, tmp_path):
        intent = find_by_canonical("choix_post_bac_scientifique")
        cfg = gs.GenerateConfig(output_dir=tmp_path, dry_run_no_subprocess=True)
        log = gs.generate_one_sop(intent, cfg)

        assert "validation" in log
        assert "body_word_count" in log["validation"]
        assert log["validation"]["valid"] is True
        assert "intent" in log
        assert log["intent"] == intent.canonical
