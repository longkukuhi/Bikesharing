import os
import secrets
from pathlib import Path
from tempfile import NamedTemporaryFile

from flask import Flask


def local_session_key():
    config_home = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    directory = config_home / "bikesharing"
    key_file = directory / "session.key"
    try:
        key = key_file.read_bytes()
    except FileNotFoundError:
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        # Publish a complete, owner-readable key atomically when workers start together.
        with NamedTemporaryFile(dir=str(directory), delete=False) as candidate:
            candidate.write(secrets.token_bytes(32))
        try:
            os.link(candidate.name, str(key_file))
        except FileExistsError:
            pass
        finally:
            os.unlink(candidate.name)
        key = key_file.read_bytes()
    if len(key) != 32:
        raise RuntimeError("Invalid local session key. Set BIKESHARING_SECRET_KEY to start the app.")
    return key


app = Flask(__name__)
app.secret_key = os.environ.get("BIKESHARING_SECRET_KEY") or local_session_key()
app.config["GOOGLE_MAPS_API_KEY"] = os.environ.get("GOOGLE_MAPS_API_KEY", "")
