"""Write the winning one-line GPS joke to /output/entry.txt.

Entry for the make.fun bounty "The GPS Has No Idea Where You Are".

Stdlib only and deterministic: the same single line is written on every
run, with no trailing newline. After writing, the file is read back and
re-checked against the bounty gate (UTF-8, 1-200 characters, not only
whitespace, a single line) so a silent write failure can never pass.
"""

import os
import sys
import tempfile

LINE = (
    "You have arrived at your destination. "
    "I have no idea where that is, but congratulations anyway."
)

DEFAULT_OUTPUT_PATH = "/output/entry.txt"
MIN_LEN = 1
MAX_LEN = 200
FILE_MODE = 0o644


def validate(line):
    """The bounty gate: UTF-8 text of 1-200 characters, not only
    whitespace, a single line with no newline characters."""
    if not isinstance(line, str):
        raise TypeError("line must be a str")
    if not (MIN_LEN <= len(line) <= MAX_LEN):
        raise ValueError(
            "line must be %d-%d characters, got %d"
            % (MIN_LEN, MAX_LEN, len(line))
        )
    if not line.strip():
        raise ValueError("line must not be only whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line (no newline characters)")
    line.encode("utf-8")  # raises UnicodeEncodeError if not valid text


def output_path():
    """Fixed harness path, overridable only for local testing."""
    return os.environ.get("GPS_ENTRY_OUTPUT", DEFAULT_OUTPUT_PATH)


def write_entry(path, line):
    """Write via a temp file in the same directory, then rename, so the
    destination is never left half-written. Set mode 0644 explicitly."""
    out_dir = os.path.dirname(path) or "."
    os.makedirs(out_dir, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(line)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp_path, FILE_MODE)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    os.chmod(path, FILE_MODE)


def verify_output(path, line):
    """Read the file back and prove it is exactly what was intended:
    same bytes, right length, no trailing newline, mode 0644."""
    with open(path, "rb") as f:
        raw = f.read()
    if raw != line.encode("utf-8"):
        raise ValueError("written bytes differ from the intended line")
    if raw.endswith(b"\n") or raw.endswith(b"\r"):
        raise ValueError("entry.txt must not end with a newline")
    if not (MIN_LEN <= len(raw.decode("utf-8")) <= MAX_LEN):
        raise ValueError("entry.txt fails the 1-200 character gate")
    mode = os.stat(path).st_mode & 0o777
    if mode != FILE_MODE:
        raise ValueError("entry.txt mode is %o, expected 0644" % mode)


def main():
    validate(LINE)
    path = output_path()
    write_entry(path, LINE)
    verify_output(path, LINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
