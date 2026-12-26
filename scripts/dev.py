"""Repository-level development commands for Schorder."""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "apps" / "api"
WEB = ROOT / "apps" / "web"
VENV = API / ".venv"
ENV_FILE = ROOT / ".env"
ENV_EXAMPLE = ROOT / ".env.example"
COMPOSE = ROOT / "infra" / "compose.yaml"
CI_WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"
IMAGE_LINE = re.compile(r"^\s*image:\s*(\S+)", re.MULTILINE)
DIGEST_SUFFIX = re.compile(r"@sha256:[0-9a-f]{64}$")
PYPI_MIRROR = "https://pypi.tuna.tsinghua.edu.cn/simple"


def venv_python() -> Path:
    """Return the platform-specific Python executable inside the backend venv."""

    if os.name == "nt":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def command(name: str) -> str:
    """Resolve an external command without relying on shell activation."""

    resolved = shutil.which(name)
    if resolved is None:
        raise SystemExit(f"Required command is not available on PATH: {name}")
    return resolved


def run(
    args: list[str],
    *,
    cwd: Path = ROOT,
    env: dict[str, str] | None = None,
) -> None:
    """Run one command and fail immediately on a non-zero exit code."""

    printable = " ".join(args)
    print(f"$ {printable}")
    subprocess.run(args, cwd=cwd, env=env, check=True)  # noqa: S603


def ensure_env_file() -> None:
    if not ENV_FILE.exists():
        shutil.copy2(ENV_EXAMPLE, ENV_FILE)
        print(f"Created {ENV_FILE.relative_to(ROOT)} from .env.example")


def copy_windows_runtime() -> None:
    """Copy the interpreter's VC runtime next to a new venv launcher on Windows.

    Some Python installations cannot load extension modules from a copied venv launcher unless
    the runtime DLLs are available beside ``python.exe``.
    """

    if os.name != "nt":
        return
    base = Path(sys.base_prefix)
    destination = VENV / "Scripts"
    for name in ("vcruntime140.dll", "vcruntime140_1.dll"):
        source = base / name
        if source.exists():
            shutil.copy2(source, destination / name)


def ensure_venv() -> Path:
    python = venv_python()
    if not python.exists():
        run([sys.executable, "-m", "venv", str(VENV)])
        copy_windows_runtime()
    return python


def read_dotenv() -> dict[str, str]:
    values: dict[str, str] = {}
    if not ENV_FILE.exists():
        return values
    for raw_line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def environment_with_database(test_database: bool) -> dict[str, str]:
    env = os.environ.copy()
    values = read_dotenv()
    key = "SCHORDER_TEST_DATABASE_URL" if test_database else "SCHORDER_DATABASE_URL"
    if key in values:
        env["SCHORDER_DATABASE_URL"] = values[key]
    return env


def compose(*args: str, env: dict[str, str] | None = None) -> None:
    docker = command("docker")
    base = [docker, "compose", "--env-file", str(ENV_FILE), "-f", str(COMPOSE)]
    run([*base, *args], cwd=ROOT, env=env)


def check_images(_args: argparse.Namespace) -> None:
    """Require every declared container image to be pinned by a SHA-256 digest."""

    errors: list[str] = []
    for path in (COMPOSE, CI_WORKFLOW):
        text = path.read_text(encoding="utf-8")
        references = [match.group(1).strip("'\"") for match in IMAGE_LINE.finditer(text)]
        if not references:
            errors.append(f"{path.relative_to(ROOT)}: no image references found")
            continue
        for reference in references:
            if DIGEST_SUFFIX.search(reference) is None:
                errors.append(
                    f"{path.relative_to(ROOT)}: image is not pinned by digest: {reference}"
                )
    if errors:
        raise SystemExit("\n".join(errors))
    print("All container images are pinned by digest.")


def bootstrap(_args: argparse.Namespace) -> None:
    ensure_env_file()
    python = ensure_venv()
    run(
        [
            str(python),
            "-m",
            "pip",
            "install",
            "-r",
            str(API / "requirements-dev.txt"),
            "--index-url",
            PYPI_MIRROR,
            "--no-compile",
            "--disable-pip-version-check",
        ]
    )
    run(
        [
            str(python),
            "-m",
            "pip",
            "install",
            "-e",
            str(API),
            "--no-deps",
            "--no-build-isolation",
            "--no-compile",
            "--disable-pip-version-check",
        ]
    )
    run([command("pnpm"), "install", "--frozen-lockfile"], cwd=ROOT)
    generate_api(_args)


def up(_args: argparse.Namespace) -> None:
    ensure_env_file()
    compose("up", "-d", "--wait", "postgres", "redis", "rustfs")
    compose("run", "--rm", "--no-deps", "rustfs-init")


def down(_args: argparse.Namespace) -> None:
    compose("down")


def status(_args: argparse.Namespace) -> None:
    compose("ps", "-a")


def migrate(args: argparse.Namespace) -> None:
    python = ensure_venv()
    env = environment_with_database(args.test)
    run([str(python), "-m", "alembic", "upgrade", "head"], cwd=API, env=env)


def api(_args: argparse.Namespace) -> None:
    python = ensure_venv()
    env = os.environ.copy()
    env["PYTHONPATH"] = str(API / "src")
    run(
        [
            str(python),
            "-m",
            "uvicorn",
            "schorder.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
            "--reload",
            "--no-access-log",
        ],
        cwd=API,
        env=env,
    )


def web(_args: argparse.Namespace) -> None:
    run([command("pnpm"), "--filter", "@schorder/web", "dev"], cwd=ROOT)


def generate_api(_args: argparse.Namespace) -> None:
    python = ensure_venv()
    env = os.environ.copy()
    env["PYTHONPATH"] = str(API / "src")
    output = WEB / "src" / "api" / "openapi.json"
    run(
        [str(python), "-m", "schorder.openapi", "--output", str(output)],
        cwd=API,
        env=env,
    )
    run([command("pnpm"), "--filter", "@schorder/web", "generate:api"], cwd=ROOT)


def integration_tests(_args: argparse.Namespace) -> None:
    python = ensure_venv()
    env = environment_with_database(test_database=True)
    env["PYTHONPATH"] = str(API / "src")
    env["RUN_INTEGRATION"] = "1"
    run([str(python), "-m", "pytest", "-q"], cwd=API, env=env)


def security(_args: argparse.Namespace) -> None:
    python = ensure_venv()
    run(
        [
            str(python),
            "-m",
            "pip_audit",
            "-r",
            str(API / "requirements.txt"),
            "--no-deps",
            "--disable-pip",
            "--progress-spinner",
            "off",
            "--cache-dir",
            str(ROOT / ".cache" / "pip-audit"),
        ],
        cwd=API,
    )
    run([command("pnpm"), "audit", "--audit-level", "high"], cwd=ROOT)


def verify(_args: argparse.Namespace) -> None:
    python = ensure_venv()
    env = os.environ.copy()
    env["PYTHONPATH"] = str(API / "src")

    run(
        [str(python), "-m", "ruff", "format", "--check", ".", "../../scripts"],
        cwd=API,
        env=env,
    )
    run([str(python), "-m", "ruff", "check", ".", "../../scripts"], cwd=API, env=env)
    run([str(python), "-m", "mypy", "src", "tests", "../../scripts"], cwd=API, env=env)
    run([str(python), "-m", "pytest", "-q"], cwd=API, env=env)
    run([command("pnpm"), "--filter", "@schorder/web", "lint"], cwd=ROOT)
    run([command("pnpm"), "--filter", "@schorder/web", "typecheck"], cwd=ROOT)
    run([command("pnpm"), "--filter", "@schorder/web", "test"], cwd=ROOT)
    run([command("pnpm"), "--filter", "@schorder/web", "build"], cwd=ROOT)
    check_images(_args)
    compose("config", "--quiet")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Schorder development commands")
    subparsers = parser.add_subparsers(dest="command", required=True)

    commands = {
        "bootstrap": bootstrap,
        "up": up,
        "down": down,
        "status": status,
        "api": api,
        "web": web,
        "generate-api": generate_api,
        "integration-test": integration_tests,
        "security": security,
        "check-images": check_images,
        "verify": verify,
    }
    for name, handler in commands.items():
        subparser = subparsers.add_parser(name)
        subparser.set_defaults(handler=handler)

    migrate_parser = subparsers.add_parser("migrate")
    migrate_parser.add_argument(
        "--test",
        action="store_true",
        help="Apply migrations to SCHORDER_TEST_DATABASE_URL",
    )
    migrate_parser.set_defaults(handler=migrate)
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.handler(args)


if __name__ == "__main__":
    main()
