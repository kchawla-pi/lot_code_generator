import argparse
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class CliArgs:
    """Command-line arguments, parsed on first access.

    Attributes:
        argv: Arguments to parse. Defaults to `sys.argv[1:]`.
        default_filepath: File used when none is given, relative to the cwd.
    """

    argv: Sequence[str] | None = None
    default_filepath: str = "Dough details.xlsx"

    _filepath: Path | None = field(default=None, init=False, repr=False)

    @property
    def filepath(self) -> Path:
        """Absolute path to an existing file."""
        if self._filepath is None:
            self._filepath = self._parse().filepath
        return self._filepath

    def _parse(self) -> argparse.Namespace:
        parser = argparse.ArgumentParser(
            description=(
                "Add a 10-digit lot code to every batch in a dough details "
                "workbook. Batches that already have a lot code keep it."
            ),
            epilog=(
                "The input file is not modified. The result is saved next to it as "
                "'<name> with lot codes.xlsx', replacing any earlier result. A "
                "timestamped copy of the input is saved in a 'backups' folder "
                "beside it."
            ),
        )
        parser.add_argument(
            "filepath",
            nargs="?",
            type=self._existing_file,
            default=self.default_filepath,
            help=(
                "dough details Excel file, with one sheet per snack and one row "
                "per batch (default: '%(default)s' in the current folder)"
            ),
        )
        return parser.parse_args(self.argv)

    @staticmethod
    def _existing_file(value: str) -> Path:
        path = Path(value).expanduser()
        if not path.is_file():
            raise argparse.ArgumentTypeError(f"not an existing file: {value!r}")
        return path.resolve()


if __name__ == "__main__":
    print(CliArgs().filepath)