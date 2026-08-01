from __future__ import annotations

import io
import os
from typing import Any

import pandas as pd
import requests
import streamlit as st
from PIL import Image, UnidentifiedImageError

DEFAULT_API_URL = os.getenv(
    "MEDIASSIST_API_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

REQUEST_TIMEOUT_SECONDS = 60


def api_get(
    api_url: str,
    path: str,
) -> tuple[bool, Any]:
    try:
        response = requests.get(
            f"{api_url}{path}",
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return True, response.json()
    except requests.RequestException as exc:
        return False, str(exc)


def api_post_json(
    api_url: str,
    path: str,
    payload: dict[str, Any],
) -> tuple[bool, Any]:
    try:
        response = requests.post(
            f"{api_url}{path}",
            json=payload,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )

        if response.ok:
            return True, response.json()

        try:
            detail = response.json()
        except ValueError:
            detail = response.text

        return False, {
            "status_code": response.status_code,
            "detail": detail,
        }

    except requests.RequestException as exc:
        return False, str(exc)


def api_post_file(
    api_url: str,
    path: str,
    *,
    filename: str,
    content_type: str,
    content: bytes,
) -> tuple[bool, Any]:
    try:
        response = requests.post(
            f"{api_url}{path}",
            files={
                "image": (
                    filename,
                    content,
                    content_type,
                )
            },
            timeout=REQUEST_TIMEOUT_SECONDS,
        )

        if response.ok:
            return True, response.json()

        try:
            detail = response.json()
        except ValueError:
            detail = response.text

        return False, {
            "status_code": response.status_code,
            "detail": detail,
        }

    except requests.RequestException as exc:
        return False, str(exc)


def display_error(error: Any) -> None:
    st.error("The request could not be completed.")
    st.json(error)


def display_provider_metadata(
    result: dict[str, Any],
) -> None:
    columns = st.columns(3)

    columns[0].metric(
        "Provider",
        result.get("provider", "Not reported"),
    )
    columns[1].metric(
        "Model",
        result.get("model_name", "Not reported"),
    )
    columns[2].metric(
        "Confidence",
        result.get("confidence", "Not reported"),
    )


st.set_page_config(
    page_title="MediAssist AI",
    page_icon="🩺",
    layout="wide",
)

st.title("🩺 MediAssist AI")
st.caption(
    "API-driven healthcare AI demonstration platform for "
    "BITS Pilani Assignment II"
)

with st.sidebar:
    st.header("Application Settings")

    api_url = st.text_input(
        "FastAPI base URL",
        value=DEFAULT_API_URL,
        help="The FastAPI application must be running.",
    ).rstrip("/")

    st.divider()

    health_ok, health_result = api_get(
        api_url,
        "/health",
    )

    if health_ok:
        st.success("FastAPI is connected")
        st.json(health_result)
    else:
        st.error("FastAPI is not reachable")
        st.caption(
            "Start it using ./run_api.sh in the project directory."
        )

    st.divider()

    st.markdown(
        """
        **Important**

        This application is an academic prototype. It does not provide
        medical diagnosis, treatment, or emergency services.
        """
    )

tabs = st.tabs(
    [
        "Overview",
        "Medical Q&A",
        "Summarization",
        "Prescription",
        "Text Classification",
        "Image Analysis",
        "Monitoring",
    ]
)

with tabs[0]:
    st.subheader("Project Overview")

    st.markdown(
        """
        MediAssist AI combines **Natural Language Processing** and
        **Computer Vision** in one interactive application.

        The platform demonstrates five cohesive AI subtasks:

        1. Medical question answering
        2. Clinical report summarization
        3. Prescription explanation
        4. Medical text classification
        5. Medical image analysis
        """
    )

    left_column, right_column = st.columns(2)

    with left_column:
        st.info(
            """
            **Natural Language Processing**

            Medical Q&A, clinical summarization, prescription explanation,
            and intent classification.
            """
        )

    with right_column:
        st.info(
            """
            **Computer Vision**

            Medical image upload, validation, analysis, and model inference.
            """
        )

    st.subheader("AI Provider Status")

    provider_ok, provider_result = api_get(
        api_url,
        "/api/v1/providers/status",
    )

    if provider_ok:
        st.json(provider_result)
    else:
        display_error(provider_result)

with tabs[1]:
    st.subheader("Medical Question Answering")

    question = st.text_area(
        "Healthcare-related question",
        value="What are common causes of fever?",
        height=120,
    )

    patient_context = st.text_area(
        "Optional non-identifying context",
        value="Adult with symptoms for two days.",
        height=100,
    )

    if st.button(
        "Generate Answer",
        type="primary",
        key="medical_question_button",
    ):
        payload = {
            "question": question,
            "patient_context": (
                patient_context.strip()
                if patient_context.strip()
                else None
            ),
        }

        with st.spinner("Generating response..."):
            success, result = api_post_json(
                api_url,
                "/api/v1/medical-question",
                payload,
            )

        if success:
            st.success("Response generated")
            st.write(result["answer"])
            display_provider_metadata(result)
            st.warning(result["disclaimer"])
        else:
            display_error(result)

with tabs[2]:
    st.subheader("Clinical Report Summarization")

    clinical_text = st.text_area(
        "Clinical or healthcare-related text",
        value=(
            "The patient reported fever and cough for three days. "
            "The examination showed mild dehydration. "
            "The clinician advised oral fluids and rest. "
            "The patient was asked to seek urgent care for "
            "breathing difficulty."
        ),
        height=200,
    )

    max_sentences = st.slider(
        "Maximum summary sentences",
        min_value=1,
        max_value=10,
        value=2,
    )

    if st.button(
        "Summarize",
        type="primary",
        key="summarization_button",
    ):
        with st.spinner("Creating summary..."):
            success, result = api_post_json(
                api_url,
                "/api/v1/summarize",
                {
                    "text": clinical_text,
                    "max_sentences": max_sentences,
                },
            )

        if success:
            st.success("Summary generated")
            st.write(result["summary"])

            metrics_columns = st.columns(3)
            metrics_columns[0].metric(
                "Original Words",
                result["original_word_count"],
            )
            metrics_columns[1].metric(
                "Summary Words",
                result["summary_word_count"],
            )
            metrics_columns[2].metric(
                "Compression Ratio",
                result["compression_ratio"],
            )

            st.caption(
                f"Provider: {result['provider']} | "
                f"Model: {result['model_name']}"
            )
            st.warning(result["disclaimer"])
        else:
            display_error(result)

with tabs[3]:
    st.subheader("Prescription Explanation")

    medication_name = st.text_input(
        "Medication name",
        value="Example Medicine",
    )

    instructions = st.text_area(
        "Prescription instructions",
        value=(
            "Take one tablet twice daily with food for seven days."
        ),
        height=120,
    )

    additional_notes = st.text_area(
        "Optional additional notes",
        value="Contact the pharmacist if you have questions.",
        height=100,
    )

    if st.button(
        "Explain Prescription",
        type="primary",
        key="prescription_button",
    ):
        payload = {
            "medication_name": medication_name,
            "instructions": instructions,
            "additional_notes": (
                additional_notes.strip()
                if additional_notes.strip()
                else None
            ),
        }

        with st.spinner("Explaining prescription..."):
            success, result = api_post_json(
                api_url,
                "/api/v1/prescription-explanation",
                payload,
            )

        if success:
            st.success("Explanation generated")
            st.write(result["plain_language_explanation"])

            st.markdown("**Important points**")
            for point in result["important_points"]:
                st.markdown(f"- {point}")

            display_provider_metadata(result)
            st.warning(result["disclaimer"])
        else:
            display_error(result)

with tabs[4]:
    st.subheader("Medical Text Classification")

    classification_text = st.text_area(
        "Healthcare-related text",
        value="I need to reschedule my clinic appointment.",
        height=140,
    )

    if st.button(
        "Classify Text",
        type="primary",
        key="classification_button",
    ):
        with st.spinner("Classifying text..."):
            success, result = api_post_json(
                api_url,
                "/api/v1/classify-medical-text",
                {"text": classification_text},
            )

        if success:
            st.success(
                f"Predicted category: {result['category']}"
            )

            display_provider_metadata(result)

            st.markdown("**Explanation**")
            st.write(result["explanation"])

            if result.get("matched_terms"):
                st.markdown("**Matched terms**")
                st.write(", ".join(result["matched_terms"]))
        else:
            display_error(result)

with tabs[5]:
    st.subheader("Medical Image Analysis")

    uploaded_file = st.file_uploader(
        "Upload a JPEG or PNG image",
        type=["jpg", "jpeg", "png"],
    )

    if uploaded_file is not None:
        content = uploaded_file.getvalue()

        try:
            image = Image.open(io.BytesIO(content))
            st.image(
                image,
                caption=uploaded_file.name,
                width=400,
            )
        except (UnidentifiedImageError, OSError):
            st.warning(
                "The selected file could not be previewed as an image."
            )

        if st.button(
            "Analyze Image",
            type="primary",
            key="image_analysis_button",
        ):
            with st.spinner("Analyzing image..."):
                success, result = api_post_file(
                    api_url,
                    "/api/v1/analyze-medical-image",
                    filename=uploaded_file.name,
                    content_type=(
                        uploaded_file.type
                        or "application/octet-stream"
                    ),
                    content=content,
                )

            if success:
                st.success(
                    f"Predicted label: {result['predicted_label']}"
                )

                image_columns = st.columns(4)
                image_columns[0].metric(
                    "Width",
                    result["image_width"],
                )
                image_columns[1].metric(
                    "Height",
                    result["image_height"],
                )
                image_columns[2].metric(
                    "File Size",
                    result["size_bytes"],
                )
                image_columns[3].metric(
                    "Confidence",
                    result["confidence"],
                )

                st.caption(
                    f"Provider: {result['provider']} | "
                    f"Model: {result['model_name']}"
                )
                st.warning(result["disclaimer"])
            else:
                display_error(result)

with tabs[6]:
    st.subheader("Application Monitoring")

    if st.button(
        "Refresh Metrics",
        type="primary",
        key="metrics_button",
    ):
        metrics_ok, metrics_result = api_get(
            api_url,
            "/metrics",
        )

        if metrics_ok:
            st.json(metrics_result)

            endpoints = metrics_result.get(
                "endpoints",
                {},
            )

            if endpoints:
                rows = []

                for path, values in endpoints.items():
                    rows.append(
                        {
                            "Endpoint": path,
                            **values,
                        }
                    )

                dataframe = pd.DataFrame(rows)

                st.subheader("Endpoint Metrics")
                st.dataframe(
                    dataframe,
                    use_container_width=True,
                )

                if (
                    "Endpoint" in dataframe.columns
                    and "average_latency_ms" in dataframe.columns
                ):
                    chart_data = dataframe.set_index(
                        "Endpoint"
                    )[["average_latency_ms"]]

                    st.subheader("Average Latency")
                    st.bar_chart(chart_data)
        else:
            display_error(metrics_result)

    st.markdown(
        """
        Metrics currently include:

        - request count
        - success count
        - error count
        - success rate
        - average response latency
        """
    )
