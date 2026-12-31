"""Run with: python -m unittest"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent


def in_empty_folder(code, folder, **env):
    """Import the database module the way a fresh clone would: no data/ folder, no settings."""
    env = {k: v for k, v in os.environ.items() if k != "DATABASE_URL"} | {"PYTHONPATH": str(ROOT)} | env
    return subprocess.run([sys.executable, "-c", code], cwd=folder, env=env, capture_output=True, text=True)


class Setup(unittest.TestCase):
    def test_first_start_creates_the_database(self):
        with tempfile.TemporaryDirectory() as folder:
            r = in_empty_folder("from backend.app.db import Base, engine; import backend.app.models; "
                                "Base.metadata.create_all(engine)", folder)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((Path(folder) / "data" / "kabtak.db").exists())

    def test_postgres_url_has_a_driver(self):
        with tempfile.TemporaryDirectory() as folder:
            r = in_empty_folder("from backend.app.db import engine; print(engine.dialect.name)", folder,
                                DATABASE_URL="postgres://u:p@localhost/x")
            self.assertEqual(r.stdout.strip(), "postgresql", r.stderr)


if __name__ == "__main__":
    unittest.main()
