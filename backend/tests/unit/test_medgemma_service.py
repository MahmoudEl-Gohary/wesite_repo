"""
Unit Tests — app/services/medgemma.py
Tests: Real MedGemma model inference
"""

import pytest
import base64
from app.services.medgemma import medgemma_service

# Minimal valid 1x1 PNG — enough for the model to accept as input
TINY_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


# ── Report Generation ─────────────────────────────────────────────────────────

class TestRealGenerateReport:

    @pytest.mark.asyncio
    async def test_returns_a_string(self):
        result = await medgemma_service.generate_report(TINY_PNG)
        assert isinstance(result, str)

    @pytest.mark.asyncio
    async def test_response_is_not_empty(self):
        result = await medgemma_service.generate_report(TINY_PNG)
        assert len(result) > 50

    @pytest.mark.asyncio
    async def test_response_contains_medical_language(self):
        result      = await medgemma_service.generate_report(TINY_PNG)
        result_lower = result.lower()
        medical_terms = [
            "findings", "impression", "normal", "image",
            "analysis", "radiolog", "examination", "tissue",
        ]
        assert any(term in result_lower for term in medical_terms), (
            f"No medical terms found in response. Got:\n{result[:300]}"
        )

    @pytest.mark.asyncio
    async def test_does_not_return_mock_report(self):
        """Verify USE_MOCK_MODEL=False is active — not returning the hardcoded mock."""
        result = await medgemma_service.generate_report(TINY_PNG)
        assert "Radiographic imaging analysis" not in result  # mock report phrase
        assert "MOCK" not in result.upper()

    @pytest.mark.asyncio
    async def test_second_call_returns_string(self):
        """Model stays loaded and handles repeated calls."""
        result1 = await medgemma_service.generate_report(TINY_PNG)
        result2 = await medgemma_service.generate_report(TINY_PNG)
        assert isinstance(result1, str)
        assert isinstance(result2, str)


# ── Q&A ───────────────────────────────────────────────────────────────────────

class TestRealAnswerQuestion:

    @pytest.mark.asyncio
    async def test_returns_a_string(self):
        result = await medgemma_service.answer_question(TINY_PNG, "What do you see?")
        assert isinstance(result, str)

    @pytest.mark.asyncio
    async def test_response_is_not_empty(self):
        result = await medgemma_service.answer_question(TINY_PNG, "Describe the image.")
        assert len(result) > 20

    @pytest.mark.asyncio
    async def test_fracture_question(self):
        result = await medgemma_service.answer_question(TINY_PNG, "Is there a fracture?")
        assert isinstance(result, str) and len(result) > 0

    @pytest.mark.asyncio
    async def test_bone_density_question(self):
        result = await medgemma_service.answer_question(TINY_PNG, "What is the bone density?")
        assert isinstance(result, str) and len(result) > 0

    @pytest.mark.asyncio
    async def test_soft_tissue_question(self):
        result = await medgemma_service.answer_question(TINY_PNG, "Describe the soft tissue findings.")
        assert isinstance(result, str) and len(result) > 0

    @pytest.mark.asyncio
    async def test_empty_question_does_not_crash(self):
        """Model should handle empty question without raising."""
        result = await medgemma_service.answer_question(TINY_PNG, "")
        assert isinstance(result, str)

    @pytest.mark.asyncio
    async def test_long_question_handled(self):
        long_question = "Please provide a detailed analysis of all visible structures " \
                        "in this image including bone density, soft tissue, any abnormalities, " \
                        "and your overall clinical impression."
        result = await medgemma_service.answer_question(TINY_PNG, long_question)
        assert isinstance(result, str) and len(result) > 0

    @pytest.mark.asyncio
    async def test_different_questions_give_different_answers(self):
        """The model should give contextually relevant answers, not the same response."""
        r1 = await medgemma_service.answer_question(TINY_PNG, "Is there a fracture?")
        r2 = await medgemma_service.answer_question(TINY_PNG, "Describe the soft tissue.")
        assert r1 != r2

    @pytest.mark.asyncio
    async def test_does_not_return_mock_response(self):
        """Verify we are not getting the hardcoded mock Q&A responses."""
        mock_responses = [
            "Based on my analysis the structures appear within normal anatomical limits.",
            "The image demonstrates normal anatomical relationships.",
            "Upon careful examination, the visualized anatomy shows no evidence",
            "The radiographic findings are largely unremarkable.",
        ]
        result = await medgemma_service.answer_question(TINY_PNG, "What do you see?")
        assert result not in mock_responses