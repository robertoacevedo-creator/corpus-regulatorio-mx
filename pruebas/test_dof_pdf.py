"""Prueba de las piezas del convertidor del DOF que no necesitan un PDF.

    python pruebas/test_dof_pdf.py

Cubre los casos de la tanda 3: cabeceras de la edición impresa del DOF, párrafos
con sangría de primera línea y con sangría francesa, apéndices y guías con sus
variantes de escritura, y el cierre "Sufragio Efectivo".
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "convertidores"))
import dof_articulos as da  # noqa: E402
import dof_pdf as d  # noqa: E402

fallas = []


def revisa(nombre, obtenido, esperado):
    if obtenido != esperado:
        fallas.append(f"{nombre}: se esperaba {esperado!r} y salió {obtenido!r}")


# Cabeceras de página de la edición impresa
revisa("cabecera par", d.es_cabecera_dof("(Primera Sección) DIARIO OFICIAL Martes 2 de febrero de 1999"), True)
revisa("cabecera non", d.es_cabecera_dof("Martes 2 de febrero de 1999 DIARIO OFICIAL (Primera Sección) 3"), True)
revisa("texto que cita el DOF", d.es_cabecera_dof(
    "publicada en el DIARIO OFICIAL de la Federación el martes 2 de febrero de 1999, que establece las "
    "condiciones de seguridad e higiene para el manejo de sustancias químicas peligrosas en los centros"), False)

# Sangría de primera línea: el párrafo empieza más adentro y sigue en el margen
R = 500  # margen derecho
primera = [
    (1, 90, "5.1 Primer párrafo que llega hasta el margen derecho de la página y", R),
    (1, 70, "sigue aquí en el margen izquierdo hasta el final del renglón completo", R),
    (1, 70, "y termina corto.", 200),
    (1, 90, "5.2 Segundo párrafo, también largo, que llega al margen derecho y luego", R),
    (1, 70, "termina.", 150),
]
revisa("sangría de primera línea", [p["texto"][:3] for p in d.parrafos(primera)], ["5.1", "5.2"])

# Sangría francesa: el numeral va en el margen y lo demás más adentro
francesa = [
    (1, 70, "6.1 Numeral en el margen con texto que llega hasta el margen derecho y", R),
    (1, 95, "continúa con sangría francesa hasta llegar al margen derecho otra vez", R),
    (1, 95, "y termina corto.", 220),
    (1, 70, "6.2 Siguiente numeral que también es largo y llega al margen derecho y", R),
    (1, 95, "termina.", 150),
]
revisa("sangría francesa", [p["texto"][:3] for p in d.parrafos(francesa)], ["6.1", "6.2"])

# Renglón corto sin punto: sigue el párrafo; con numeral: empieza otro
corto = [
    (1, 70, "7.1 Texto que llega al margen derecho de la página para medir bien el", R),
    (1, 70, "margen y luego queda corto sin punto", 300),
    (1, 70, "porque el renglón siguiente sigue la frase.", 300),
    (1, 70, "7.2 Nuevo numeral.", 200),
]
revisa("renglón corto", [p["texto"][:3] for p in d.parrafos(corto)], ["7.1", "7.2"])

# Apéndices y guías: lo que sí es encabezado y lo que solo lo menciona
for texto, esperado in [
    ("APÉNDICE NORMATIVO A", "Apéndice normativo A"),
    ("GUÍA DE REFERENCIA I", "Guía de referencia I"),
    ('Apéndice Normativo "A" Tabla 1', "Apéndice normativo A"),
    ("Guía de referencia II Recomendaciones", "Guía de referencia II"),
    ("ANEXO 1", "Anexo 1"),
]:
    m = d.RE_APENDICE.match(texto)
    revisa(f"apéndice {texto!r}", d.id_apendice(m, []) if m else None, esperado)
for texto in ["Apéndice I de esta Norma", "Anexo 2 del presente Acuerdo", "Guía para el patrón"]:
    revisa(f"mención {texto!r}", bool(d.RE_APENDICE.match(texto)), False)

# El mismo apéndice dos veces lleva número de orden
m = d.RE_APENDICE.match("APÉNDICE A")
revisa("apéndice repetido", d.id_apendice(m, [{"id": "Apéndice A", "tipo": "anexo"}]), "Apéndice A (2)")

# Cierres
revisa("cierre Sufragio", d.es_cierre("Sufragio Efectivo. No Reelección."), True)
revisa("cierre México", d.es_cierre("México, D.F., a 6 de enero de 2011.- El Comisionado"), True)
revisa("no es cierre", d.es_cierre("Mexicano el que se publique"), False)

# Sin sangría: renglón lleno que termina en punto y numeral nuevo al margen
plano = [
    (1, 24, "7. SANCIONES", 115),
    (1, 24, "El incumplimiento a las disposiciones de esta norma será sancionado conforme", R),
    (1, 24, "a la Ley y demás ordenamientos jurídicos aplicables, de acuerdo con lo que", R),
    (1, 24, "disponga la autoridad competente y su reglamento en la materia que aplique.", R - 30),
    (1, 24, "8. BIBLIOGRAFÍA", 131),
]
revisa("sin sangría", [p["texto"][:2] for p in d.parrafos(plano)], ["7.", "8."])

# Numeral pegado al texto y otra publicación en el mismo PDF
revisa("numeral pegado", d.RE_NUMERAL_PEGADO.sub(r"\1 ", "5.3Ley"), "5.3 Ley")
revisa("numeral pegado mayúsculas", d.RE_NUMERAL_PEGADO.sub(r"\1 ", "4.DEFINICIONES"), "4. DEFINICIONES")
revisa("numeral con espacio", d.RE_NUMERAL_PEGADO.sub(r"\1 ", "4.1 Incompatibilidad"), "4.1 Incompatibilidad")
revisa("otra publicación", bool(d.RE_OTRA_PUBLICACION.match("______ NORMA Oficial Mexicana NOM-162-SEMARNAT-2012, Que")), True)
revisa("no es otra publicación", bool(d.RE_OTRA_PUBLICACION.match("Norma Oficial Mexicana NOM-052 citada")), False)

# Reglamentos por artículos (dof_articulos): renglón lleno sigue; artículo, fracción o
# inciso empiezan párrafo; nombre de capítulo partido en dos renglones centrados se une.
reglamento = [
    (1, 270, "Capítulo Primero", 342),
    (1, 235, "Comisión Consultiva Nacional de", 377),
    (1, 238, "Seguridad y Salud en el Trabajo", 374),
    (1, 99, "Artículo 1. El presente Reglamento es de orden público e interés social y de", R),
    (1, 85, "observancia general.", 166),
    (1, 99, "Artículo 2. Para efectos de este Reglamento se entenderá por algo largo que", R),
    (1, 85, "I. Primera fracción;", 200),
    (1, 85, "a) Inciso que también es largo y llega hasta el margen derecho de la hoja y", R),
    (1, 85, "sigue aquí.", 150),
    (1, 85, "TRANSITORIOS", 150),
]
revisa("reglamento", [p["texto"] for p in da.parrafos(reglamento)], [
    "Capítulo Primero",
    "Comisión Consultiva Nacional de Seguridad y Salud en el Trabajo",
    "Artículo 1. El presente Reglamento es de orden público e interés social y de observancia general.",
    "Artículo 2. Para efectos de este Reglamento se entenderá por algo largo que",
    "I. Primera fracción;",
    "a) Inciso que también es largo y llega hasta el margen derecho de la hoja y sigue aquí.",
    "TRANSITORIOS",
])
revisa("artículo sin punto", da.RE_ARTICULO_SIN_PUNTO.sub(r"\1.- ", "ARTÍCULO 44 El Autotransportista"),
       "ARTÍCULO 44.- El Autotransportista")
revisa("artículo Bis sin punto", da.RE_ARTICULO_SIN_PUNTO.sub(r"\1.- ", "ARTÍCULO 57 Bis.- Los"), "ARTÍCULO 57 Bis.- Los")

if fallas:
    print("\n".join(fallas))
    sys.exit(1)
print("OK: convertidores del DOF (NOM y reglamentos)")
