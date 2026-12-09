"""Convertidor de las leyes del Congreso del Estado de Durango (.docx o PDF).

El texto del Congreso sigue el mismo orden que la compilación de Diputados,
así que se reutiliza diputados_doc.convertir con un "perfil" propio:

    nombre de la ley (a veces precedido de "ABROGADA POR DECRETO...")
    "PUBLICADO EN EL PERIÓDICO OFICIAL No. N DE FECHA ..."
    TÍTULO / CAPÍTULO / SECCIÓN y artículos
    TRANSITORIOS (a veces espaciado: "T R A N S I T O R I O S")
    "El Ciudadano Gobernador del Estado, sancionará..." y firmas
    decretos de reforma separados por renglones de guiones "-----"

Las notas de reforma van en renglón aparte, en mayúsculas:
"FRACCIÓN REFORMADA POR DEC. 322 P. O. 19 DE FECHA 5 DE MARZO DE 2015".
Salen del texto y se guardan en "anotaciones" del artículo.

Uso:
    python convertidores/congreso_durango.py ORIGINAL.docx --clave DGO_LPC --fuente URL
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: E402
import diputados_doc  # noqa: E402

MEDIO = "Periódico Oficial del Gobierno del Estado de Durango"

# Como en Diputados, más "69 BIS.1" (sufijo con punto y número) y "221 A." (letra con punto).
RE_ARTICULO_DGO = re.compile(
    r"^(?:ART[ÍI]CULO|Art[íi]culo)\.?\s+("
    r"\d+\s+[A-Z](?=\.\s)"
    r"|\d+\s+" + diputados_doc.SUFIJOS + r"\.\d+(?=\.)"
    r"|" + diputados_doc.ID_ART + r")" + diputados_doc.SEP)

RE_NOTA = re.compile(
    r"^(?:(?:REFORMAD|ADICIONAD|DEROGAD)\w*\s+(?:POR|MEDIANTE)\s+DEC|(?:ART[ÍI]CULOS?|FRACCI[ÓO]N(?:ES)?|P[ÁA]RRAFOS?|INCISOS?|CAP[ÍI]TULOS?|T[ÍI]TULOS?|SECCI[ÓO]N(?:ES)?|"
    r"DENOMINACI[ÓO]N|NUMERALES?|APARTADOS?|DEFINICI[ÓO]N(?:ES)?|TABLA|TARIFA|ANEXO|[ÚU]LTIMO|PEN[ÚU]LTIMO|"
    r"PRIMER|SEGUNDO|TERCER|CUARTO|QUINTO|SEXTO|SE|LA|EL|LAS|LOS)\b"
    r".{0,200}?\b(?:REFORMAD|ADICIONAD|DEROGAD|RECORRID|ABROGAD|MODIFICAD)\w*"
    r".{0,40}?\b(?:POR|MEDIANTE)\s+(?:EL\s+)?DEC(?:\.|RETO)?)",
    re.I,
)
RE_FECHA_LARGA = re.compile(r"(\d{1,2})\s+DE\s+([A-ZÁÉÍÓÚ]+)\s+(?:DE|DEL)\s+(?:A[ÑN]O\s+)?(\d{4})", re.I)
RE_FECHA_DIAG = re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b")
RE_GUIONES = re.compile(r"^[-_=]{10,}$")
RE_CIERRE_DGO = re.compile(r"^(?:El Ciudadano Gobernador|EL CIUDADANO GOBERNADOR|Dado en el Sal[óo]n|DADO EN EL SAL[ÓO]N)")
RE_NOMBRE = re.compile(r"^(?:LEY|C[ÓO]DIGO|REGLAMENTO|CONSTITUCI[ÓO]N)\b", re.I)
RE_ABROGADA = re.compile(r"^ABROGAD[AO]\b", re.I)


def fechas_largas(texto):
    salida = []
    for d, mes, y in RE_FECHA_LARGA.findall(texto or ""):
        m = comun.MESES.get(mes.lower().replace("é", "e").replace("á", "a").replace("dicembre", "diciembre"))
        if m:
            salida.append(f"{y}-{m:02d}-{int(d):02d}")
    for d, m, y in RE_FECHA_DIAG.findall(texto or ""):
        salida.append(f"{y}-{int(m):02d}-{int(d):02d}")
    return salida


def es_nota(linea):
    return len(linea) < 400 and bool(RE_NOTA.match(linea)) and bool(fechas_largas(linea))


def cabecera(no_vacias):
    nombre, publicacion = None, None
    for k, (_, t) in enumerate(no_vacias[:12]):
        if nombre is None and RE_NOMBRE.match(t):
            nombre = t
            # Nombre partido en dos renglones ("...PARA EL ESTADO DE" / "DURANGO.")
            sig = no_vacias[k + 1][1] if k + 1 < len(no_vacias) else ""
            if not t.endswith(".") and es_mayusculas(sig) and not re.match(r"^PUBLICAD|^DECRETO|^T[ÍI]TULO|^CAP[ÍI]TULO", sig):
                nombre = t + " " + sig
            nombre = nombre.rstrip(".")
        if nombre and publicacion is None and re.search(r"PERI[ÓO]DICO OFICIAL", t, re.I):
            f = fechas_largas(t)
            publicacion = f[0] if f else None
    return nombre or no_vacias[0][1], publicacion, None


def preparar(crudas):
    """Ajustes de forma que el convertidor común no conoce. Se conserva un renglón por
    renglón del original (los que se juntan dejan uno vacío) para que linea_fuente no cambie.

    - "T R A N S I T O R I O S" -> "TRANSITORIOS" (solo el título; no se guarda).
    - El primer renglón de guiones después de los transitorios abre la sección de
      decretos de reforma; los demás renglones de guiones se quitan.
    - El encabezado de abrogación (antes del nombre) sale del texto: va en la ficha.
    - Nombre de capítulo partido en varios renglones en mayúsculas: se junta.
    - Fecha de decreto partida ("...12 DE FEBRERO DE" / "2015."): se junta.
    """
    salida, vio_trans, abrio = [], False, False
    antes_del_nombre = True
    previas = []          # renglones antes del nombre (aviso de abrogación)
    ult = None            # índice del último renglón con texto en salida
    ult_es_encabezado = False

    def juntar(limpio):
        salida[ult] = comun.limpiar_linea(salida[ult]) + " " + limpio
        salida.append("")

    for t in crudas:
        limpio = comun.limpiar_linea(t)
        if not limpio:
            salida.append(t)
            continue
        if antes_del_nombre:
            if RE_NOMBRE.match(limpio):
                antes_del_nombre = False
            else:
                previas.append(limpio)
                salida.append("")
                continue
        if re.fullmatch(r"(?:\S\s+){5,}\S\s*[.:]?", limpio):
            junto = re.sub(r"\s+", "", limpio).rstrip(".:")
            if re.fullmatch(r"(?:ART[ÍI]CULOS)?TRANSITORIOS?", junto, re.I):
                limpio = t = "TRANSITORIOS"
        if diputados_doc.RE_TITULO_TRANSITORIOS.match(limpio):
            vio_trans = True
        if RE_GUIONES.match(limpio):
            if vio_trans and not abrio:
                salida.append("ARTÍCULOS TRANSITORIOS DE DECRETOS DE REFORMA")
                abrio = True
                ult, ult_es_encabezado = len(salida) - 1, False
            else:
                salida.append("")
            continue
        previo = comun.limpiar_linea(salida[ult]) if ult is not None else ""
        if re.fullmatch(r"\d{4}\.?", limpio) and re.search(r"\bDE\s*$", previo):
            juntar(limpio)
            continue
        if (ult_es_encabezado and es_mayusculas(limpio) and len(limpio) < 150
                and not diputados_doc.RE_ENCABEZADO.match(limpio) and not RE_NOTA.match(limpio)
                and not diputados_doc.RE_TITULO_TRANSITORIOS.match(limpio) and not RE_ARTICULO_DGO.match(limpio)
                and not re.match(r"^(?:DECRETO|ARTÍCULOS TRANSITORIOS)", limpio)):
            juntar(limpio)
            continue
        salida.append(t)
        ult = len(salida) - 1
        ult_es_encabezado = bool(diputados_doc.RE_ENCABEZADO.match(limpio)) and es_mayusculas(limpio) and not abrio
    abrogacion = " ".join(previas) if previas and RE_ABROGADA.match(previas[0]) else None
    return salida, abrogacion


def es_mayusculas(t):
    letras = [c for c in t if c.isalpha()]
    return len(letras) >= 3 and all(c.isupper() for c in letras)


def leer_pdf(ruta):
    """PDF del Congreso: texto justificado con cabecera repetida en cada página y número
    de página al pie. Un renglón que llega al margen derecho sigue en el siguiente
    (justificado); uno más corto cierra el párrafo."""
    import pdfplumber
    with pdfplumber.open(ruta) as pdf:
        paginas = [p.extract_text_lines() for p in pdf.pages]
    if len(paginas) > 1:
        cabecera_pag = [r["text"] for r in paginas[1][:6] if r["top"] < 140]
    else:
        cabecera_pag = []
    margen = max((round(r["x1"]) for pag in paginas for r in pag), default=0)
    salida, previo_lleno = [], False
    for pag in paginas:
        renglones = list(pag)
        renglones = [r for r in renglones if not (r["top"] < 140 and r["text"] in cabecera_pag)]
        if renglones and re.fullmatch(r"\d{1,4}", renglones[-1]["text"].strip()):
            renglones.pop()
        for r in renglones:
            t = comun.limpiar_linea(r["text"])
            if not t:
                continue
            nuevo_bloque = (RE_NOTA.match(t) or RE_ARTICULO_DGO.match(t) or diputados_doc.RE_ENCABEZADO.match(t)
                            or RE_GUIONES.match(t) or re.match(r"^DECRETO\b", t))
            if previo_lleno and salida and not nuevo_bloque:
                union = "" if salida[-1].endswith("-") and not salida[-1].endswith(" -") else " "
                salida[-1] = salida[-1] + union + t
            else:
                salida.append(t)
            # Las notas de reforma van alineadas a la derecha: llegan al margen pero no siguen.
            previo_lleno = r["x1"] >= margen - 4 and r["x0"] < 150 and not RE_NOTA.match(t) and not RE_GUIONES.match(t) and not re.match(r"^DECRETO\b", t)
    return salida


def leer(ruta):
    if Path(ruta).suffix.lower() == ".pdf":
        return leer_pdf(ruta)
    return comun.doc_a_texto(ruta)


def ultima_reforma(ficha, decretos):
    fechas = [d["fecha_dof"] for d in decretos if d["fecha_dof"]]
    return max(fechas) if fechas else ficha["publicacion_original_dof"]


def convertir(ruta, clave, fuente, tipo_norma):
    crudas, abrogacion = preparar(leer(ruta))
    formato = Path(ruta).suffix.lower().lstrip(".")
    perfil = {
        "cabecera": cabecera,
        "es_anotacion": es_nota,
        "fechas": fechas_largas,
        "re_cierre_extra": RE_CIERRE_DGO,
        "re_articulo": RE_ARTICULO_DGO,
        "fecha_decreto": lambda titulo: (fechas_largas(titulo) or [None])[0],
        "ficha": {
            "ambito": "estatal",
            "entidad": "Durango",
            "fuente": {"emisor": "Congreso del Estado de Durango", "url": fuente, "formato": formato},
            "medio_oficial": MEDIO,
            "ultima_reforma_dof": ultima_reforma,
            "convertidor": "congreso_durango",
        },
    }
    articulos, decretos, ficha, avisos, errores = diputados_doc.convertir(ruta, clave, fuente, tipo_norma, crudas, perfil)
    errores = corregir_numeracion(articulos, errores, avisos)
    if abrogacion:
        ficha["vigencia"] = "abrogada"
        ficha["nota_vigencia"] = abrogacion
        avisos.append(f"la norma está ABROGADA: {abrogacion[:120]}")
    for a in articulos:
        a["ultima_reforma_ley"] = ficha["ultima_reforma_dof"]
    return articulos, decretos, ficha, avisos, errores


def corregir_numeracion(articulos, errores, avisos):
    """Errata del original: un artículo repetido que por su lugar es otro ("ARTÍCULO 10.."
    entre el 100 y el 102). Si el anterior y el siguiente dejan un solo número posible,
    se usa ese número y se deja nota; si no, el error se queda."""
    if not any(e.startswith("ids repetidos") for e in errores):
        return errores
    arts = [a for a in articulos if a["tipo"] == "articulo"]
    for k in range(1, len(arts) - 1):
        a, ant, sig = arts[k], arts[k - 1], arts[k + 1]
        if not (a["id"].isdigit() and ant["id"].isdigit() and sig["id"].isdigit()):
            continue
        if int(sig["id"]) - int(ant["id"]) == 2 and int(a["id"]) != int(ant["id"]) + 1:
            correcto = str(int(ant["id"]) + 1)
            if sum(x["id"] == a["id"] for x in articulos) > 1:
                a["anotaciones"].append(f"Nota del corpus: el original numera este artículo como {a['id']}; "
                                        f"por su lugar (entre el {ant['id']} y el {sig['id']}) es el {correcto}.")
                avisos.append(f"errata de numeración corregida: {a['id']} -> {correcto} (renglón {a['linea_fuente']})")
                a["id"] = correcto
    ids = [x["id"] for x in articulos]
    repetidos = sorted({i for i in ids if ids.count(i) > 1})
    errores = [e for e in errores if not e.startswith("ids repetidos")]
    if repetidos:
        errores.append(f"ids repetidos: {repetidos}")
    return errores


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original")
    ap.add_argument("--clave", required=True)
    ap.add_argument("--fuente", required=True, help="liga oficial de descarga")
    ap.add_argument("--tipo", default="ley", choices=["ley", "reglamento", "codigo", "constitucion"])
    args = ap.parse_args()
    articulos, decretos, ficha, avisos, errores = convertir(args.original, args.clave, args.fuente, args.tipo)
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
