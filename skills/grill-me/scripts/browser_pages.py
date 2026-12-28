"""Private temporary HTML pages for a standalone skill."""

import base64
import hashlib
import os
import re
import secrets
import stat
import subprocess
import sys
import tempfile
import time
import webbrowser
from pathlib import Path
from xml.etree import ElementTree


def mermaid_svg(source: str) -> str:
    if re.search(
        r"%%|^\s*---|<[/!?a-z]|://|@\{|\burl\(|(?:^|;)\s*(?:click|links?|style|classDef)\b",
        source, re.I | re.M,
    ):
        raise ValueError("use plain diagram syntax without links, markup, or directives")

    result = subprocess.run(
        ["mmdc", "-q", "-i", "-", "-o", "-", "-e", "svg", "--no-font-embed"],
        input=source.encode("utf-8"), capture_output=True, check=True, timeout=20,
    )
    root = ElementTree.fromstring(result.stdout)
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("expected SVG output")
    return base64.b64encode(result.stdout).decode("ascii")


def reparse_point(info: os.stat_result) -> bool:
    return os.name == "nt" and bool(info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)


class BrowserPages:
    def __init__(self, skill: str, prefix: str) -> None:
        self.skill = skill
        self.prefix = prefix
        name = f"{skill}-{os.getuid()}" if os.name == "posix" else skill
        self.folder = Path(tempfile.gettempdir()).resolve() / name

    def check_directory(self) -> None:
        info = self.folder.lstat()
        if not stat.S_ISDIR(info.st_mode) or reparse_point(info):
            raise OSError(f"Unsafe directory: {self.folder}")
        if os.name == "posix" and (info.st_uid != os.getuid() or info.st_mode & 0o077):
            raise OSError(f"Directory must be private: {self.folder}")

    def marker(self, path: Path, info: os.stat_result, checksum: str) -> bytes:
        # Keep the existing plan marker compatible across plugin updates.
        identity = f"{path.name}:{info.st_dev}:{info.st_ino}:{checksum}"
        fingerprint = hashlib.sha256(identity.encode("ascii")).hexdigest()
        return f"<!-- {self.skill}-v2: {fingerprint} -->\n".encode("ascii")

    def verified(self, path: Path) -> bool:
        if path.parent != self.folder or not re.fullmatch(self.prefix + r"-[0-9a-f]{32}\.html", path.name):
            return False
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or reparse_point(info) or not info.st_ino:
            return False

        with path.open("rb") as page:
            header = page.readline(128)
            if not header.startswith(f"<!-- {self.skill}-v2: ".encode("ascii")):
                return False
            digest = hashlib.sha256()
            for block in iter(lambda: page.read(65536), b""):
                digest.update(block)
            if header != self.marker(path, info, digest.hexdigest()):
                return False

        current = path.lstat()
        return os.path.samestat(info, current) and current.st_mtime_ns == info.st_mtime_ns

    def save(self, html: bytes, update: Path | None = None) -> Path:
        if update is None:
            self.folder.mkdir(mode=0o700, exist_ok=True)
        self.check_directory()
        path = update or self.folder / f"{self.prefix}-{secrets.token_hex(16)}.html"

        # Publish updates in one rename so a browser can never read half a page.
        staging = self.folder / f".{secrets.token_hex(16)}.tmp" if update else path
        target = staging.open("xb")
        try:
            with target:
                info = os.fstat(target.fileno())
                target.write(self.marker(path, info, hashlib.sha256(html).hexdigest()))
                target.write(html)
            if update:
                if not self.verified(path):
                    raise ValueError("Refusing to update an unmanaged or changed page")
                staging.replace(path)
        except BaseException:
            staging.unlink(missing_ok=True)
            raise
        return path

    def clean(self, *, all_pages: bool = False) -> int:
        try:
            self.check_directory()
        except FileNotFoundError:
            return 0
        cutoff = time.time() - 7 * 86400
        removed = 0
        for path in self.folder.iterdir():
            try:
                if (all_pages or path.lstat().st_mtime < cutoff) and self.verified(path):
                    path.unlink()
                    removed += 1
            except FileNotFoundError:
                continue
        return removed

    def expire(self) -> None:
        try:
            self.clean()
        except OSError as error:
            print(f"Temporary {self.prefix} cleanup skipped: {error}", file=sys.stderr)

    def launch(self, path: Path) -> None:
        try:
            opened = webbrowser.get().open(path.as_uri())
        except (webbrowser.Error, OSError, ValueError):
            opened = False
        if not opened:
            print(f"{self.prefix.capitalize()} saved, but the browser could not be opened.", file=sys.stderr)
