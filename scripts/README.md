# Scripts

`dev.py` is the stable repository-level entry point for local development:

```powershell
python scripts/dev.py bootstrap
python scripts/dev.py up
python scripts/dev.py migrate
python scripts/dev.py migrate --test
python scripts/dev.py api
python scripts/dev.py web
python scripts/dev.py generate-api
python scripts/dev.py integration-test
python scripts/dev.py security
python scripts/dev.py check-images
python scripts/dev.py verify
```

`up` starts PostgreSQL, Redis and RustFS, then runs the one-shot S3 bucket initializer. `down`
stops the containers without deleting their named volumes.

The scripts use the repository root `.env` and never print secret values. Python dependencies
are locked in `apps/api/requirements*.txt`; frontend dependencies are locked by `pnpm-lock.yaml`.

`check-images` verifies that every image reference in `infra/compose.yaml` and
`.github/workflows/ci.yml` includes a SHA-256 digest. `verify` runs the same check.
