"""Export the generated OpenAPI contract without running a server."""

import argparse
import json
from pathlib import Path

from schorder.main import create_app


def export_openapi(output: Path) -> None:
    """Write a stable, UTF-8 OpenAPI document to ``output``."""

    output.parent.mkdir(parents=True, exist_ok=True)
    document = create_app().openapi()
    output.write_text(
        json.dumps(document, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Export the Schorder OpenAPI document")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("../../web/src/api/openapi.json"),
        help="Destination path for the generated OpenAPI JSON",
    )
    args = parser.parse_args()
    export_openapi(args.output)


if __name__ == "__main__":
    main()
