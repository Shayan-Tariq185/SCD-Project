FROM python:3.12.14-slim-bookworm AS build
WORKDIR /app
COPY requirements-runtime.lock ./
RUN pip install --no-cache-dir --prefix=/install -r requirements-runtime.lock
RUN pip install --no-cache-dir setuptools==84.2.1 wheel==0.48.0
COPY pyproject.toml README.md ./
COPY contracts/ contracts/
COPY scd_shared/ scd_shared/
COPY jobs/__init__.py jobs/__init__.py
COPY jobs/ingestion/ jobs/ingestion/
RUN pip wheel --no-deps --no-build-isolation --wheel-dir /wheels .
RUN pip install --no-deps --prefix=/install /wheels/*.whl

FROM python:3.12.14-slim-bookworm
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid app --create-home app
WORKDIR /app
COPY --from=build /install /usr/local
COPY --from=build --chown=10001:10001 /app/jobs/ingestion/ jobs/ingestion/
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
USER 10001:10001
ENTRYPOINT ["python", "-m", "jobs.ingestion"]
