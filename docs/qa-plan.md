# Plan de QA: control de acceso Java (demostración independiente)

Estado: 10/10 pruebas nominales aprobadas; véase el registro de evidencias. La integración de servicio separada obtuvo 3/3 con Keycloak efímero; no es federación humana. La demo
usa información ficticia; no se conecta a servicios externos ni se publica.
Las pruebas se ejecutan con Java 21 y Maven utilizando una aplicación Spring Boot
en modo MOCK y la cadena de filtros real configurada por Spring Security. MockMvc
representa una identidad previamente autenticada con el soporte JWT de test del
framework. El JwtDecoder se sustituye exclusivamente en el contexto de pruebas,
por lo que no se realiza discovery ni validación de firma en esta suite.

## Matriz funcional nominal

| Caso | Identidad ficticia | Operación ordinaria | Resultado esperado |
|---|---|---|---|
| AC-READ-01 | VIEWER | GET /api/inventory | 200, JSON array |
| AC-READ-02 | OPERATOR | GET /api/inventory | 200, JSON array |
| AC-READ-03 | ADMIN | GET /api/inventory | 200, JSON array |
| AC-WRITE-01 | OPERATOR | POST /api/inventory | 201, DTO de alta; consulta posterior visible para VIEWER |
| AC-WRITE-02 | ADMIN | POST /api/inventory | 201, DTO de alta; consulta posterior visible para VIEWER |
| INV-DUP-01 | OPERATOR | Alta inicial y nueva solicitud ordinaria con el mismo SKU | 409; el registro original conserva su cantidad de 3 |
| AC-SUMMARY-01 | ADMIN | Alta de ejemplo y GET /api/admin/summary | 200, resumen que incluye la cantidad registrada |
| AC-MAP-01 | VIEWER | Conversión de claim roles válido | ROLE_VIEWER |
| AC-MAP-02 | OPERATOR | Conversión de claim roles válido | ROLE_OPERATOR |
| AC-MAP-03 | ADMIN | Conversión de claim roles válido | ROLE_ADMIN |

## Contrato declarativo de permisos

El diseño previsto permite lectura de inventario a VIEWER, OPERATOR y ADMIN;
el alta corresponde a OPERATOR y ADMIN, y el resumen administrativo a ADMIN.
Las pruebas de la tabla demuestran el funcionamiento de los permisos legítimos
enumerados. No constituyen una certificación, un pentest ni una cobertura
exhaustiva de autenticación y autorización. Los tres casos AC-MAP ejercitan el converter real con un objeto de claims en memoria, sin emitir ni validar firmas. Los POST usan el soporte habitual de CSRF de MockMvc. Las identidades y los SKUs de
prueba son sintéticos.

## Criterio de cierre

1. Compilación, ejecución nominal (mvn test) y revisión del informe Surefire.
2. Generación de JaCoCo con mvn verify; registrar sólo cifras reales.
3. Verificar que la configuración de seguridad del producto coincide con la
   matriz. Registrar las limitaciones del contexto MOCK.
4. La integración de servicio client_credentials ya fue comprobada por separado (3/3). En una futura fase de identidad humana, cuando exista un entorno IdP aislado expresamente aprobado, ejecutar un
   inicio de sesión normal mediante el flujo Authorization Code con PKCE,
   con tres usuarios ficticios y clientes de laboratorio. Cada usuario emplea
   el token de acceso válido entregado por el IdP para sus operaciones legítimas
   de la tabla. Verificar issuer/audience estándar y documentar el resultado
   real de la integración sin conservar tokens ni credenciales. Esa prueba no se
   ha ejecutado y el flujo requiere configuración separada del IdP.
5. No publicar hasta la revisión del propietario.

Referencias del framework:
- [Pruebas OAuth2 con MockMvc](https://docs.spring.io/spring-security/reference/servlet/test/mockmvc/oauth2.html).
- [Pruebas de aplicaciones Spring Boot](https://docs.spring.io/spring-boot/reference/testing/spring-boot-applications.html).

