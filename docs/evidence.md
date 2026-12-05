# Evidencias reproducibles

**Ejecución registrada (2026-12-05):** build Maven y suite nominal JUnit/MockMvc aprobados en un entorno de verificación aislado. El manifiesto SHA-256 de los 12 archivos fuente/configuración/pruebas coincide 12/12 con la copia local. La integración nominal entre servicios con Keycloak 26.8.2 está acreditada por separado. SonarQube y federación humana interactiva no se han ejecutado.

## Registro de ejecución

| Evidencia | Estado | Resultado / referencia |
| --- | --- | --- |
| Candidato reproducible | VERIFICADO | 12/12 archivos coinciden mediante SHA-256 con el manifiesto JSON. No se afirma un SHA Git. |
| JDK y Maven | VERIFICADO | Temurin 21.0.13.1, Maven 3.9.11, Spring Boot 4.1.0. |
| Compilación | PASS | `mvn -o -B -ntp clean verify`. |
| JUnit / MockMvc | PASS | 10 pruebas nominales, 0 fallos, 0 errores, 0 omitidas, 14,531 s de tiempo de suite. |
| JaCoCo 0.8.15 | GENERADO | 42/44 líneas (95,45 %), 2/2 ramas (100 %), 233/238 instrucciones (97,9 %), 22/23 métodos (95,65 %). |
| SonarQube | NO EJECUTADO | Sin Quality Gate ni resultados de análisis estático registrados. |
| Identidad de servicio OAuth 2.0 | PASS | Keycloak 26.8.2, 3/3 recorridos legítimos mediante HTTP loopback y JWT firmados, con issuer y audience validados. |
| Federación humana / SSO | NO EJECUTADA | El flujo client_credentials acredita identidad de servicio, no inicio de sesión interactivo. |
| Revisión independiente | PENDIENTE | Revisar matriz funcional, configuración y documentación contra implementación. |
| Publicación | NO AUTORIZADA AÚN | Proyecto privado hasta revisión del propietario. |

## Artefactos de verificación

- [Registro JSON y manifiesto SHA-256](evidence/java-access-control-evidence-20261205.json) (SHA-256: `e459feba68a6b0c5743b1b26172ccc9f8935630b0864cd724c2d95e968637e4b`).
- [Informe XML original de JaCoCo](evidence/java-access-control-jacoco-20261205.xml) (SHA-256: `c6f670a9a39eff09fa8d4fe234107d3b338f03a92980425282a4b6457120cd9d`).

- [Informe JSON de integración con Keycloak](evidence/java-access-control-oidc-evidence-20261205.json) (SHA-256: `a5dbd6d531b3ca609b3afa36be2e0ec92578a8206fc0076de0740b4e032b2dd3`). El hash del JAR coincide con el build nominal; los dos scripts de integración coinciden 2/2 con el manifiesto local. El laboratorio efímero fue limpiado y ambos puertos quedaron cerrados. No incluye tokens ni credenciales.

La suite prueba identidades ficticias autenticadas en MockMvc, el conversor de autoridades, los recorridos legítimos por rol y el conflicto por duplicidad de SKU. No certifica todos los aspectos de seguridad de la API. El JSON registra los nombres de las pruebas y las sumas de otros informes del build. La cifra de ramas se refiere exactamente a dos ramas instrumentadas, no a la totalidad de las decisiones de seguridad.

Los estados cambian únicamente al aportar resultados. No se infiere un Quality Gate, se trasladan resultados de otro proyecto ni se presentan dobles de prueba como integración externa real.

## Formato de acta para siguientes versiones

- Fecha, versión del candidato, SHA Git o digest del conjunto.
- Versiones efectivas del entorno/dependencias.
- Comando exacto, salida y tiempo.
- Pruebas únicas ejecutadas, aprobadas, fallidas y omitidas, sin dobles conteos.
- Modalidad: unitaria, MockMvc con identidad ficticia o integración con IdP de laboratorio.
- Informe de cobertura y alcance; métricas de SonarQube solo si existen y están verificadas.
- Limitaciones, pendientes, responsable de revisión y decisión.

## Checklist previo a publicación

- [ ] Repositorio y artefactos contienen exclusivamente contenido propio y de demostración.
- [ ] No hay credenciales, claves, tokens, configuraciones reales, datos personales o referencias privadas.
- [ ] Dependencias/licencias y versiones revisadas.
- [ ] Matriz de roles y API coincide con implementación y tests.
- [x] Build y suite verificados sobre candidato de 12 archivos fuente/configuración/pruebas con manifiesto coincidente.
- [x] JaCoCo y SonarQube diferenciados, resultados y limitaciones explicados.
- [x] La integración con IdP real de laboratorio se limita a client_credentials; no se promete federación humana, SSO ni OIDC completo.
- [ ] Los ejemplos corresponden exclusivamente a operaciones legítimas del inventario ficticio.
- [ ] El propietario autoriza explícitamente la publicación y su alcance.

No es una certificación de seguridad, auditoría de penetración ni garantía de aptitud para producción.
