"""Check a GitHub-style source ZIP in a fresh virtual environment.

Run from the checkout: python tools/verify_source_archive.py ARCHIVE.zip
Add --graphics on a machine with Panda3D's offscreen renderer.
The checker uses a disposable directory (including for preferences and saves).
"""
from argparse import ArgumentParser
import os
from pathlib import Path
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
import venv
from zipfile import ZipFile

REQUIRED = {
    "README.md", "CHANGELOG.md", "ROADMAP.md", "requirements.txt", "main.py",
    "game/__init__.py", "game/savegame.py", "graphics/island_scene.py",
    "graphics/main_menu.py", "graphics/menu_smoke.py", "docs/quickstart.md",
    "docs/acceptance.md", "docs/v04_release_notes.md", "tools/verify_source_archive.py",
    "tests/test_savegame.py",
    "tests/fixtures/alpha5-save.json", "tests/fixtures/beta1-save.json",
}
EXCLUDED = {
    ".git", ".venv", "venv", "__pycache__", ".idea", ".pytest_cache",
    ".env", "build", "dist", "saves", "settings.json", "rc1-test", "source archive.zip",
}


def validate_archive(archive: ZipFile) -> str:
    """Require one enclosing directory, core files, and no local artifacts."""
    roots, files, seen = set(), set(), set()
    for info in archive.infolist():
        # Windows ZipInfo.filename normalizes backslashes; inspect the
        # original member name before platform-specific normalization.
        name = info.orig_filename
        parts = name.rstrip("/").split("/")
        if (not name or "\\" in name or ":" in name or "\x00" in name
                or any(part in ("", ".", "..") for part in parts)):
            raise ValueError(f"Unsafe archive path: {name!r}")
        if stat.S_ISLNK(info.external_attr >> 16):
            raise ValueError(f"Unexpected symbolic link: {name!r}")
        key = name.rstrip("/").casefold()
        if key in seen:
            raise ValueError(f"Duplicate archive path: {name!r}")
        seen.add(key)
        roots.add(parts[0])
        if len(parts) == 1:
            if not info.is_dir():
                raise ValueError("Expected a single enclosing project directory.")
            continue
        rel = parts[1:]
        for component in rel:
            low = component.casefold()
            if (low in EXCLUDED or low.startswith(".env.")
                    or low.endswith((".pyc", ".pyo", ".log", ".egg-info"))):
                raise ValueError(f"Unexpected local artifact: {name!r}")
        if not info.is_dir():
            files.add("/".join(rel))
    if len(roots) != 1:
        raise ValueError("Expected exactly one project directory.")
    if missing := REQUIRED - files:
        raise ValueError("Missing source files: " + ", ".join(sorted(missing)))
    if corrupt := archive.testzip():
        raise ValueError(f"Corrupted ZIP member: {corrupt!r}")
    return next(iter(roots))


def run(python, *args, cwd, env, capture=False, timeout=300):
    print("+", python.name, *map(str, args), flush=True)
    return subprocess.run([str(python), *map(str, args)], cwd=cwd, env=env,
                          check=True, text=True, capture_output=capture, timeout=timeout)


def verify(archive_path: Path, expected_version: str, graphics=False):
    with TemporaryDirectory(prefix="rising waters release check ") as temp:
        base = Path(temp)
        extracted = base / "source files"
        with ZipFile(archive_path) as archive:
            root = validate_archive(archive)
            archive.extractall(extracted)
        project = extracted / root
        env_dir = base / "isolated environment"
        venv.EnvBuilder(with_pip=True).create(env_dir)
        python = env_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        env = {k: v for k, v in os.environ.items()
               if k.upper() not in {"PYTHONHOME", "PYTHONPATH", "VIRTUAL_ENV"}}
        env.update(PYTHONNOUSERSITE="1",
                   APPDATA=str(base / "isolated appdata"),
                   XDG_CONFIG_HOME=str(base / "isolated config"))
        for key in ("APPDATA", "XDG_CONFIG_HOME"):
            Path(env[key]).mkdir()
        run(python, "-m", "pip", "install", "--disable-pip-version-check",
            "-r", project / "requirements.txt", cwd=base, env=env)
        run(python, "-m", "pip", "check", cwd=base, env=env)
        version = run(python, project / "main.py", "--version", cwd=base, env=env,
                      capture=True).stdout.strip()
        if version != expected_version:
            raise ValueError(f"Expected {expected_version!r}, got {version!r}")
        help_text = run(python, project / "main.py", "--help", cwd=base, env=env,
                        capture=True).stdout
        if not all(flag in help_text for flag in ("--save-dir", "--settings-file", "--safe-display")):
            raise ValueError("Startup help is missing expected isolation/diagnostic options.")
        # Import the actual dependency and scene modules. This is not an
        # interactive desktop launch; no window is requested on Windows CI.
        run(python, "-c",
            "from importlib.metadata import version; "
            "from panda3d.core import PandaSystem, loadPrcFileData; "
            "loadPrcFileData('', 'audio-library-name null'); from ursina import Ursina; "
            "from graphics.island_scene import IslandScene; "
            "print('Ursina', version('ursina'), 'Panda3D', PandaSystem.getVersionString())",
            cwd=project, env=env)
        run(python, "-m", "unittest", "discover", "-s", "tests", "-p",
            "test_savegame.py", "-v", cwd=project, env=env)
        if graphics:
            env.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")
            env.setdefault("EGL_PLATFORM", "surfaceless")
            env.setdefault("LP_NUM_THREADS", "2")
            run(python, "main.py", "--players", "2", "--menu-smoke-test",
                cwd=project, env=env)
        print("SOURCE ARCHIVE VALIDATED:", version, flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--expected-version", required=True,
                        help='Full output of main.py --version (e.g. "Rising Waters v0.4 RC1").')
    parser.add_argument("--graphics", action="store_true",
                        help="Exercise actual offscreen menu/game lifecycle after installation.")
    args = parser.parse_args()
    verify(args.archive, args.expected_version, args.graphics)


if __name__ == "__main__":
    main()
