from __future__ import annotations

import re

from app.schemas.prescription import (
    PrescriptionExplanationRequest,
    PrescriptionExplanationResponse,
)

DISCLAIMER = (
    "This explanation is for educational purposes only. Follow the exact "
    "instructions provided by the prescribing clinician or pharmacist."
)


class PrescriptionExplanationService:
    def explain(
        self,
        request: PrescriptionExplanationRequest,
    ) -> PrescriptionExplanationResponse:
        medication_name = request.medication_name.strip()
        instructions = self._normalize_text(request.instructions)

        explanation = (
            f"The prescription is for {medication_name}. "
            f"The recorded directions are: {instructions}"
        )

        if request.additional_notes:
            notes = self._normalize_text(request.additional_notes)
            explanation += f" Additional note: {notes}"

        important_points = self._extract_important_points(
            instructions=instructions,
            additional_notes=request.additional_notes,
        )

        return PrescriptionExplanationResponse(
            medication_name=medication_name,
            plain_language_explanation=explanation,
            important_points=important_points,
            provider="local-baseline",
            model_name="mediassist-prescription-explainer-v1",
            confidence=0.80,
            disclaimer=DISCLAIMER,
        )

    @staticmethod
    def _normalize_text(text: str) -> str:
        cleaned = " ".join(text.strip().split())
        if cleaned and cleaned[-1] not in ".!?":
            cleaned += "."
        return cleaned

    def _extract_important_points(
        self,
        instructions: str,
        additional_notes: str | None,
    ) -> list[str]:
        normalized = instructions.lower()
        points: list[str] = []

        frequency_patterns = {
            "once daily": "Take the medication once each day.",
            "twice daily": "Take the medication two times each day.",
            "three times daily": "Take the medication three times each day.",
            "every 4 hours": "Keep approximately four hours between doses.",
            "every 6 hours": "Keep approximately six hours between doses.",
            "every 8 hours": "Keep approximately eight hours between doses.",
            "every 12 hours": "Keep approximately twelve hours between doses.",
        }

        for phrase, message in frequency_patterns.items():
            if phrase in normalized:
                points.append(message)

        if "with food" in normalized:
            points.append("Take it with food as directed.")

        if "empty stomach" in normalized:
            points.append("Take it on an empty stomach as directed.")

        duration_match = re.search(
            r"for\s+(\d+)\s+(day|days|week|weeks)",
            normalized,
        )
        if duration_match:
            quantity, unit = duration_match.groups()
            points.append(
                f"Continue for the prescribed duration of {quantity} {unit}."
            )

        if additional_notes:
            points.append("Review the additional prescription note carefully.")

        points.extend(
            [
                "Do not change the dose or stop the medication without professional advice.",
                "Ask a pharmacist or clinician to clarify any unclear directions.",
            ]
        )
        return points


prescription_explanation_service = PrescriptionExplanationService()
