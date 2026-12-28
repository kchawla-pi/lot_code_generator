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
        parser = argparse.ArgumentParser()
        parser.add_argument(
            "filepath",
            nargs="?",
            type=self._existing_file,
            default=self.default_filepath,
            help="path to an existing file (default: '%(default)s' in the cwd)",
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