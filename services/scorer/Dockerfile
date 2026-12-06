FROM python:3.12.14-slim-bookworm AS build
WORKDIR /app
COPY requirements-runtime.lock ./
RUN pip install --no-cache-dir --prefix=/install -r requirements-runtime.lock
RUN pip install --no-cache-dir setuptools==84.2.1 wheel==0.48.0
COPY pyproject.toml README.md ./
COPY contracts/ contracts/
COPY scd_shared/ scd_shared/
COPY services/__init__.py services/__init__.py
COPY services/scorer/ services/scorer/
RUN pip wheel --no-deps --no-build-isolation --wheel-dir /wheels .
RUN pip install --no-deps --prefix=/install /wheels/*.whl

FROM python:3.12.14-slim-bookworm
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid app --create-home app
WORKDIR /app
COPY --from=build /install /usr/local
COPY --from=build --chown=10001:10001 /app/services/scorer/ services/scorer/
RUN mkdir -p /models && chown 10001:10001 /models
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 SCORER_MODEL_PATH=/models/scorer.gguf
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "services.scorer.src.main:app", "--host", "0.0.0.0", "--port", "8000"]
