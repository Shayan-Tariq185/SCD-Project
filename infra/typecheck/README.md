# Linux Python type checking

The Windows mypy binary was blocked by Application Control before it could
inspect application code. Preserve that failed tooling result. Do not disable
Windows security, unblock DLLs or call this a passing type check.

This development-only image installs the existing exact requirements-dev.lock
inside Python3.12 Linux. It copies the owned Python sources/config, not the
Windows virtualenv, credentials or database. Root .dockerignore excludes .env
and .venv. It is not an additional deployed product module. No dependency pin,
application code or partner Actions workflow is changed.

Human commands from SCD-Project, one at a time:

```powershell
docker build -f infra/typecheck/Dockerfile -t scd/typecheck:phase2 .
```

```powershell
docker run --rm --network none --read-only --tmpfs /tmp scd/typecheck:phase2
```

Build needs registry/package downloads. Runtime needs no network and runs as
UID10001 on a read-only filesystem with temporary scratch space. It cannot
migrate or modify the application's database. The checked source is the snapshot
copied at build time; rebuild after source edits. This helper uses a local tool
tag; production application images still use their actual source SHA tags.

Stop and return actual output on either failure. A successful build is not a
successful type check. If mypy reports Python errors, fix them and rebuild/rerun
until exit0; do not suppress them merely to make the gate green. Docker/Actions
Linux results do not imply the Windows binary now works. Record actual source
revision/build/run output before resolving the type-check gate item.

Mahrukh can later run the same pinned mypy/config on the Ubuntu Actions runner.
Her workflow remains partner-owned; no CI success is inferred from local Docker.

References:
[mypy installation](https://mypy.readthedocs.io/en/stable/getting_started.html),
[Docker run](https://docs.docker.com/reference/cli/docker/container/run/).
