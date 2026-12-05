# Arquitectura y decisiones técnicas

## Contexto

La demo es un Resource Server: recibe solicitudes de un cliente legítimo autenticado mediante un servidor de autorización externo. No implementa un formulario de login ni un emisor propio de identidad; no almacena contraseñas. Las cuentas, roles y objetos del inventario representan un escenario ficticio.

```mermaid
flowchart LR
    A[Cliente de laboratorio] -->|Flujo legítimo de identidad| I[IdP de laboratorio]
    I -->|Access token JWT| A
    A -->|Solicitud REST autenticada| S[Spring Security Resource Server]
    S -->|Identidad y autoridades reconocidas| P[Política RBAC]
    P -->|Operación permitida| C[Controlador REST]
    C --> D[Lógica de inventario ficticio]
```

Se verificaron tres operaciones legítimas con Keycloak 26.8.2 efímero en loopback, mediante OAuth 2.0 client_credentials y JWT firmados. La ruta de pruebas MockMvc usa una identidad simulada dentro del entorno de test y se considera evidencia distinta. No se ejecutó federación humana ni SSO.

## Límites de responsabilidad

- **Identidad**: el servidor de autorización autentica al cliente de servicio y emite tokens. En el laboratorio, la librería estándar del Resource Server validó JWT firmados, emisor y audiencia.
- **Autorización**: las autoridades reconocidas se convierten en permisos evaluados por Spring Security para cada método y ruta. La configuración de identidad no se confunde con autorización. La matriz de roles está en la especificación.
- **API REST**: recibe y valida los datos de negocio mediante DTO. No asume que el cliente ha aplicado los controles de acceso.
- **Dominio**: representa el inventario ficticio y el cálculo del resumen. No procesa credenciales. No se afirma persistencia o separación multiempresa sin una implementación y pruebas específicas.
- **Pruebas**: JUnit/MockMvc valida las operaciones con identidades legítimas de prueba; JaCoCo observa ejecución del código, SonarQube inspecciona aspectos estáticos. Son mecanismos complementarios, no certificados.

## Decisiones arquitectónicas

| ADR | Decisión | Razón y alternativa |
| --- | --- | --- |
| 01 | Librerías estándar Spring Security y OAuth 2.0 Resource Server. | Evitar implementar validación criptográfica o emisión de identidad propia; el proveedor de identidad se configura fuera de la demo. |
| 02 | Matriz RBAC explícita y autorizaciones backend. | Modelo pequeño y revisable; no requiere atributos complejos ni asignaciones de acceso en frontend. |
| 03 | Dominio de inventario ficticio independiente de identidad. | Enfocar la demostración en la separación de responsabilidades; no incorporar datos, proveedores o bases de terceros. |
| 04 | Dos niveles de comprobación separados. | MockMvc permite una comprobación rápida de comportamiento; la integración legítima con un IdP aislado requiere evidencia separada. |
| 05 | Resultados reproducibles y calidad observada. | Registrar build, cobertura y análisis estático con su alcance exacto; no convertir un resultado nominal en una evaluación global de seguridad. |

## Consideraciones para revisión

La configuración de un emisor y un JWT no acredita por sí sola OpenID Connect, federación de identidad ni SSO de usuarios reales; OAuth 2.0 y OIDC tienen responsabilidades distintas. La configuración acordada usa `ACCESS_DEMO_ISSUER_URI` (valor ficticio por defecto `https://issuer.example.invalid`), `ACCESS_DEMO_AUDIENCE` (valor por defecto `access-demo-api`) y el claim `roles` con valores VIEWER, OPERATOR y ADMIN, convertidos a autoridades Spring con prefijo `ROLE_`. El servicio se vincula a `127.0.0.1:8080`; el emisor real de laboratorio debe seleccionarse explícitamente. Los valores por defecto son el contrato de configuración; el ensayo separado usó un emisor Keycloak local efímero y audiencia configurada, sin guardar credenciales. Las claves y valores sensibles no forman parte del repositorio. Los registros y reportes no deben contener tokens ni identificadores sensibles.

Fuera del objetivo de este laboratorio quedarían políticas empresariales de identidad, gestión de sesiones de clientes, protección operativa, revisión independiente más amplia, observabilidad, recuperación, privacidad y controles de despliegue. Se evaluarían antes de una puesta en producción, no como parte de una demostración nominal.
