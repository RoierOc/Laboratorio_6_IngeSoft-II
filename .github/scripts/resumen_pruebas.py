"""Escribe en el resumen de la ejecución de GitHub Actions las pruebas y la cobertura.

Lee los reportes que ya produce Maven (Surefire y JaCoCo) y agrega una tabla en
Markdown al archivo indicado por GITHUB_STEP_SUMMARY. Fuera de Actions imprime
el resumen en la salida estándar.
"""

import glob
import os
import sys
import xml.etree.ElementTree as ET

SUREFIRE = "target/surefire-reports/TEST-*.xml"
JACOCO = "target/site/jacoco/jacoco.xml"
POM = "pom.xml"
NS_POM = {"m": "http://maven.apache.org/POM/4.0.0"}


def resumir_pruebas():
    totales = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    tiempo = 0.0
    fallidas = []
    archivos = sorted(glob.glob(SUREFIRE))
    for archivo in archivos:
        suite = ET.parse(archivo).getroot()
        for clave in totales:
            totales[clave] += int(suite.get(clave, 0))
        tiempo += float(suite.get("time", 0))
        for caso in suite.iter("testcase"):
            problema = caso.find("failure")
            if problema is None:
                problema = caso.find("error")
            if problema is not None:
                mensaje = (problema.get("message") or problema.get("type") or "").strip()
                mensaje = mensaje.splitlines()[0] if mensaje else ""
                clase = caso.get("classname", "").rsplit(".", 1)[-1]
                fallidas.append((f"{clase}.{caso.get('name')}", mensaje))
    return archivos, totales, tiempo, fallidas


def resumir_cobertura():
    if not os.path.exists(JACOCO):
        return None
    reporte = ET.parse(JACOCO).getroot()
    # El contador LINE hijo directo de <report> es el total del proyecto.
    for contador in reporte.findall("counter"):
        if contador.get("type") == "LINE":
            cubiertas = int(contador.get("covered"))
            total = cubiertas + int(contador.get("missed"))
            return cubiertas, total
    return None


def minimo_exigido():
    try:
        valor = ET.parse(POM).getroot().find("m:properties/m:jacoco.minimum", NS_POM)
        return float(valor.text) if valor is not None else None
    except (ET.ParseError, OSError, ValueError):
        return None


def escapar(texto):
    return texto.replace("|", "\\|")


def construir_resumen(titulo):
    lineas = [f"## {titulo}", ""]

    archivos, t, tiempo, fallidas = resumir_pruebas()
    if not archivos:
        lineas += ["⚠️ No se encontraron reportes de Surefire: las pruebas no llegaron a ejecutarse.", ""]
    else:
        malas = t["failures"] + t["errors"]
        aprobadas = t["tests"] - malas - t["skipped"]
        estado = "✅" if malas == 0 else "❌"
        lineas += [
            "| Pruebas | Aprobadas | Fallidas | Errores | Omitidas | Tiempo |",
            "|---:|---:|---:|---:|---:|---:|",
            f"| {estado} {t['tests']} | {aprobadas} | {t['failures']} | {t['errors']} "
            f"| {t['skipped']} | {tiempo:.1f} s |",
            "",
        ]
        if fallidas:
            lineas += ["### Pruebas que fallaron", "", "| Prueba | Mensaje |", "|---|---|"]
            lineas += [f"| `{nombre}` | {escapar(mensaje)} |" for nombre, mensaje in fallidas]
            lineas.append("")

    cobertura = resumir_cobertura()
    if cobertura is None:
        lineas += ["⚠️ No se encontró el reporte de JaCoCo.", ""]
    else:
        cubiertas, total = cobertura
        porcentaje = 100 * cubiertas / total if total else 0.0
        minimo = minimo_exigido()
        if minimo is None:
            lineas.append(f"**Cobertura de líneas:** {porcentaje:.1f} % ({cubiertas}/{total})")
        else:
            estado = "✅" if porcentaje >= 100 * minimo else "❌"
            lineas.append(
                f"**Cobertura de líneas:** {estado} {porcentaje:.1f} % ({cubiertas}/{total}), "
                f"mínimo exigido {100 * minimo:.0f} %"
            )
        lineas.append("")

    return "\n".join(lineas)


def main():
    titulo = sys.argv[1] if len(sys.argv) > 1 else "Resultados de las pruebas"
    resumen = construir_resumen(titulo)
    destino = os.environ.get("GITHUB_STEP_SUMMARY")
    if destino:
        with open(destino, "a", encoding="utf-8") as salida:
            salida.write(resumen + "\n")
    else:
        print(resumen)


if __name__ == "__main__":
    main()
