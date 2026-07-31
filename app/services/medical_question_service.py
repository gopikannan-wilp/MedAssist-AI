from openai import APIConnectionError, APIError, APITimeoutError

from app.core.logger import logger
from app.prompts.registry import MEDICAL_QA_PROMPT
from app.providers.provider_factory import get_text_provider
from app.schemas.medical_question import (
    MedicalQuestionRequest,
    MedicalQuestionResponse,
)

DISCLAIMER = (
    "This response is for educational purposes only and does not replace "
    "professional medical advice, diagnosis, or treatment."
)


class MedicalQuestionService:
    def answer(
        self,
        request: MedicalQuestionRequest,
    ) -> MedicalQuestionResponse:
        provider = get_text_provider()

        if provider is not None:
            user_prompt = f"Question: {request.question}"

            if request.patient_context:
                user_prompt += (
                    f"\nOptional context: {request.patient_context}"
                )

            try:
                result = provider.generate(
                    system_prompt=MEDICAL_QA_PROMPT.system_prompt,
                    user_prompt=user_prompt,
                    prompt_version=MEDICAL_QA_PROMPT.version,
                    temperature=0.2,
                    max_tokens=500,
                )

                return MedicalQuestionResponse(
                    answer=result.text,
                    model_name=result.model_name,
                    provider=result.provider,
                    confidence=0.80,
                    disclaimer=DISCLAIMER,
                )

            except (
                APIConnectionError,
                APITimeoutError,
                APIError,
                RuntimeError,
                ValueError,
            ) as exc:
                logger.warning(
                    "Hosted provider failed for medical question; "
                    "using local fallback. error=%s",
                    exc,
                )

        return self._local_answer(request)

    @staticmethod
    def _local_answer(
        request: MedicalQuestionRequest,
    ) -> MedicalQuestionResponse:
        question = request.question.lower()

        knowledge_base = {
            "fever": (
                "Fever can occur with viral or bacterial infections, inflammation, "
                "heat-related illness, or other medical conditions. Rest, hydration, "
                "and monitoring may help, but persistent fever or severe symptoms "
                "should be evaluated by a healthcare professional."
            ),
            "headache": (
                "Headaches may be associated with dehydration, stress, sleep problems, "
                "eye strain, migraine, or illness. Sudden severe headache or headache "
                "with weakness, confusion, or vision loss needs urgent assessment."
            ),
            "blood pressure": (
                "Blood pressure should be interpreted using repeated, correctly measured "
                "readings and the person's clinical history. Persistent abnormal readings "
                "should be reviewed by a qualified healthcare professional."
            ),
            "diabetes": (
                "Diabetes affects how the body regulates blood glucose. Evaluation may "
                "include fasting glucose and HbA1c testing. Diagnosis and treatment "
                "should be determined by a qualified healthcare professional."
            ),
        }

        matched_answer = next(
            (
                answer
                for keyword, answer in knowledge_base.items()
                if keyword in question
            ),
            None,
        )

        if matched_answer is None:
            matched_answer = (
                "This question requires more individualized clinical information. "
                "A qualified healthcare professional can review symptoms, duration, "
                "medical history, medicines, and examination findings."
            )
            confidence = 0.45
        else:
            confidence = 0.75

        if request.patient_context:
            matched_answer += (
                " The optional context was acknowledged, but this prototype does not "
                "use it to make a diagnosis."
            )

        return MedicalQuestionResponse(
            answer=matched_answer,
            model_name="mediassist-baseline-v1",
            provider="local-baseline",
            confidence=confidence,
            disclaimer=DISCLAIMER,
        )


medical_question_service = MedicalQuestionService()
