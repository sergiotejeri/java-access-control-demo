# SDD — Java Access Control Demo

**Versión de especificación:** 1.0, 2026-12-05. Estado: build y suite nominal aprobados; integración entre servicios con Keycloak 26.8.2 (3/3). Véase evidencia; SonarQube y federación humana pendientes.

## Objetivo y límites

Construir una API REST Java de inventario ficticio donde la identidad autenticada y el permiso de cada rol se modelen de forma explícita utilizando Spring Security, sin criptografía propia. El proyecto acredita conocimiento técnico mediante código y validaciones reproducibles, no experiencia retrospectiva en empresas. Se excluyen exposición a Internet, datos de clientes, persistencia real, credenciales, pagos, sistemas externos, explotación y auditorías ofensivas.

## Requisitos

| ID | Requisito |
| --- | --- |
| AC-01 | Baseline Java 21, Spring Boot 4.1.0, build Maven y dependencias Spring Security versionadas por el POM. |
| AC-02 | API como Resource Server OAuth 2.0 para access tokens JWT procedentes de un emisor configurado. Sin contraseñas o tokens en repositorio. |
| AC-03 | Lectura de inventario accesible a VIEWER, OPERATOR y ADMIN. |
| AC-04 | Creación de un elemento ficticio accesible a OPERATOR y ADMIN; el contrato no concede esta capacidad a VIEWER. |
| AC-05 | Consulta del resumen administrativo exclusiva de ADMIN. |
| AC-06 | DTO y lógica de inventario separados del mecanismo de identidad, con entradas y estado ficticios. SKU de 3 a 32 caracteres (mayúsculas, número o guion); nombre no vacío de hasta 100; cantidad entera 0..10000. Lista ordenada por SKU, creación 201, SKU repetido 409. |
| AC-07 | La política de acceso reside en backend; la configuración debe tratar como privadas las operaciones no contempladas. |
| AC-08 | Suite automatizada nominal JUnit/MockMvc, reporte JaCoCo reproducible y preparación para análisis estático SonarQube autorizado. |
| AC-09 | Registro de versiones, comando, resultado real, recuento único de pruebas, informe de cobertura y limitaciones. |
| AC-10 | Si se configura posteriormente una integración de laboratorio con IdP, demostrar un flujo legítimo con cuentas ficticias y tokens emitidos normalmente; no sustituir por tokens MockMvc ni afirmar federación real si no se ejecutó. |

## Diseño de aceptación

| ID | Evidencia mínima para cerrar |
| --- | --- |
| AC-01 | Versiones JDK/Maven y build correcto registrado. |
| AC-02 | Código/configuración revisados: valida identidad del emisor con librerías estándar, admite configuración externa y no incluye claves o tokens. La verificación criptográfica real queda aparte si solamente se usan dobles. |
| AC-03 | Una comprobación nominal por rol autorizado de lectura con inventario sintético. |
| AC-04 | Comprobaciones nominales de creación con OPERATOR y ADMIN; matriz declarativa de capacidades revisada. |
| AC-05 | Consulta nominal de resumen con ADMIN; matriz declarativa de capacidades revisada. |
| AC-06 | Diseño de capas y DTO revisados; los datos de ejemplo son sintéticos. |
| AC-07 | Revisión del mecanismo declarativo de autorización y de las reglas de acceso, sin realizar pruebas de ataque. |
| AC-08 | Resultados de tests y JaCoCo obtenidos; SonarQube se declara pendiente si no se ejecuta. Se reflejan líneas, ramas y alcance exactos sin forzar una cifra. |
| AC-09 | Evidencia fechada ligada al SHA/versión del código y de los informes; no se contarán revalidaciones como nuevos casos. |
| AC-10 | IdP de laboratorio autorizado, configuración externa, observación de flujo legítimo de emisión y validación, roles autenticados y resultados sanitizados. Evidencia obtenida para client_credentials: 3/3 recorridos legítimos con Keycloak efímero; no incluye federación humana. |

## Trabajo y responsabilidades

1. Ingeniería: baseline y contratos REST, lógica ficticia, configuración de Resource Server y RBAC.
2. QA: casos nominales independientes por rol, verificación funcional de las operaciones, evidencia y limitaciones.
3. Documentación: especificación, arquitectura, matriz y guía reproducible.
4. Coordinación: revisión conjunta, build, análisis estático autorizado, comprobación de alcance y decisión de publicación explícita.
5. Fase independiente opcional: integración real de identidad en laboratorio con cuentas ficticias y pruebas legítimas, sin exponer la API.

**Criterio de cierre:** no presentar el proyecto como terminado ni publicarlo hasta completar y revisar la evidencia de build y QA del candidato. Las comprobaciones con dobles se rotulan como tales. Una cobertura alta no demuestra autenticación federada, seguridad completa ni preparación para producción.
