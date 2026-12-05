"""Native disposable Keycloak lab on Linux, with legitimate service accounts only."""
import argparse
import json
import os
from pathlib import Path
import secrets
import signal
import socket
import subprocess
import tempfile
import time

from run_local_oidc import AUDIENCE, ROLES, issue_token, read_json, realm_fixture, wait_ready


def stop_process(proc):
    if proc is not None and proc.poll() is None:
        os.killpg(proc.pid, signal.SIGTERM)
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()


def check_port(port):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", port))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", type=Path, required=True)
    parser.add_argument("--keycloak-home", type=Path, required=True,
                        help="Fresh, dedicated extracted Keycloak 26.8.2 distribution")
    parser.add_argument("--idp-port", type=int, default=18081)
    parser.add_argument("--app-port", type=int, default=18080)
    options = parser.parse_args()
    if os.name != "posix":
        parser.error("This native runner requires Linux.")
    home = options.keycloak_home.resolve()
    kc = home / "bin" / "kc.sh"
    if not kc.is_file() or not options.jar.is_file():
        parser.error("Extracted distribution and executable application JAR are required.")
    if options.app_port == options.idp_port or any(
        not 1024 <= p <= 65535 for p in (options.app_port, options.idp_port)
    ):
        parser.error("Use two distinct unprivileged ports.")
    for port in (options.idp_port, options.app_port):
        check_port(port)
    import_dir = home / "data" / "import"
    import_dir.mkdir(parents=True, exist_ok=True)
    if any(import_dir.iterdir()):
        parser.error("The test distribution must have an empty import directory.")
    passwords = {role: secrets.token_urlsafe(32) for role in ROLES}
    fixture = import_dir / "inventory-lab-realm.json"
    issuer = f"http://127.0.0.1:{options.idp_port}/realms/inventory-lab"
    api = f"http://127.0.0.1:{options.app_port}"
    app = None
    idp = None
    with tempfile.TemporaryDirectory(prefix="inventory-oidc-native-") as temp:
        try:
            fd = os.open(fixture, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(realm_fixture(passwords), stream)
            with open(Path(temp) / "idp.log", "w", encoding="utf-8") as idp_log, open(
                Path(temp) / "app.log", "w", encoding="utf-8"
            ) as app_log:
                kc_env = dict(os.environ, JAVA_OPTS="-Xms128m -Xmx512m")
                idp = subprocess.Popen(
                    [str(kc), "start-dev", "--db=dev-mem", "--import-realm",
                     "--http-host=127.0.0.1", f"--http-port={options.idp_port}",
                     f"--hostname=http://127.0.0.1:{options.idp_port}"],
                    env=kc_env, cwd=home, stdout=idp_log, stderr=subprocess.STDOUT,
                    start_new_session=True)
                wait_ready(issuer + "/.well-known/openid-configuration", deadline=240)
                fixture.unlink()
                tokens = {role: issue_token(issuer, role, passwords[role]) for role in ROLES}
                env = dict(os.environ, ACCESS_DEMO_ISSUER_URI=issuer,
                           ACCESS_DEMO_AUDIENCE=AUDIENCE, ACCESS_DEMO_PORT=str(options.app_port))
                app = subprocess.Popen(["java", "-Xmx384m", "-jar", str(options.jar.resolve())],
                                       env=env, stdout=app_log, stderr=subprocess.STDOUT,
                                       start_new_session=True)
                end = time.monotonic() + 60
                while time.monotonic() < end:
                    try:
                        status, result = read_json(api + "/api/inventory", token=tokens["VIEWER"])
                        if status == 200 and result == []:
                            break
                    except OSError:
                        time.sleep(1)
                else:
                    raise RuntimeError("Viewer's initial inventory not available")
                print("PASS VIEWER list")
                item = {"sku": "LAB-01", "name": "Synthetic notebook", "quantity": 2}
                status, result = read_json(api + "/api/inventory", "POST", item, tokens["OPERATOR"])
                if status != 201 or result != item:
                    raise RuntimeError("Operator creation failed")
                print("PASS OPERATOR create")
                status, result = read_json(api + "/api/admin/summary", token=tokens["ADMIN"])
                if status != 200 or result != {"itemCount": 1, "totalQuantity": 2}:
                    raise RuntimeError("Administrator summary failed")
                print("PASS ADMIN summary")
        finally:
            stop_process(app)
            stop_process(idp)
            fixture.unlink(missing_ok=True)
    print("3/3 nominal OIDC journeys; ephemeral fixture and processes cleaned.")


if __name__ == "__main__":
    main()
