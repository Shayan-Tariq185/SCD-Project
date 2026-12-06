FROM python:3.12.16-slim-trixie AS build
WORKDIR /app
COPY requirements-runtime.lock ./
RUN pip install --no-cache-dir --prefix=/install -r requirements-runtime.lock
RUN pip install --no-cache-dir setuptools==84.2.1 wheel==0.48.0
COPY pyproject.toml README.md ./
COPY contracts/ contracts/
COPY scd_shared/ scd_shared/
COPY services/__init__.py services/__init__.py
COPY services/orchestrator/ services/orchestrator/
COPY services/profile/ services/profile/
COPY services/verdict/ services/verdict/
COPY services/ideation/ services/ideation/
RUN pip wheel --no-deps --no-build-isolation --wheel-dir /wheels .
RUN pip install --no-deps --prefix=/install /wheels/*.whl

FROM python:3.12.16-slim-trixie
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid app --create-home app
WORKDIR /app
COPY --from=build /install /usr/local
COPY --from=build --chown=10001:10001 /app/services/orchestrator/ services/orchestrator/
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "services.orchestrator.src.main:app", "--host", "0.0.0.0", "--port", "8000"]
