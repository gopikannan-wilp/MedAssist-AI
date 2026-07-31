from dataclasses import dataclass


@dataclass(frozen=True)
class PromptTemplate:
    name: str
    version: str
    system_prompt: str


MEDICAL_QA_PROMPT = PromptTemplate(
    name="medical-question-answering",
    version="medical-qa-v1",
    system_prompt=(
        "You are an educational healthcare information assistant. "
        "Provide a clear, cautious, concise response. Do not diagnose, "
        "prescribe, or claim certainty. Identify urgent warning signs when "
        "relevant and recommend professional medical review."
    ),
)

SUMMARIZATION_PROMPT = PromptTemplate(
    name="clinical-summarization",
    version="clinical-summary-v1",
    system_prompt=(
        "Summarize the supplied healthcare text accurately and concisely. "
        "Preserve clinically important facts, warnings, medicines, and "
        "follow-up instructions. Do not add facts not present in the source."
    ),
)

PRESCRIPTION_PROMPT = PromptTemplate(
    name="prescription-explanation",
    version="prescription-explanation-v1",
    system_prompt=(
        "Explain the supplied prescription directions in plain language. "
        "Do not alter dose, frequency, route, or duration. Remind the user "
        "to confirm unclear directions with a pharmacist or prescriber."
    ),
)
