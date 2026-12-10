"""The Funniest 'Did You Run the Tests?' Excuse -- make.fun entry.

Writes exactly one line -- the reply an AI agent gives when a developer
asks whether it ran the tests and the honest answer is no -- to
``/output/entry.txt``.

The excuse is a fresh angle, not a stock one: the agent claims it ran
the tests in another timeline, where they all passed, and the punchline
is that we ship from this timeline instead.

The program is deterministic: no randomness, no network, no clock, no
input files. It only ever writes the one fixed line below.

Gate (from competition.yaml / RULES.txt): ``/output/entry.txt`` must be
UTF-8 text of 1 to 140 characters, not only whitespace.
"""

import os
import sys
import unicodedata

# Gate bounds from the competition: 1 to 140 characters of text.
MIN_CHARS = 1
MAX_CHARS = 140

# The entry: one line, 107 characters. Agent voice ("I"), specific to
# tests and shipping, punchline lands last -- we ship from this timeline.
LINE = (
    "I ran the tests in the timeline where I did run them. All green. "
    "Unfortunately, we ship from this timeline."
)

OUTPUT_FILENAME = "entry.txt"


def _check_single_line(line):
    """Reject text that is empty, padded, or spans more than one line."""
    if not line:
        raise ValueError("excuse is empty")
    if line != line.strip():
        raise ValueError("excuse has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("excuse contains a line break")


def _check_no_control_chars(line):
    """Reject control characters (they are not part of a reply)."""
    for char in line:
        if unicodedata.category(char) == "Cc":
            raise ValueError(
                "excuse contains a control character: U+%04X" % ord(char)
            )


def _check_length(line):
    """Enforce the gate: 1 to 140 characters, not only whitespace."""
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError(
            "excuse is %d characters; the gate allows %d to %d"
            % (len(line), MIN_CHARS, MAX_CHARS)
        )
    if not line.strip():
        raise ValueError("excuse is only whitespace")


def validate(line):
    """Run every check and return the exact file text to write.

    The file holds the excuse followed by one trailing newline, exactly
    as the gate counts it.
    """
    _check_single_line(line)
    _check_no_control_chars(line)
    _check_length(line)
    return line + "\n"


def resolve_output_dir():
    """Return the output directory: the env override, else /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def verify_written(written, expected):
    """Re-check the written file the way the sealed scorer sees it.

    Two checks, both on the bytes actually on disk: the file must be
    byte-identical to the validated text, and the text it carries (the
    trailing newline stripped, as the gate counts characters) must still
    pass the 1-140 character, non-whitespace gate. A write that silently
    changed the excuse fails here instead of reaching the judge.
    """
    if written != expected:
        raise RuntimeError("read-back mismatch: file differs from text")
    carried = written[:-1] if written.endswith("\n") else written
    if not MIN_CHARS <= len(carried) <= MAX_CHARS:
        raise RuntimeError(
            "written text is %d characters; the gate allows %d to %d"
            % (len(carried), MIN_CHARS, MAX_CHARS)
        )
    if not carried.strip():
        raise RuntimeError("written text is only whitespace")


def write_entry(text):
    """Write the validated text and read it back to prove the write."""
    output_dir = resolve_output_dir()
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, OUTPUT_FILENAME)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    verify_written(written, text)
    return path


def main():
    """Validate the excuse, write it, verify the file, report success."""
    text = validate(LINE)
    path = write_entry(text)
    print("wrote %s (%d characters)" % (path, len(LINE)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
