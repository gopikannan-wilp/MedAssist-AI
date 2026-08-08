#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")"

echo "1. Container status"
docker compose \
  --env-file .env.docker \
  ps

echo
echo "2. API health"
curl --fail --silent \
  http://127.0.0.1:8000/health
echo

echo
echo "3. Provider status"
curl --fail --silent \
  http://127.0.0.1:8000/api/v1/providers/status
echo

echo
echo "4. Root endpoint"
curl --fail --silent \
  http://127.0.0.1:8000/
echo

echo
echo "5. Medical question endpoint"
curl --fail --silent \
  -X POST \
  http://127.0.0.1:8000/api/v1/medical-question \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are common causes of fever?",
    "patient_context": "Adult with symptoms for two days."
  }'
echo

echo
echo "6. Summarization endpoint"
curl --fail --silent \
  -X POST \
  http://127.0.0.1:8000/api/v1/summarize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "The patient reported fever and cough for three days. The examination showed mild dehydration. The clinician advised oral fluids and rest. The patient was asked to seek urgent care for breathing difficulty.",
    "max_sentences": 2
  }'
echo

echo
echo "7. Classification endpoint"
curl --fail --silent \
  -X POST \
  http://127.0.0.1:8000/api/v1/classify-medical-text \
  -H "Content-Type: application/json" \
  -d '{
    "text": "I need to reschedule my clinic appointment."
  }'
echo

echo
echo "8. Streamlit health"
curl --fail --silent \
  http://127.0.0.1:8501/_stcore/health
echo

echo
echo "9. Monitoring metrics"
curl --fail --silent \
  http://127.0.0.1:8000/metrics
echo

echo
echo "Docker verification completed successfully."
