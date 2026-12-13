import argparse
import sys
from pathlib import Path


def _get_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    sub_parsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    # Encrypt command
    encrypt_parser = sub_parsers.add_parser("encrypt")

    encrypt_parser.add_argument(
        "input_folder",
        type=Path,
    )
    encrypt_parser.add_argument(
        "output_output",
        type=Path,
    )

    # Decrypt command
    decrypt_parser = sub_parsers.add_parser("decrypt")

    decrypt_parser.add_argument(
        "input_folder",
        type=Path,
    )
    decrypt_parser.add_argument(
        "output_output",
        type=Path,
    )

    return parser.parse_args()

class Args:
    def __init__(self):
        args = _get_args()

        self.command: str = args.command
        self.input_folder: Path = args.input_folder.resolve()
        self.output_output: Path = args.output_output.resolve()

        self._verify()

    def _verify(self) -> None:
        if not self.input_folder.exists():
            print(f"Input folder does not exist: {self.input_folder}")
            sys.exit(1)

        if self.output_output.exists():
            print(f"Output folder already exists: {self.output_output}")
            sys.exit(1)