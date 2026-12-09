"""Prueba del convertidor del Congreso de Durango con un texto inventado que reúne los casos difíciles.

    python pruebas/test_durango.py
"""
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "convertidores"))
import congreso_durango as cd  # noqa: E402

TEXTO = """ABROGADA POR DECRETO No. 9 DE LA LXX LEGISLATURA,
PUBLICADO EN EL PERIÓDICO OFICIAL N° 1
DE FECHA 3 DE ENERO DE 2026.
LEY DE PRUEBA DEL ESTADO DE DURANGO.
PUBLICADO EN EL PERIÓDICO OFICIAL No. 2 DE FECHA 7/07/2005. DECRETO 111, LXIII LEGISLATURA
TÍTULO PRIMERO
DISPOSICIONES GENERALES
CAPÍTULO I
DE LOS SERVICIOS DE AGUA, ALCANTARILLADO
Y SANEAMIENTO
ARTÍCULO 1.- Primer artículo.
FRACCIÓN REFORMADA POR DEC. 322 P. O. 19 DE FECHA 5 DE MARZO DE 2015
ARTÍCULO 2. Segundo.
REFORMADO POR DEC. 125, P.O. 42 DE 26 DE MAYO DE 2022.
ARTÍCULO 2 BIS.1. Bis con punto y número.
ARTÍCULO 3 A. Artículo con letra.
ARTÍCULO 4. Derogado
ARTÍCULO 5. Quinto.
ARTÍCULO 5.. Errata: por su lugar es el 6.
ARTÍCULO 7. Séptimo.
A R T Í C U L O S T R A N S I T O R I O S
PRIMERO. Entra en vigor.
SÉXTO. Ordinal con acento de más.
El Ciudadano Gobernador del Estado, sancionará, promulgará y dispondrá se publique, circule y observe.
DIP. FULANO, PRESIDENTE. RÚBRICAS.
-----------------------------------------------------------------------
DECRETO 95, LXVI LEGISLATURA, PERIODICO OFICIAL No. 13 DE FECHA 12 DE FEBRERO DE
2015.
ARTÍCULO ÚNICO. Se reforma el artículo 1.
-----------------------------------------------------------------------
DECRETO 58, LXVIII LEGISLATURA, PERIODICO OFICIAL No. 42 EXTRAORDINARIO DE FECHA 25 DE DICEMBRE DE 2018.
ARTÍCULO ÚNICO. Se reforma el artículo 2.
"""


def main():
    cd.leer = lambda ruta: TEXTO.splitlines()
    with tempfile.NamedTemporaryFile(suffix=".docx") as f:
        arts, decs, ficha, avisos, errores = cd.convertir(f.name, "DGO_PRUEBA", "url", "ley")
    fallas = []

    def esperar(cond, msg):
        if not cond:
            fallas.append(msg)

    ids = [a["id"] for a in arts]
    por_id = {a["id"]: a for a in arts}
    esperar(not errores, f"errores: {errores}")
    esperar(ficha["nombre"] == "LEY DE PRUEBA DEL ESTADO DE DURANGO", f"nombre: {ficha['nombre']}")
    esperar(ficha["publicacion_original_dof"] == "2005-07-07", f"publicación: {ficha['publicacion_original_dof']}")
    esperar(ficha["ultima_reforma_dof"] == "2018-12-25", f"última reforma: {ficha['ultima_reforma_dof']}")
    esperar(ficha.get("vigencia") == "abrogada", "no marcó la abrogación")
    esperar(ficha["ambito"] == "estatal" and ficha["convertidor"] == "congreso_durango", "ámbito o convertidor")
    esperar(ids == ["1", "2", "2 Bis 1", "3 A", "4", "5", "6", "7", "Transitorio Primero", "Transitorio Sexto"], f"ids: {ids}")
    esperar("Y SANEAMIENTO" in por_id["1"]["ubicacion"], f"capítulo partido: {por_id['1']['ubicacion']}")
    esperar(por_id["1"]["ultima_reforma_articulo"] == "2015-03-05", "nota de reforma del 1")
    esperar(por_id["2"]["anotaciones"] and "REFORMADO POR DEC. 125" in por_id["2"]["anotaciones"][0], "nota que empieza con REFORMADO")
    esperar(por_id["4"]["estado"] == "derogado", "derogado")
    esperar(any("Nota del corpus" in n for n in por_id["6"]["anotaciones"]), "errata sin nota")
    esperar("Gobernador" not in por_id["Transitorio Sexto"]["texto"], "firma pegada al transitorio")
    esperar([d["fecha_dof"] for d in decs] == ["2015-02-12", "2018-12-25"], f"decretos: {[d['fecha_dof'] for d in decs]}")
    esperar(all("ABROGADA" not in a["texto"] for a in arts), "el encabezado de abrogación quedó en el texto")
    if fallas:
        print("FALLAS:")
        for x in fallas:
            print(" -", x)
        sys.exit(1)
    print("Prueba del convertidor de Durango correcta.")


if __name__ == "__main__":
    main()
