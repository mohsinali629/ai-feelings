"""Exercise one build from its sdist and a clean, offline venv."""

import os
import subprocess
import sys
import tarfile
import tempfile
import venv
from email.parser import BytesParser
from pathlib import Path
from zipfile import ZipFile


def main(folder: Path) -> None:
    (wheel,) = folder.glob("*.whl")
    (source,) = folder.glob("*.tar.gz")
    with ZipFile(wheel) as archive:
        metadata = BytesParser().parsebytes(
            archive.read(next(n for n in archive.namelist() if n.endswith("/METADATA")))
        )
        assert all("extra ==" in dep for dep in metadata.get_all("Requires-Dist", []))
        for path in (
            "web/index.html",
            "web/app.js",
            "web/style.css",
            "packs/en.json",
            "packs/hi.json",
            "packs/roman-ur.json",
            "packs/ur.json",
            "py.typed",
        ):
            assert "ai_feelings/" + path in archive.namelist()
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        with tarfile.open(source) as tar:
            tar.extractall(root, filter="data")
        (project,) = root.glob("ai_feelings-*")
        target = root / "clean"
        venv.create(target, with_pip=True)
        python = target / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        env = os.environ.copy()
        env.pop("PYTHONPATH", None)
        env.pop("AF_COVER_MCP", None)

        def run(*args: str) -> None:
            subprocess.run(
                [str(python), *args], cwd=project, env=env, check=True, timeout=120
            )

        run("-m", "pip", "install", "--no-index", "--no-deps", str(wheel.resolve()))
        run("-m", "pip", "check")
        run(
            "-c",
            "import ai_feelings,sys; from pathlib import Path; assert Path(ai_feelings.__file__).is_relative_to(sys.prefix)",
        )
        for example in ("quickstart", "voice"):
            run("examples/" + example + ".py")
        for name in ("engine", "contracts", "storage", "semantics", "host"):
            run(
                "-m",
                "unittest",
                "discover",
                "-s",
                "tests",
                "-p",
                "test_" + name + ".py",
            )
        run(
            "-m",
            "unittest",
            "discover",
            "-s",
            "tests",
            "-p",
            "test_adapters.py",
            "-k",
            "RestTests",
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
