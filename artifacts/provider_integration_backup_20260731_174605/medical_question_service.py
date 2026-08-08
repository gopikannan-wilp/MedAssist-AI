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
