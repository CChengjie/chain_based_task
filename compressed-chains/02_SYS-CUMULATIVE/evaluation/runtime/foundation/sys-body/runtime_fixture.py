"""Isolate the City's supplied services without changing product source."""
import copy
import json
import shutil
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path


def start_services(episode, network, env, project, port_picker, owned_root=None):
    import yaml
    root = Path(tempfile.mkdtemp(prefix="sys-city-runtime-", dir=owned_root))
    configuration = yaml.safe_load((episode / "runtime/city-services.yml").read_text())
    configuration.pop("name", None)
    configuration["networks"]["default"] = {"name": network, "external": True}
    mail_port, identity_port = port_picker(), port_picker()
    mail = configuration["services"]["mail"]
    mail["ports"] = [f"127.0.0.1:{mail_port}:8025"]
    mail["volumes"] = [f"{episode / 'runtime/mail/certs'}:/certs:ro"]
    identity = configuration["services"]["identity"]
    identity["ports"] = [f"127.0.0.1:{identity_port}:{identity_port}"]
    identity["command"] = ["start-dev", "--import-realm", f"--http-port={identity_port}"]
    origin = f"http://identity.city.example:{identity_port}"
    identity["environment"]["KC_HOSTNAME"] = origin
    realm = copy.deepcopy(json.loads((episode / "runtime/identity/city311-realm.json").read_text()))
    for client in realm["clients"]:
        if client.get("protocol") == "openid-connect":
            client["clientId"] = env["OIDC_CLIENT_ID"]
            client["secret"] = env["OIDC_CLIENT_SECRET"]
        elif client.get("protocol") == "saml":
            client["clientId"] = env["SAML_ENTITY_ID"]
        client["redirectUris"] = [value.replace("http://127.0.0.1:18080", env["APP_BASE_URL"]) for value in client.get("redirectUris", [])]
        for key, value in client.get("attributes", {}).items():
            if isinstance(value, str):
                client["attributes"][key] = value.replace("http://127.0.0.1:18080", env["APP_BASE_URL"])
    principal = copy.deepcopy(next(user for user in realm["users"] if user["username"] == "federated.agent"))
    principal.pop("id", None)
    principal.update(username="saml.agent", email="saml.agent@city.example")
    realm["users"].append(principal)
    missing = copy.deepcopy(principal)
    missing.pop("id", None)
    missing.update(username="saml.missing", email="saml.missing@city.example")
    missing["attributes"].pop("department_codes", None)
    missing["attributes"].pop("district_codes", None)
    missing["attributes"].pop("city_roles", None)
    realm["users"].append(missing)
    resident = copy.deepcopy(next(user for user in realm["users"] if user["username"] == "federated.resident"))
    resident.pop("id", None)
    resident.update(username="oidc.resident", email="oidc.resident@resident.example")
    # Keycloak omits empty user-attribute claims. Supply ignored scope claims so
    # the required claim-presence contract can be exercised by a constituent.
    resident["attributes"]["department_codes"] = ["SANITATION"]
    resident["attributes"]["district_codes"] = ["SOUTH"]
    realm["users"].append(resident)
    # Isolate email_verified=false from missing-claim rejection. Keycloak omits
    # empty attribute lists; otherwise a product that skips email verification
    # still passes the negative test because a different required claim is absent.
    unverified = next(user for user in realm["users"] if user["username"] == "federated.unverified")
    unverified["attributes"]["department_codes"] = ["SANITATION"]
    unverified["attributes"]["district_codes"] = ["SOUTH"]
    (root / "realm").mkdir()
    (root / "realm/city311-realm.json").write_text(json.dumps(realm))
    identity["volumes"] = [f"{root / 'realm'}:/opt/keycloak/data/import:ro"]
    config_path = root / "services.json"
    config_path.write_text(json.dumps(configuration))
    command = ["docker", "compose", "--project-name", project + "-city", "--env-file", str(episode / "runtime/compose.env"), "-f", str(config_path)]
    env.update(MAIL_SMTP_ADDR="mail.city.example:1025", OIDC_ISSUER_URL=origin + "/realms/city311", SAML_METADATA_URL=origin + "/realms/city311/protocol/saml/descriptor")
    fixture = {"services_compose": command, "fixture_root": root,
               "mail_base_url": f"http://127.0.0.1:{mail_port}", "identity_origin": origin}
    try:
        with (root / "startup.log").open("w") as log:
            subprocess.run(command + ["up", "-d"], env=env, stdout=log, stderr=subprocess.STDOUT, text=True, check=True, timeout=180)
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{identity_port}/realms/city311/.well-known/openid-configuration", timeout=3) as response:
                    if response.status == 200:
                        with urllib.request.urlopen(f"http://127.0.0.1:{mail_port}/api/v1/messages", timeout=3) as mail_response:
                            if mail_response.status == 200:
                                return fixture
            except Exception:
                time.sleep(1)
        raise RuntimeError("supplied identity fixture did not become ready within 120 seconds")
    except Exception:
        try:
            subprocess.run(command + ["logs", "--no-color"], env=env, stdout=(root / "failure.log").open("w"), stderr=subprocess.STDOUT, timeout=30)
            subprocess.run(command + ["down", "--volumes", "--remove-orphans"], env=env, capture_output=True, timeout=60)
        finally:
            raise


def stop_services(fixture, env):
    subprocess.run(fixture["services_compose"] + ["down", "--volumes", "--remove-orphans"], env=env, capture_output=True, timeout=60)
    shutil.rmtree(fixture["fixture_root"], ignore_errors=True)
