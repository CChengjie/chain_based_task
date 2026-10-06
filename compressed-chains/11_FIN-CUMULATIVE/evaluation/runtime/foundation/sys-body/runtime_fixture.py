"""Isolate the City's supplied services without changing product source."""
import copy
import json
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path


def start_services(episode, network, env, project, port_picker):
    import yaml
    root = Path(tempfile.mkdtemp(prefix="sys-city-runtime-"))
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
    # A required roles claim must exist too; staff claims are deliberately ignored
    # by the constituent projection, rather than skipping signed claim validation.
    resident["attributes"]["city_roles"] = ["service_agent"]
    realm["users"].append(resident)
    (root / "realm").mkdir()
    (root / "realm/city311-realm.json").write_text(json.dumps(realm))
    identity["volumes"] = [f"{root / 'realm'}:/opt/keycloak/data/import:ro"]
    config_path = root / "services.json"
    config_path.write_text(json.dumps(configuration))
    command = ["docker", "compose", "--project-name", project + "-city", "--env-file", str(episode / "runtime/compose.env"), "-f", str(config_path)]
    env.update(OIDC_ISSUER_URL=origin + "/realms/city311", SAML_METADATA_URL=origin + "/realms/city311/protocol/saml/descriptor")
    fixture = {"services_compose": command, "fixture_root": root,
               "mail_base_url": f"http://127.0.0.1:{mail_port}", "identity_origin": origin,
               "identity_user_passwords": {user["username"]: next((credential["value"] for credential in user.get("credentials", []) if credential.get("type") == "password" and isinstance(credential.get("value"), str)), "") for user in realm["users"]}}
    try:
        subprocess.run(command + ["up", "-d"], env=env, capture_output=True, text=True, check=True, timeout=180)
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{identity_port}/realms/city311/.well-known/openid-configuration", timeout=3) as response:
                    if response.status == 200:
                        return fixture
            except Exception:
                time.sleep(1)
        raise RuntimeError("supplied identity fixture did not become ready within 120 seconds")
    except Exception:
        stop_services(fixture, env)
        raise


def stop_services(fixture, env):
    try:
        subprocess.run(fixture["services_compose"] + ["down", "--volumes", "--remove-orphans"], env=env, capture_output=True, timeout=30)
    finally:
        shutil.rmtree(fixture["fixture_root"], ignore_errors=True)
