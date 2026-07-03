FROM python:3.12-slim


WORKDIR /app


COPY pyproject.toml ./


RUN pip install --no-cache-dir poetry \
    && poetry config virtualenvs.create false \
    && poetry install --no-root --no-interaction --no-ansi


COPY src/ ./src/
COPY data/ ./data/


CMD ["python", "src/speech_vs_plan.py", "--plan", "data/field_trial/plan.md", "--transcript", "data/field_trial/transcript_distorted.txt", "--out-md", "data/field_trial/actual_report.md", "--out-json", "data/field_trial/actual_result.json"]