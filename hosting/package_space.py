"""Build a single-file Streamlit dashboard for a Hugging Face Static Space.

Run python -m hosting.package_space, then upload the generated index.html at the
Space root. The browser loads Stlite and Plotly on first visit. The bundled
data and Python sources are public. Always start with the runtime allowlist.
"""

import base64
import json
import tomllib
from zipfile import ZipFile

from src.paths import ROOT

from .package_dashboard import build_archive


def flatten(settings, prefix=""):
    """Stlite accepts dotted configuration keys, including theme.sidebar."""
    result = {}
    for key, value in settings.items():
        if isinstance(value, dict):
            result.update(flatten(value, f"{prefix}{key}."))
        else:
            result[prefix + key] = value
    return result


def build_space():
    build_archive()
    with ZipFile(ROOT / "Night_Owl_Dashboard.zip") as archive:
        config = tomllib.loads(archive.read(".streamlit/config.toml").decode("utf8"))
        payload = {
            name: base64.b64encode(archive.read(name)).decode("ascii")
            for name in archive.namelist()
        }
    template = (ROOT / "hosting" / "stlite.html").read_text(encoding="utf8")
    html = template.replace("__DATA__", json.dumps(payload, separators=(",", ":")))
    html = html.replace("__CONFIG__", json.dumps(flatten(config)))
    target = ROOT / "tmp" / "Night-Owl-Static" / "index.html"
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_text(html, encoding="utf8", newline="\n")
    print(f"Ready to upload: {target} ({len(payload)} files)")


if __name__ == "__main__":
    build_space()
