"""Opt-in disposable local OIDC lab; only legitimate service accounts."""
import argparse
import json
import os
from pathlib import Path
import secrets
import subprocess
import tempfile
import time
import urllib.request
import urllib.parse

IMAGE = "quay.io/keycloak/keycloak:26.8.2"
ROLES = ("VIEWER", "OPERATOR", "ADMIN")
AUDIENCE = "access-demo-api"


def realm_fixture(passwords):
    clients = []
    users = []
    scope_mappings = []
    for role in ROLES:
        client_id = "inventory-" + role.lower()
        clients.append({
            "clientId": client_id, "enabled": True, "protocol": "openid-connect",
            "publicClient": False, "clientAuthenticatorType": "client-secret",
            "secret": passwords[role], "standardFlowEnabled": False,
            "directAccessGrantsEnabled": False, "serviceAccountsEnabled": True,
            "fullScopeAllowed": False,
            "protocolMappers": [
                {"name": "inventory-role", "protocol": "openid-connect",
                 "protocolMapper": "oidc-usermodel-realm-role-mapper",
                 "config": {"claim.name": "roles", "multivalued": "true",
                            "jsonType.label": "String", "access.token.claim": "true",
                            "id.token.claim": "false"}},
                {"name": "inventory-audience", "protocol": "openid-connect",
                 "protocolMapper": "oidc-audience-mapper",
                 "config": {"included.custom.audience": AUDIENCE,
                            "access.token.claim": "true", "id.token.claim": "false"}}
            ]
        })
        users.append({
            "username": "service-account-" + client_id,
            "enabled": True, "serviceAccountClientId": client_id, "realmRoles": [role]
        })
        scope_mappings.append({"client": client_id, "roles": [role]})
    return {"realm": "inventory-lab", "enabled": True, "sslRequired": "none",
            "registrationAllowed": False, "roles": {"realm": [{"name": r} for r in ROLES]},
            "clients": clients, "users": users, "scopeMappings": scope_mappings}


def read_json(url, method="GET", payload=None, token=None):
    headers = {}
    if token:
        headers["Authorization"] = "Bearer " + token
    if payload is not None:
        headers["Content-Type"] = "application/json"
    encoded = json.dumps(payload).encode() if payload is not None else None
    with urllib.request.urlopen(
        urllib.request.Request(url, data=encoded, headers=headers, method=method), timeout=10
    ) as response:
        return response.status, json.load(response)


def issue_token(issuer, role, secret):
    form = urllib.parse.urlencode({
        "grant_type": "client_credentials",
        "client_id": "inventory-" + role.lower(),
        "client_secret": secret,
    }).encode()
    request = urllib.request.Request(
        issuer + "/protocol/openid-connect/token", data=form,
        headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.load(response)["access_token"]


def wait_ready(url, deadline=180):
    end = time.monotonic() + deadline
    while time.monotonic() < end:
        try:
            with urllib.request.urlopen(url, timeout=2):
                return
        except OSError:
            time.sleep(2)
    raise RuntimeError("Local readiness timed out")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", type=Path, required=True, help="Already built executable Spring Boot jar")
    parser.add_argument("--idp-port", type=int, default=18081)
    parser.add_argument("--app-port", type=int, default=18080)
    options = parser.parse_args()
    if not options.jar.is_file():
        parser.error("The jar does not exist. Build with Maven verify first.")
    for port in (options.app_port, options.idp_port):
        if not 1024 <= port <= 65535:
            parser.error("Use unprivileged local ports.")
    if options.app_port == options.idp_port:
        parser.error("Choose distinct ports.")
    passwords = {role: secrets.token_urlsafe(32) for role in ROLES}
    name = "inventory-oidc-lab-" + secrets.token_hex(6)
    issuer = f"http://127.0.0.1:{options.idp_port}/realms/inventory-lab"
    api = f"http://127.0.0.1:{options.app_port}"
    app = None
    container_owned = False
    with tempfile.TemporaryDirectory(prefix="inventory-oidc-") as temp:
        fixture = Path(temp) / "inventory-lab-realm.json"
        fixture.write_text(json.dumps(realm_fixture(passwords)), encoding="utf-8")
        # Docker's unprivileged container user needs read access to the mounted fixture.
        fixture.chmod(0o644)
        try:
            subprocess.run(["docker", "create", "--name", name,
                            "--memory", "1536m", "-p", f"127.0.0.1:{options.idp_port}:8080",
                            "--mount", f"type=bind,source={fixture},target=/opt/keycloak/data/import/inventory-lab-realm.json,readonly",
                            IMAGE, "start-dev", "--import-realm",
                            "--hostname", f"http://127.0.0.1:{options.idp_port}"],
                           check=True, stdout=subprocess.DEVNULL)
            container_owned = True
            subprocess.run(["docker", "start", name], check=True, stdout=subprocess.DEVNULL)
            wait_ready(issuer + "/.well-known/openid-configuration")
            tokens = {role: issue_token(issuer, role, passwords[role]) for role in ROLES}
            env = dict(os.environ, ACCESS_DEMO_ISSUER_URI=issuer,
                       ACCESS_DEMO_AUDIENCE=AUDIENCE, ACCESS_DEMO_PORT=str(options.app_port))
            with open(Path(temp) / "app.log", "w", encoding="utf-8") as log:
                app = subprocess.Popen(["java", "-Xmx384m", "-jar", str(options.jar.resolve())],
                                       env=env, stdout=log, stderr=subprocess.STDOUT)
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
            if app is not None:
                app.terminate()
                try:
                    app.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    app.kill()
                    app.wait()
            if container_owned:
                subprocess.run(["docker", "rm", "-f", "-v", name], check=True,
                               stdout=subprocess.DEVNULL)
    print("3/3 nominal OIDC journeys; disposable lab cleaned.")


if __name__ == "__main__":
    main()
