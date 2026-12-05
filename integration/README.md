# Local identity-provider integration (optional)

This isolated lab is for a small, synthetic service-to-service demonstration, not human identity federation or production. It starts a disposable Keycloak 26.8.2 development container on loopback, imports a generated realm and issues legitimate client-credentials tokens to three distinct service accounts. The JWT resource server is configured with issuer and audience via its existing environment settings. No private employer data, fixed secrets or external identity provider.

Prerequisites: Docker, Python 3.10+, Java 21, already-built executable project JAR, available local ports 18080/18081, sufficient RAM. The image may need to be downloaded. Do not run while other work is memory constrained.

From the project root:

    mvn verify
    python integration/run_local_oidc.py --jar target/java-access-control-demo-0.1.0-SNAPSHOT.jar

Adjust the JAR file name to the actual artifact from Maven. The script generates fresh secrets and retains the fixture and logs only in a temporary directory. It does not print credentials or JWTs. It starts and removes its own dedicated container and process; no global Docker cleanup. The container uses development mode on HTTP loopback only. The script's three checks are nominal legitimate role journeys (list, create, summary).

Status (2026-12-05): the Linux native runner completed 3/3 legitimate service-account journeys with Keycloak 26.8.2. The sanitized evidence is in [the recorded integration report](../docs/evidence/java-access-control-oidc-evidence-20261205.json). Both loopback ports were closed and the temporary realm fixture was removed. The Docker runner is provided as an alternative; its execution is not evidenced by this native run. Successful runs demonstrate a real local OIDC issuer and signed access token validation using service accounts, not SSO, human federation or production security certification.

Official references:
- https://www.keycloak.org/getting-started/getting-started-docker
- https://www.keycloak.org/server/importExport
- https://www.keycloak.org/docs/26.8.1/server_admin/
- https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html

## Linux native alternative (no Docker)

Use a fresh dedicated extracted official Keycloak 26.8.2 distribution, outside the project. Requires Java 21 and Python 3.10+. Do not use an installed or shared Keycloak service.

    python integration/run_native_oidc.py --keycloak-home /path/to/keycloak-26.8.2 --jar target/java-access-control-demo-0.1.0-SNAPSHOT.jar

The runner verifies both ports are available, binds both processes to loopback, uses the in-memory dev database, imports an exclusive mode-0600 temporary realm file, deletes it once readiness is confirmed and cleans only its own process groups and generated fixture. It never prints token contents. The dedicated distribution is retained but no identity database is persisted. Development mode is not production.

Native installation: https://www.keycloak.org/getting-started/getting-started-zip
