"""Copy #publish-tagged notes (and the attachments they use) from the Obsidian vault into content/.

Usage:
  python3 misc/get_notes.py                    Copy notes + attachments into content/, prune unused attachments.
  python3 misc/get_notes.py --list-attachments Only print the attachment filenames the #publish notes use,
                                               one per line (lets a caller fetch just those first).

Paths: misc/paths.py (see paths-TEMPLATE.py), overridden by env vars:
  PERDICIS_VAULT_PATH        Obsidian vault root.
  PERDICIS_REPO_PATH         This repo (default: the folder above misc/).
  PERDICIS_ATTACHMENTS_PATH  Folder holding the attachments (default: <vault>/Attachments).
"""

import os
import re
import shutil  # For copying files.
import sys
from urllib.parse import unquote

try:
    from paths import VAULT_PATH, REPO_PATH  # Private. VAULT_PATH just contains the path to my Obsidian vault root directory. REPO_PATH is the path to this repo.
except ImportError:
    VAULT_PATH, REPO_PATH = None, None
# Env vars win over paths.py, so the script can run without one (e.g. from a fresh clone).
VAULT_PATH = os.environ.get("PERDICIS_VAULT_PATH", VAULT_PATH)
REPO_PATH = os.environ.get("PERDICIS_REPO_PATH", REPO_PATH or os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if not VAULT_PATH:
    raise SystemExit("Set PERDICIS_VAULT_PATH or create misc/paths.py (see paths-TEMPLATE.py)")
ATTACHMENTS_PATH = os.environ.get("PERDICIS_ATTACHMENTS_PATH", os.path.join(VAULT_PATH, "Attachments"))

VAULT_EVERGREEN_PATH = os.path.join(VAULT_PATH, "Evergreen Thoughts")
REPO_NOTES_PATH = os.path.join(REPO_PATH, "content")  # content is the Quartz directory I'll serve Evergreen Thoughts from. Nesting it further makes the URL weird.

# Obsidian wikilinks, embedded or not: ![[a.png]], ![[a.png|300]], [[a.png|caption]], ![[a.pdf#page=2]].
WIKILINK_RE = re.compile(r"!?\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")
# Only these count as attachments, so note names with dots ("No. 10") and template code don't.
ATTACHMENT_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp", ".avif", ".heic",
    ".pdf", ".mp4", ".mov", ".webm", ".mp3", ".m4a", ".wav", ".ogg",
}
# Markdown images: ![alt](Attachments/a%20b.png). Web URLs are skipped.
MD_IMAGE_RE = re.compile(r"!\[[^\]]*\]\(<?([^)>]+?)>?(?:\s+\"[^\"]*\")?\)")


def file_contains_tag(file_path, tag):
    """Checks whether a file contains a tag.

    set() is fine because Obsidian markdown files always fit into memory.
    """
    with open(file_path, "r") as f:
        strings = set(f.read().split())  # Use split() not splitline() because Obsidian tags often have trailing whitespace
    return tag in strings


def attachment_names(file_path):
    """Filenames of attachments (anything with a non-.md extension) a note links to or embeds."""
    with open(file_path, "r") as f:
        text = f.read()
    names = []
    for target in WIKILINK_RE.findall(text):
        name = os.path.basename(target.strip())
        if os.path.splitext(name)[1].lower() in ATTACHMENT_EXTENSIONS:
            names.append(name)
    for target in MD_IMAGE_RE.findall(text):
        if re.match(r"[a-z]+://", target):
            continue
        names.append(os.path.basename(unquote(target.strip())))
    return names


def notes_to_publish():
    """Vault notes tagged #publish and not #nopublish, as (filename, full path)."""
    out = []
    for filename in sorted(os.listdir(VAULT_EVERGREEN_PATH)):
        full_path = os.path.join(VAULT_EVERGREEN_PATH, filename)
        if filename.endswith(".md") and file_contains_tag(full_path, "#publish") and not file_contains_tag(full_path, "#nopublish"):
            out.append((filename, full_path))
    return out


def list_attachments():
    needed = sorted({name for _, path in notes_to_publish() for name in attachment_names(path)}, key=str.lower)
    for name in needed:
        print(name)


def copy_notes():
    files_scanned, count_publish = 0, 0
    to_publish = notes_to_publish()
    for filename, full_path in to_publish:
        print("PUBLISH", filename)
        shutil.copy2(full_path, REPO_NOTES_PATH)
    files_scanned = sum(1 for f in os.listdir(VAULT_EVERGREEN_PATH) if f.endswith(".md"))
    count_publish = len(to_publish)

    print("===========")
    print("Finished!")
    print("- files_scanned:", files_scanned)
    print("- count_publish:", count_publish)
    print("- count_nopublish:", files_scanned - count_publish)


def copy_attachments():
    """Copy every attachment the notes in content/ use; prune ones no note uses anymore."""
    needed = {}  # lowercase name -> name as written in the note
    for filename in os.listdir(REPO_NOTES_PATH):
        if filename.endswith(".md"):
            for name in attachment_names(os.path.join(REPO_NOTES_PATH, filename)):
                needed.setdefault(name.lower(), name)

    # Match case-insensitively: macOS doesn't care about case, but Drive and the web do.
    available = {f.lower(): f for f in os.listdir(ATTACHMENTS_PATH)} if os.path.isdir(ATTACHMENTS_PATH) else {}
    in_content = {f.lower(): f for f in os.listdir(REPO_NOTES_PATH) if not f.endswith(".md")}

    for key, name in sorted(needed.items()):
        if key in available:
            src = os.path.join(ATTACHMENTS_PATH, available[key])
            dst = os.path.join(REPO_NOTES_PATH, in_content.get(key, available[key]))
            shutil.copy2(src, dst)
        elif key not in in_content:
            print("MISSING IMAGE", name)
        # else: not in the attachments folder, but already published. Keep the existing copy.

    for key, filename in sorted(in_content.items()):
        if key not in needed and not filename.startswith("."):
            print("REMOVED UNUSED", filename)
            os.remove(os.path.join(REPO_NOTES_PATH, filename))


if __name__ == "__main__":
    if sys.argv[1:] == ["--list-attachments"]:
        list_attachments()
    else:
        copy_notes()
        copy_attachments()
