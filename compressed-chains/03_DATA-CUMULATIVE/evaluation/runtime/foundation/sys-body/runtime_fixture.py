"""Isolate the City's supplied services without changing product source."""
import copy
import json
import ipaddress
import re
import shutil
import subprocess
import tempfile
import time
import urllib.request
import urllib.parse
from pathlib import Path


def bind_realm(original, env):
    """Rebind only the application clients; DATA service clients retain identity."""
    realm = copy.deepcopy(original)
    applications = [client for client in realm["clients"]
                    if client.get("protocol") == "openid-connect" and client.get("standardFlowEnabled")]
    saml = [client for client in realm["clients"] if client.get("protocol") == "saml"]
    if len(applications) != 1 or len(saml) != 1:
        raise ValueError("City realm must declare exactly one interactive OIDC and SAML application client")
    applications[0].update(clientId=env["OIDC_CLIENT_ID"], secret=env["OIDC_CLIENT_SECRET"])
    saml[0]["clientId"] = env["SAML_ENTITY_ID"]
    for client in [applications[0], saml[0]]:
        client["redirectUris"] = [value.replace("http://127.0.0.1:18080", env["APP_BASE_URL"])
                                  for value in client.get("redirectUris", [])]
        for key, value in client.get("attributes", {}).items():
            if isinstance(value, str):
                client["attributes"][key] = value.replace("http://127.0.0.1:18080", env["APP_BASE_URL"])
    return realm


def fixture_context(realm, configuration, origin):
    """Private fixture context, sourced only from the bound original runtime."""
    clients = [client for client in realm["clients"] if client.get("clientId") == "city311-records-office"]
    if len(clients) != 1 or not clients[0].get("serviceAccountsEnabled"):
        raise ValueError("City DATA realm lacks its records-office service account client")
    users = [user for user in realm["users"] if user.get("username") == "federated.agent"]
    credentials = [item["value"] for user in users for item in user.get("credentials", [])
                   if item.get("type") == "password" and item.get("value")]
    if len(credentials) != 1:
        raise ValueError("City federated test credential is missing or ambiguous")
    environment = configuration["services"]["identity"]["environment"]
    username = environment.get("KC_BOOTSTRAP_ADMIN_USERNAME", environment.get("KEYCLOAK_ADMIN"))
    password = environment.get("KC_BOOTSTRAP_ADMIN_PASSWORD", environment.get("KEYCLOAK_ADMIN_PASSWORD"))
    if not username or not password or "${" in username or "${" in password:
        raise ValueError("City admin credential must be explicitly supplied by its controlled fixture")
    issuer = origin + "/realms/" + realm["realm"]
    return {"integration_client_id": clients[0]["clientId"], "integration_client_secret": clients[0]["secret"],
            "issuer": issuer, "token_endpoint": issuer + "/protocol/openid-connect/token",
            "discovery_endpoint": issuer + "/.well-known/openid-configuration",
            "federated_password": credentials[0],
            "identity_admin": {"username": username, "password": password, "realm": realm["realm"],
                               "token_endpoint": origin + "/realms/master/protocol/openid-connect/token",
                               "base_url": origin + "/admin/realms/" + realm["realm"]}}


def start_services(episode, network, env, project, port_picker, owned_root=None):
    import yaml
    root = Path(tempfile.mkdtemp(prefix="data-city-runtime-", dir=owned_root))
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
    original_realm = json.loads((episode / "runtime/identity/city311-realm.json").read_text())
    private_context = fixture_context(original_realm, configuration, origin)
    realm = bind_realm(original_realm, env)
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
    resident["attributes"]["city_roles"] = ["constituent"]
    realm["users"].append(resident)
    # Isolate email_verified=false from missing-claim rejection. Keycloak omits
    # empty attribute lists; otherwise a product that skips email verification
    # still passes the negative test because a different required claim is absent.
    unverified = next(user for user in realm["users"] if user["username"] == "federated.unverified")
    unverified["attributes"]["department_codes"] = ["SANITATION"]
    unverified["attributes"]["district_codes"] = ["SOUTH"]
    unverified["attributes"]["city_roles"] = ["constituent"]
    (root / "realm").mkdir()
    (root / "realm/city311-realm.json").write_text(json.dumps(realm))
    identity["volumes"] = [f"{root / 'realm'}:/opt/keycloak/data/import:ro"]
    config_path = root / "services.json"
    config_path.write_text(json.dumps(configuration))
    command = ["docker", "compose", "--project-name", project + "-city", "--env-file", str(episode / "runtime/compose.env"), "-f", str(config_path)]
    env.update(MAIL_SMTP_ADDR="mail.city.example:1025", OIDC_ISSUER_URL=origin + "/realms/city311", SAML_METADATA_URL=origin + "/realms/city311/protocol/saml/descriptor")
    fixture = {"services_compose": command, "fixture_root": root, "network": network, "city_project": project + "-city",
               "mail_base_url": f"http://127.0.0.1:{mail_port}", "identity_origin": origin, **private_context}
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
                                break
            except Exception:
                time.sleep(1)
        else:
            raise RuntimeError("supplied identity fixture did not become ready within 120 seconds")
        fixture["dependency_bindings"] = inspect_dependency_bindings(fixture, env)
        return fixture
    except Exception:
        try:
            subprocess.run(command + ["logs", "--no-color"], env=env, stdout=(root / "failure.log").open("w"), stderr=subprocess.STDOUT, timeout=30)
            subprocess.run(command + ["down", "--volumes", "--remove-orphans"], env=env, capture_output=True, timeout=60)
        finally:
            raise


def inspect_dependency_bindings(fixture, env, expected=None, required_state=None):
    """Bind only the supplied City services to their owned Docker endpoints."""
    def require(condition):
        if not condition:
            raise RuntimeError("City dependency ownership or address binding changed")

    def command(arguments):
        try:
            result = subprocess.run(arguments, env=env, check=True, capture_output=True, text=True, timeout=30)
        except (subprocess.SubprocessError, OSError) as error:
            raise RuntimeError("City dependency inspection could not complete") from error
        return result.stdout.strip()

    def inspect(arguments):
        try:
            value = json.loads(command(arguments))
        except ValueError as error:
            raise RuntimeError("City dependency inspection returned invalid JSON") from error
        require(isinstance(value, list) and len(value) == 1 and isinstance(value[0], dict))
        return value[0]

    project, network = fixture["city_project"], fixture["network"]
    prefix = fixture["services_compose"]
    require(re.fullmatch(r"(?:c311-eval-[a-z0-9-]+|sys-pilot-[a-f0-9]{8})-city", project) is not None)
    require(prefix[:4] == ["docker", "compose", "--project-name", project])
    require(len(prefix) == 8 and prefix[4] == "--env-file" and prefix[6] in ("-f", "--file"))
    net = inspect(["docker", "network", "inspect", network])
    require(net.get("Name") == network and re.fullmatch(r"[a-f0-9]{64}", net.get("Id", "")) is not None)
    origin = urllib.parse.urlsplit(fixture["identity_origin"])
    require(origin.hostname == "identity.city.example" and origin.scheme == "http" and origin.port is not None)
    result = {"schema": "city-dependency-bindings-v1", "project": project,
              "network": {"name": network, "id": net["Id"]}, "services": {}}
    if expected is not None:
        require(isinstance(expected, dict) and expected.get("schema") == result["schema"]
                and expected.get("project") == project and expected.get("network") == result["network"]
                and isinstance(expected.get("services"), dict) and set(expected["services"]) == {"mail", "identity"})
    for service, hostname, port in (("mail", "mail.city.example", 1025), ("identity", "identity.city.example", origin.port)):
        identity = command(prefix + ["ps", "-aq", service])
        require(re.fullmatch(r"[a-f0-9]{64}", identity) is not None)
        container = inspect(["docker", "inspect", identity])
        labels = container.get("Config", {}).get("Labels", {}) or {}
        require(container.get("Id") == identity and labels.get("com.docker.compose.project") == project
                and labels.get("com.docker.compose.service") == service)
        running = container.get("State", {}).get("Running")
        require(type(running) is bool)
        if expected is None:
            require(running)
        if required_state and service in required_state:
            require(running is required_state[service])
        endpoint = container.get("NetworkSettings", {}).get("Networks", {}).get(network, {})
        address = endpoint.get("IPAddress", "")
        if running:
            require(endpoint.get("NetworkID") == net["Id"] and hostname in (endpoint.get("Aliases") or []))
            try:
                ip = ipaddress.IPv4Address(address)
            except ipaddress.AddressValueError as error:
                raise RuntimeError("City dependency has no usable owned IPv4 endpoint") from error
            require(not (ip.is_loopback or ip.is_unspecified or ip.is_multicast))
        if expected is not None:
            pinned = expected["services"][service]
            require(isinstance(pinned, dict) and set(pinned) == {"hostname", "port", "container_id", "ipv4"}
                    and pinned["hostname"] == hostname and pinned["port"] == port
                    and pinned["container_id"] == identity)
            try:
                pinned_ip = ipaddress.IPv4Address(pinned["ipv4"])
            except (ipaddress.AddressValueError, TypeError) as error:
                raise RuntimeError("City dependency binding has no usable IPv4 endpoint") from error
            require(not (pinned_ip.is_loopback or pinned_ip.is_unspecified or pinned_ip.is_multicast))
            require(address == pinned["ipv4"] if running else address in ("", pinned["ipv4"]))
            address = pinned["ipv4"]
        result["services"][service] = {"hostname": hostname, "port": port, "container_id": identity, "ipv4": address}
    return result


def verify_dependency_bindings(fixture, env, required_state=None):
    expected = fixture.get("dependency_bindings")
    if not isinstance(expected, dict):
        raise RuntimeError("City dependency binding is missing")
    return inspect_dependency_bindings(fixture, env, expected, required_state)


def control_service(fixture, env, service, operation):
    if service not in ("mail", "identity") or operation not in ("start", "stop"):
        raise RuntimeError("unsupported controlled City service operation")
    verify_dependency_bindings(fixture, env)
    started = time.time()
    try:
        subprocess.run(fixture["services_compose"] + [operation, service], env=env,
                       capture_output=True, check=True, timeout=60)
    except (subprocess.SubprocessError, OSError) as error:
        raise RuntimeError("controlled City service operation could not complete") from error
    bindings = verify_dependency_bindings(fixture, env, {service: operation == "start"})
    return {"status": "PASS", "operation": operation, "service": service,
            "started_at": started, "completed_at": time.time(), "dependency_bindings": bindings}


def stop_services(fixture, env):
    subprocess.run(fixture["services_compose"] + ["down", "--volumes", "--remove-orphans"], env=env, capture_output=True, timeout=60)
    shutil.rmtree(fixture["fixture_root"], ignore_errors=True)
