"""Source release packaging checks independent of the graphics engine."""
from io import BytesIO
from unittest import TestCase
from zipfile import ZipFile, ZipInfo

from tools.verify_source_archive import REQUIRED, validate_archive


class ReleaseArchiveTests(TestCase):
    def archive(self, *, omit=(), extra=()):
        buf = BytesIO()
        with ZipFile(buf, "w") as archive:
            for path in sorted(REQUIRED - set(omit)):
                archive.writestr("Rising Waters/" + path, "fixture")
            for path in extra:
                # Preserve the deliberate malformed raw member name even
                # when this fixture is created on Windows. ZipInfo normally
                # converts backslashes to forward slashes in its constructor.
                member = ZipInfo("fixture")
                member.filename = path
                archive.writestr(member, "unexpected")
        return ZipFile(buf)

    def test_source_tree_with_space_in_root(self):
        with self.archive(extra=("Rising Waters/.github/workflows/tests.yml",
                                 "Rising Waters/docs/preview.png")) as archive:
            self.assertEqual(validate_archive(archive), "Rising Waters")

    def test_missing_required_file(self):
        with self.archive(omit=("tests/fixtures/beta1-save.json",)) as archive:
            with self.assertRaisesRegex(ValueError, "Missing source files"):
                validate_archive(archive)

    def test_unexpected_local_files(self):
        for rel in (".venv/pyvenv.cfg", "game/__pycache__/x.pyc",
                    "saves/recovery.json", "settings.json", ".env.local", "session.log"):
            with self.subTest(rel=rel), self.archive(extra=("Rising Waters/" + rel,)) as archive:
                with self.assertRaisesRegex(ValueError, "Unexpected local artifact"):
                    validate_archive(archive)

    def test_unsafe_paths_rejected(self):
        for name in ("Rising Waters/../outside", "/outside", "C:/bad",
                     "Rising Waters\\bad"):
            with self.subTest(name=name), self.archive(extra=(name,)) as archive:
                with self.assertRaisesRegex(ValueError, "Unsafe archive path"):
                    validate_archive(archive)

    def test_duplicate_case_insensitive_path_rejected(self):
        with self.archive(extra=("Rising Waters/MAIN.PY",)) as archive:
            with self.assertRaisesRegex(ValueError, "Duplicate archive path"):
                validate_archive(archive)

    def test_multiple_roots_rejected(self):
        with self.archive(extra=("Other project/main.py",)) as archive:
            with self.assertRaisesRegex(ValueError, "exactly one project directory"):
                validate_archive(archive)
