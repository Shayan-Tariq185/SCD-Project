# Development check runner, not a deployed application module.
FROM python:3.12.14-slim-bookworm
WORKDIR /workspace
COPY requirements-dev.lock ./
RUN python -m pip install --no-cache-dir -r requirements-dev.lock
RUN groupadd --gid 10001 checker && useradd --uid 10001 --gid checker checker
COPY pyproject.toml ./
COPY contracts/ contracts/
COPY scd_shared/ scd_shared/
COPY eval/ eval/
COPY services/__init__.py services/__init__.py
COPY services/gateway/ services/gateway/
COPY services/profile/ services/profile/
COPY services/verdict/ services/verdict/
COPY services/orchestrator/ services/orchestrator/
COPY services/ideation/ services/ideation/
COPY services/scouts/ services/scouts/
COPY services/tools/ services/tools/
COPY services/kb/ services/kb/
COPY services/analyst/ services/analyst/
COPY services/validators/ services/validators/
COPY services/scorer/ services/scorer/
COPY services/critic/ services/critic/
COPY services/agentops/ services/agentops/
COPY jobs/ jobs/
COPY rubrics/ rubrics/
ENV PYTHONDONTWRITEBYTECODE=1
USER 10001:10001
ENTRYPOINT ["python", "-m", "mypy", "--no-incremental", "--cache-dir=/tmp/mypy-cache"]
