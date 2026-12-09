"""Convierte reglamentos y otras normas por artículos publicados en el DOF en PDF.

    python convertidores/dof_articulos.py ORIGINAL.pdf --clave CLAVE --fuente URL --publicacion AAAA-MM-DD
        [--ultima-reforma AAAA-MM-DD] [--tipo reglamento]

Sirve para la edición impresa del DOF y para compilaciones en PDF de la Secretaría
(texto vigente con "Última reforma publicada DOF ..."). Lee los renglones con
pdfplumber, quita cabeceras y números de página, rearma los párrafos y luego usa la
misma lógica del convertidor de Diputados (artículos, encabezados, transitorios),
con un perfil propio.

Los párrafos se rearman así: un renglón sigue al anterior si el anterior llegó al
margen derecho y el nuevo no empieza con "Artículo N", fracción, inciso, título,
capítulo, sección, TRANSITORIOS o un ordinal (PRIMERO...).
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402
import diputados_doc  # noqa: E402
import dof_pdf  # noqa: E402

RE_INICIO = re.compile(
    r"^(?:Art[íi]culo\s+\d|ART[ÍI]CULO\s+\d|[IVXL]{1,7}\.\s|[IVXL]{1,7}\.-|[a-zñ]\)\s|\d{1,2}\.\s|\d{1,2}\)\s"
    r"|T[ÍI]TULO\b|CAP[ÍI]TULO\b|Cap[íi]tulo\b|SECCI[ÓO]N\b|Secci[óo]n\b|TRANSITORIOS?\b"
    r"|(?:PRIMERO|SEGUNDO|TERCERO|CUARTO|QUINTO|SEXTO|S[ÉE]PTIMO|OCTAVO|NOVENO|D[ÉE]CIMO)\b)")
RE_NUM_PAGINA = re.compile(r"^\d{1,3}$|^P[áa]gina \d+ de \d+$")
RE_ARTICULO_SIN_PUNTO = re.compile(r"^((?:ART[ÍI]CULO|Art[íi]culo)\s+\d+(?:[o°º])?)\s+(?!(?:Bis|BIS|Ter|TER|Qu[aá]ter|QU[AÁ]TER)\b)(?=[A-ZÁÉÍÓÚ][a-záéíóú])")
MARGEN_LLENO = 25  # un renglón "llega al margen" si termina a menos de esto del margen derecho


def parrafos(renglones):
    """[(pagina, x0, texto, x1)] -> lista de párrafos (texto) con su página."""
    por_pagina = {}
    for r in renglones:
        por_pagina.setdefault(r[0], []).append(r)
    derecho = {p: dof_pdf.margen_derecho(v) for p, v in por_pagina.items()}
    izquierdo = {p: dof_pdf.margen_izquierdo(v) for p, v in por_pagina.items()}

    def centrado(r):
        return r[1] > izquierdo[r[0]] + 30 and r[3] < derecho[r[0]] - 30

    salida, previo = [], None
    for r in renglones:
        pagina, x0, texto, x1 = r
        lleno = previo is not None and previo[3] >= derecho[previo[0]] - MARGEN_LLENO
        # Nombre de capítulo partido en dos renglones centrados ("De las Comisiones" /
        # "de Seguridad y Salud"): el segundo sigue al primero.
        nombre_partido = (previo is not None and previo[0] == pagina and centrado(previo) and centrado(r)
                          and not RE_INICIO.match(previo[2]) and not RE_INICIO.match(texto)
                          and not previo[2].endswith((".", ":", ";")))
        if salida and (lleno or nombre_partido) and not RE_INICIO.match(texto):
            p = salida[-1]
            union = "" if p["texto"].endswith("-") and not p["texto"].endswith(" -") else " "
            p["texto"] += union + texto
        else:
            salida.append({"pagina": pagina, "texto": texto})
        previo = (pagina, x0, texto, x1)
    return salida


def leer(ruta):
    renglones = [r for r in dof_pdf.renglones_pdf(ruta) if not RE_NUM_PAGINA.match(r[2])]
    return parrafos(renglones)


def convertir(ruta, clave, fuente, publicacion, ultima_reforma, tipo_norma, emisor):
    ps = leer(ruta)
    crudas, avisos_lectura, sin_punto = [], [], set()
    for p in ps:
        # Errata frecuente: "ARTÍCULO 44 El Autotransportista..." sin punto tras el número.
        texto, n = RE_ARTICULO_SIN_PUNTO.subn(r"\1.- ", p["texto"])
        if n:
            sin_punto.add(len(crudas) + 1)
            avisos_lectura.append(f"se agregó el punto que falta tras «{texto[:14].strip()}» (página {p['pagina']})")
        crudas.append(texto)

    def cabecera(no_vacias):
        # El nombre es el primer renglón que empieza con el tipo de norma en mayúsculas
        # ("REGLAMENTO FEDERAL DE..."); si no lo hay, el primero.
        nombre = next((t for _, t in no_vacias[:40] if re.match(r"^REGLAMENTO\b", t) and t.isupper()),
                      no_vacias[0][1])
        return nombre.rstrip(". "), publicacion, ultima_reforma

    perfil = {
        "cabecera": cabecera,
        "ficha": {
            "fuente": {"emisor": emisor, "url": fuente, "formato": "pdf"},
            "convertidor": "dof_articulos",
            "nota": "linea_fuente es el número de párrafo rearmado del PDF",
        },
    }
    articulos, decretos, ficha, avisos, errores = diputados_doc.convertir(ruta, clave, fuente, tipo_norma, crudas, perfil)
    for a in articulos:
        if a["linea_fuente"] in sin_punto:
            a["anotaciones"].append("Nota del corpus: en el original falta el punto después del número "
                                    "del artículo; se agregó «.-» para separarlo del texto.")
    return articulos, decretos, ficha, avisos_lectura + avisos, errores


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original")
    ap.add_argument("--clave", required=True)
    ap.add_argument("--fuente", required=True)
    ap.add_argument("--publicacion", required=True, help="fecha DOF AAAA-MM-DD")
    ap.add_argument("--ultima-reforma", help="fecha DOF de la última reforma, si la hay")
    ap.add_argument("--tipo", default="reglamento", choices=["reglamento", "acuerdo", "decreto", "lineamientos"])
    ap.add_argument("--emisor", default="Diario Oficial de la Federación")
    args = ap.parse_args()
    articulos, decretos, ficha, avisos, errores = convertir(
        args.original, args.clave, args.fuente, args.publicacion, args.ultima_reforma, args.tipo, args.emisor)
    for a in avisos:
        print("AVISO:", a, file=sys.stderr)
    for e in errores:
        print("ERROR:", e, file=sys.stderr)
    if errores:
        sys.exit(1)
    ficha = comun.escribir_norma(args.clave, articulos, decretos, ficha)
    print(json.dumps(ficha, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
