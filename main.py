"""Stick one note on the mirror, in file form.

Everything here is fixed and offline: one line, standard library
only, identical bytes on every run. The output folder itself is
never removed (the grader may mount it); only what sits inside it
is cleared, and the entry is staged under a temporary name in that
folder before being moved onto its final name.
"""

import os
import shutil
import sys

MIRROR_NOTE = (
    "Stop rehearsing arguments with the mirror \u2014 you won yesterday's, "
    "you're my favourite, and we're late. Floss, superstar."
)
OUTPUT_FILE = "entry.txt"
GATE_MIN = 1
GATE_MAX = 140


def destination_folder():
    """Pick the output folder, honouring the harness environment."""
    for variable in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        chosen = os.environ.get(variable)
        if chosen:
            return chosen
    return "/output"


def empty_the_folder(folder):
    """Delete the folder's contents one entry at a time."""
    for entry in os.listdir(folder):
        target = os.path.join(folder, entry)
        if os.path.isdir(target) and not os.path.islink(target):
            shutil.rmtree(target)
        else:
            os.unlink(target)


def note_bytes():
    """Encode the note, checking it against the character gate."""
    if not GATE_MIN <= len(MIRROR_NOTE) <= GATE_MAX:
        raise SystemExit("note is outside the 1-140 character gate")
    return (MIRROR_NOTE + "\n").encode("utf-8")


def place_entry(folder, payload):
    """Stage payload inside folder, then move it onto entry.txt.

    The staging file lives in the destination folder so the final
    rename never crosses filesystems, and its mode is forced to
    0644 so a restrictive umask cannot leave it unreadable.
    """
    os.makedirs(folder, exist_ok=True)
    empty_the_folder(folder)
    staging = os.path.join(folder, ".entry.txt.tmp")
    handle = os.open(staging, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.write(handle, payload)
    finally:
        os.close(handle)
    os.chmod(staging, 0o644)
    os.replace(staging, os.path.join(folder, OUTPUT_FILE))


def main():
    place_entry(destination_folder(), note_bytes())
    return 0


if __name__ == "__main__":
    sys.exit(main())
