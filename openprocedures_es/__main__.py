"""CLI for the local draft-only scaffold flow."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from airlock.pipeline import DraftPipeline
from airlock.workspace import ClientWorkspace


class ScaffoldCli:
    """Command-line entry point with static actions only."""

    @staticmethod
    def build_parser() -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(
            description="Assemble a local draft-only OpenProcedures España scaffold draft."
        )
        parser.add_argument("--procedure", required=True, help="Procedure id, for example es.aeat.303")
        parser.add_argument("--identifier", required=True, help="Client NIF, NIE, or CIF")
        parser.add_argument("--input", required=True, help="Path to a JSON input file")
        parser.add_argument(
            "--repo-root",
            default=str(Path(__file__).resolve().parents[1]),
            help="Repository root",
        )
        return parser

    @staticmethod
    def main(argv: list[str] | None = None) -> int:
        args = ScaffoldCli.build_parser().parse_args(argv)
        repo_root = Path(args.repo_root)
        raw_input = json.loads(Path(args.input).read_text(encoding="utf-8"))
        salt = ClientWorkspace.load_salt(repo_root)
        result = DraftPipeline.run(
            repo_root=repo_root,
            procedure_id=args.procedure,
            identifier=args.identifier,
            raw_input=raw_input,
            salt=salt,
        )
        json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
        return 0 if result.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(ScaffoldCli.main())
