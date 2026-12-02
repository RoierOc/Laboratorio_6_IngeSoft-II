# Prestamos-grupo-cualquiera

[![CI](https://github.com/RoierOc/Laboratorio_6_IngeSoft-II/actions/workflows/ci.yml/badge.svg)](https://github.com/RoierOc/Laboratorio_6_IngeSoft-II/actions/workflows/ci.yml)

Laboratorio 6 de Ingeniería de Software II. Requiere JDK 17 o superior.

| Pieza | Herramienta |
|---|---|
| Pruebas | JUnit Jupiter |
| Dobles | Mockito |
| HTTP y JSON | Java HttpClient y Jackson |
| Servidor HTTP de prueba | HttpServer del JDK, en localhost |
| Cobertura de líneas | JaCoCo |

Desde PowerShell, en la raíz del proyecto:

```powershell
.\mvnw.cmd -B verify
```

Desde Linux o macOS, en la raíz del proyecto:

```bash
./mvnw -B verify
```

La fase verify exige al menos 80 % de cobertura de líneas en el proyecto. El reporte HTML se genera en `target/site/jacoco/index.html`.
