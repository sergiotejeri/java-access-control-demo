# Java Access Control Demo

Demostración técnica independiente de autenticación y autorización de una API REST Java. El dominio es un inventario ficticio: permite revisar cómo se separa la identidad del usuario de las reglas de negocio y comprobar permisos de forma reproducible.

**Estado (2026-12-05):** Maven clean verify aprobado; 10/10 pruebas nominales JUnit/MockMvc sin fallos, errores ni omisiones. JaCoCo 0.8.15: 42/44 líneas (95,45 %), 2/2 ramas (100 %), 233/238 instrucciones (97,9 %), 22/23 métodos (95,65 %). Los 12 archivos del manifiesto de fuentes, configuración y pruebas coinciden con la copia local. Integración de laboratorio con Keycloak 26.8.2 y JWT firmados: 3/3 recorridos nominales entre servicios (OAuth 2.0 client_credentials). SonarQube y federación humana interactiva no se han ejecutado. Véase [evidencias](docs/evidence.md).

No contiene código de clientes o empleadores, información personal, credenciales, cuentas reales ni una configuración lista para producción.

## Pila técnica

- Java 21, Spring Boot 4.1.0 y Spring Security (versiones gestionadas por el POM).
- OAuth 2.0 Resource Server con access tokens JWT emitidos por un proveedor de identidad configurado.
- Autorización basada en roles (RBAC), con permisos explícitos por operación.
- JUnit y Spring MVC Test / MockMvc; cobertura mediante JaCoCo; análisis estático SonarQube pendiente.
- Maven para compilación y validación reproducibles. Las versiones efectivas están en `pom.xml`.

## Contrato funcional

| Operación REST | VIEWER | OPERATOR | ADMIN |
| --- | :---: | :---: | :---: |
| `GET /api/inventory` | Sí | Sí | Sí |
| `POST /api/inventory` | No | Sí | Sí |
| `GET /api/admin/summary` | No | No | Sí |

El inventario comienza vacío y vive en memoria durante la ejecución. La consulta devuelve una lista de objetos `{sku,name,quantity}` ordenada por SKU. La creación recibe el mismo DTO y devuelve 201; el SKU duplicado es un conflicto funcional (409). El resumen administrativo contiene `{itemCount,totalQuantity}`.

El acceso a la API depende de la identidad autenticada y las autoridades que resuelve Spring Security en el servidor. Un rol superior no es una cuenta administrativa universal: la capacidad se define por cada operación de este catálogo ficticio.

## Revisar y verificar localmente

Requisitos: JDK 21 y Maven compatible con el POM. La suite nominal es local y no requiere credenciales ni proveedores de identidad. La integración opcional de laboratorio constituye una prueba separada.

```powershell
java -version
mvn -version
mvn clean verify
```

El primer comando acredita la versión; el segundo, la herramienta de build; el último compila, ejecuta la suite configurada y genera los artefactos previstos. Si hay dependencias no disponibles, errores o pruebas omitidas, se registran en lugar de afirmar una validación.

- Pruebas: directorio `target/surefire-reports` cuando Surefire se ejecuta.
- Cobertura JaCoCo: `target/site/jacoco` cuando el informe esté configurado y generado.
- Análisis SonarQube: ejecutar únicamente contra una instancia autorizada (p. ej. local), con la configuración/versiones fijadas en el POM y credenciales inyectadas fuera del repositorio. No ejecutar escáneres contra servicios ajenos ni publicar código privado.

En una instalación de laboratorio, la aplicación se vincula a `127.0.0.1:8080`. Configurar `ACCESS_DEMO_ISSUER_URI` con el emisor de laboratorio autorizado (el valor por defecto, `https://issuer.example.invalid`, es deliberadamente ficticio), y `ACCESS_DEMO_AUDIENCE` para la audiencia del recurso (por defecto, `access-demo-api`). El contrato de roles espera el claim `roles`, cuyos valores de catálogo son VIEWER, OPERATOR y ADMIN; Spring Security los representa con el prefijo `ROLE_`. La API no emite tokens ni implementa un login.

El escenario entre servicios fue verificado con Keycloak 26.8.2 efímero en loopback: VIEWER consulta inventario, OPERATOR registra un elemento, ADMIN consulta el resumen (3/3). Spring Resource Server validó los JWT firmados, el emisor y la audiencia. Consulta [laboratorio de integración](integration/README.md). No se comparten tokens ni secretos; no se ha validado login interactivo, federación humana ni SSO. Un test MockMvc con identidad simulada verifica el comportamiento de autorización de la aplicación, pero **no demuestra** emisión de tokens, descubrimiento, validación de firma ni autenticación federada extremo a extremo.

## Documentación

- [Especificación SDD y criterios de aceptación](docs/spec.md).
- [Arquitectura y decisiones](docs/architecture.md).
- [Plan de QA](docs/qa-plan.md).
- [Registro de evidencias](docs/evidence.md).

## Referencias técnicas

- [Spring Security: OAuth 2.0 Resource Server JWT](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html).
- [Spring Security: pruebas OAuth 2.0 con MockMvc](https://docs.spring.io/spring-security/reference/servlet/test/mockmvc/oauth2.html).
- [JaCoCo: plugin Maven](https://www.jacoco.org/jacoco/trunk/doc/maven.html).

Este repositorio es una demostración actual, no una copia de un proyecto profesional confidencial ni una auditoría o certificación de seguridad.
