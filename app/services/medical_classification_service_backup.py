from __future__ import annotations

from typing import ClassVar

from app.schemas.medical_classification import (
    MedicalClassificationRequest,
    MedicalClassificationResponse,
)


class MedicalClassificationService:
    _category_terms: ClassVar[dict[str, list[str]]] = {
        "symptoms": [
            "pain",
            "fever",
            "cough",
            "nausea",
            "dizzy",
            "headache",
            "fatigue",
            "symptom",
            "breathing",
        ],
        "medication": [
            "medicine",
            "medication",
            "tablet",
            "capsule",
            "dose",
            "prescription",
            "drug",
            "refill",
        ],
        "appointment": [
            "appointment",
            "schedule",
            "reschedule",
            "visit",
            "doctor",
            "clinic",
            "consultation",
        ],
        "test_result": [
            "result",
            "laboratory",
            "lab",
            "scan",
            "x-ray",
            "mri",
            "blood test",
            "report",
        ],
    }

    def classify(
        self,
        request: MedicalClassificationRequest,
    ) -> MedicalClassificationResponse:
        normalized_text = request.text.lower()

        category_matches = {
            category: [
                term
                for term in terms
                if term in normalized_text
            ]
            for category, terms in self._category_terms.items()
        }

        selected_category = max(
            category_matches,
            key=lambda category: len(category_matches[category]),
        )

        matched_terms = category_matches[selected_category]

        if not matched_terms:
            selected_category = "general"
            confidence = 0.40
            explanation = (
                "No strong keyword pattern matched the configured healthcare "
                "categories, so the text was assigned to the general category."
            )
        else:
            confidence = min(
                0.55 + (0.10 * len(matched_terms)),
                0.95,
            )
            explanation = (
                f"The text was classified as '{selected_category}' because "
                f"it matched these terms: {', '.join(matched_terms)}."
            )

        return MedicalClassificationResponse(
            category=selected_category,
            confidence=round(confidence, 2),
            matched_terms=matched_terms,
            provider="local-baseline",
            model_name="mediassist-keyword-classifier-v1",
            explanation=explanation,
        )


medical_classification_service = MedicalClassificationService()
