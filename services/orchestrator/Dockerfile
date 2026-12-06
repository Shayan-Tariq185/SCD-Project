FROM python:3.12.16-alpine3.24 AS build
WORKDIR /app
COPY requirements-runtime.lock ./
RUN pip install --no-cache-dir --only-binary=:all: --prefix=/install -r requirements-runtime.lock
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

FROM python:3.12.16-alpine3.24
RUN apk upgrade --no-cache \
    && apk add --no-cache --upgrade \
       'busybox>=1.37.0-r32' 'busybox-binsh>=1.37.0-r32' \
       'ssl_client>=1.37.0-r32' 'libcrypto3>=3.5.10-r0' 'libssl3>=3.5.10-r0'
RUN addgroup -g 10001 -S app && adduser -u 10001 -G app -D app
WORKDIR /app
COPY --from=build /install /usr/local
RUN python -c "import ssl, sqlite3, psycopg, pydantic_core, sqlalchemy; assert psycopg.pq.__impl__ == 'binary'"
COPY --from=build --chown=10001:10001 /app/services/orchestrator/ services/orchestrator/
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "services.orchestrator.src.main:app", "--host", "0.0.0.0", "--port", "8000"]
