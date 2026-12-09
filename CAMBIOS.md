# Historial de versiones

Las entradas nuevas van arriba.

## v6 (9-dic-2026)

Tanda 3b, segunda parte: dos NOM de SEMARNAT en PDF.

- NOM-054-SEMARNAT-1993 (incompatibilidad entre residuos peligrosos): 30 numerales y anexos. DOF 22-10-1993 (como NOM-CRP-003-ECOL/1993). El PDF es la compilación de SEMARNAT con la nomenclatura actualizada; no tiene transitorios (su vigencia está en el numeral 10). Las matrices de los anexos 2, 4 y 5 quedan aproximadas: ver el PDF.
- NOM-161-SEMARNAT-2011 (residuos de manejo especial sujetos a plan de manejo): 86 numerales y anexo, 5 transitorios. DOF 01-02-2013. El PDF trae también la NOM-162 (tortugas marinas), que no se carga.

Convertidor del DOF: corta el PDF donde empieza otra publicación; separa numerales pegados al texto ("5.3Ley"); quita rayas de separación; reconoce "Dada en" como cierre; une las tablas cuyo título se repite en la página siguiente; separa un numeral que empieza después de un renglón lleno terminado en punto. Con esto la NOM-003-SEGOB queda mejor partida (5.2 y 5.3 estaban dentro del 5.1) y se quitan rayas sueltas en la NOM-020 y la NOM-047. La NOM-052 sigue idéntica.

## v5 (9-dic-2026)

Tanda 3b, primera parte: dos reglamentos federales en PDF. Convertidor nuevo `convertidores/dof_articulos.py` (reutiliza el de Diputados con un perfil para PDF); sus casos se agregaron a `pruebas/test_dof_pdf.py`.

- Reg_FSST (Reglamento Federal de Seguridad y Salud en el Trabajo): 126 artículos, 7 transitorios. DOF 13-11-2014.
- Reg_TTMRP (Reglamento para el Transporte Terrestre de Materiales y Residuos Peligrosos): 140 artículos, 4 transitorios. DOF 07-04-1993; texto vigente con última reforma DOF 20-11-2012. El artículo 44 no lleva punto después del número en el original; se agregó y quedó nota.

No se cargó el PDF del Reglamento PLAFEST: es el decreto de reformas de 2014 (solo trae los artículos reformados, con "..." en los demás), no el texto completo del reglamento.

## v4 (9-dic-2026)

Tanda 3a: nueve NOM federales en PDF (DOF). Se cargan con `convertidores/dof_pdf.py`, que se ajustó para leerlas; prueba nueva `pruebas/test_dof_pdf.py`.

- NOM-003-SEGOB-2011 (Señales y avisos para protección civil; desde nov-2024 se llama NOM-003-SSPC-2011): 81 numerales y apéndices, 3 transitorios. DOF 23-12-2011.
- NOM-005-STPS-1998 (Manejo, transporte y almacenamiento de sustancias químicas peligrosas): 72 numerales y apéndices, 3 transitorios. DOF 02-02-1999.
- NOM-010-STPS-2014 (Agentes químicos contaminantes del ambiente laboral): 206 numerales y apéndices, 6 transitorios. DOF 28-04-2014.
- NOM-020-STPS-2011 (Recipientes sujetos a presión, criogénicos y calderas): 156 numerales y apéndices, 5 transitorios. DOF 27-12-2011.
- NOM-026-STPS-2008 (Colores y señales de seguridad e higiene, fluidos en tuberías): 91 numerales y apéndices, 3 transitorios. DOF 25-11-2008.
- NOM-047-SSA1-2011 (Índices biológicos de exposición): 176 numerales y apéndices; su vigencia está en el numeral 14 (no tiene transitorios). DOF 06-06-2012.
- NOM-182-SSA1-2010 (Etiquetado de nutrientes vegetales): 106 numerales; su vigencia está en el numeral 8.1 (no tiene transitorios). DOF 21-04-2011.
- NOM-002-SEMARNAT-1996 (descargas de aguas residuales a alcantarillado; el texto publicado dice NOM-002-ECOL-1996): 73 numerales y apéndices, 3 transitorios. DOF 03-06-1998.
- NOM-002-STPS-2010 (Prevención y protección contra incendios): 134 numerales y apéndices, 4 transitorios. DOF 09-12-2010.

Convertidor del DOF: quita las cabeceras de página de la edición impresa; arma párrafos con sangría de primera línea o francesa, midiendo los márgenes página por página (sirve para la impresión web, donde cambian); reconoce el índice aunque no tenga título; guarda apéndices y guías de referencia como registros propios. La NOM-052 sale idéntica a la de v1.

Pendiente (tanda 3b): NOM-001-SEMARNAT-2021 y NOM-018-STPS-2015 (los PDF traen el menú del sitio), NOM-002-SCT, NOM-054, NOM-161, listados, acuerdos y reglamentos en PDF.

## v3 (9-dic-2026)

Tanda 4: leyes del Estado de Durango (Congreso del Estado, .docx y PDF). Convertidor nuevo `convertidores/congreso_durango.py`, con su prueba `pruebas/test_durango.py`.

- DGO_LA (Ley de Agua para el Estado de Durango): 263 artículos, 14 transitorios y 12 decretos de reforma (0 registros derogados). Última reforma: P.O. 07-06-2026.
- DGO_LAHOTDU (Ley de Asentamientos Humanos, Ordenamiento Territorial y Desarrollo Urbano del Estado de Durango): 360 artículos, 9 transitorios y 2 decretos de reforma (0 registros derogados). Última reforma: P.O. 10-12-2023.
- DGO_LGAS (Ley de Gestión Ambiental Sustentable para el Estado de Durango): 190 artículos, 4 transitorios y 22 decretos de reforma (3 registros derogados). Última reforma: P.O. 29-10-2026.
- DGO_LHM (Ley de Hacienda para los Municipios del Estado de Durango): 196 artículos, 7 transitorios y 11 decretos de reforma (1 registros derogados). Última reforma: P.O. 07-06-2026.
- DGO_LJA (Ley de Justicia Administrativa del Estado de Durango): 256 artículos, 3 transitorios y 2 decretos de reforma (2 registros derogados). Última reforma: P.O. 26-05-2022.
- DGO_LPC (Ley de Protección Civil del Estado de Durango): 172 artículos, 9 transitorios y 5 decretos de reforma (0 registros derogados). Última reforma: P.O. 14-12-2025.
- DGO_LPGIR (Ley para la Prevención y Gestión Integral de Residuos del Estado de Durango): 145 artículos, 3 transitorios y 9 decretos de reforma (0 registros derogados). Última reforma: P.O. 29-10-2026.

Convertidor de Diputados: ahora acepta un "perfil" para reutilizar su lógica con otras fuentes (Durango). Con el perfil de Diputados el resultado es idéntico al de antes (se volvieron a convertir las 20 normas en .doc y salieron iguales). También reconoce "SÉXTO" como transitorio Sexto.

Durango, casos del original: errata "ARTÍCULO 10.." entre el 100 y el 102 en Protección Civil (se cargó como 101, con nota); nombres de capítulo partidos en varios renglones; fechas de decreto partidas; "DICEMBRE".

No se cargó la Ley de Hacienda del Estado de Durango: el original dice que fue abrogada por el Decreto 304 (P.O. 100, 14-dic-2025).

## v2 (27-nov-2026)

Tanda 1: leyes y reglamentos federales de la compilación de la Cámara de Diputados (.doc).

- LFT: 1266 artículos, 13 transitorios y 32 decretos de reforma (148 registros derogados). Última reforma: DOF 14-05-2026.
- CFF: 421 artículos, 11 transitorios y 76 decretos de reforma (84 registros derogados). Última reforma: DOF 09-04-2026.
- LAdua: 277 artículos, 0 transitorios y 41 decretos de reforma (16 registros derogados). Última reforma: DOF 23-10-2026.
- LAN: 215 artículos, 13 transitorios y 12 decretos de reforma (21 registros derogados). Última reforma: DOF 11-12-2025.
- LCE: 109 artículos, 4 transitorios y 7 decretos de reforma (1 registros derogados). Última reforma: DOF 01-05-2026.
- LGPC: 94 artículos, 13 transitorios y 9 decretos de reforma (1 registros derogados). Última reforma: DOF 21-12-2023.
- LGS: 733 artículos, 7 transitorios y 149 decretos de reforma (42 registros derogados). Última reforma: DOF 15-01-2026.
- LIVA: 80 artículos, 5 transitorios y 52 decretos de reforma (15 registros derogados). Última reforma: DOF 12-11-2021.
- LFSA: 177 artículos, 10 transitorios y 4 decretos de reforma (0 registros derogados). Última reforma: DOF 21-05-2024.
- LFCPQ: 31 artículos, 4 transitorios y 9 decretos de reforma (0 registros derogados). Última reforma: DOF 03-05-2023.
- Reg_CFF: 113 artículos, 7 transitorios y 0 decretos de reforma (0 registros derogados). Última reforma: DOF 02-04-2014.
- Reg_LAdua: 282 artículos, 6 transitorios y 8 decretos de reforma (10 registros derogados). Última reforma: DOF 23-02-2026.
- Reg_LAN: 202 artículos, 14 transitorios y 5 decretos de reforma (2 registros derogados). Última reforma: DOF 25-08-2014.
- Reg_LFCPrecQuim: 18 artículos, 1 transitorios y 0 decretos de reforma (0 registros derogados). Última reforma: DOF 15-09-1999.
- Reg_LFSA: 373 artículos, 8 transitorios y 0 decretos de reforma (0 registros derogados). Última reforma: DOF 21-05-2012.
- Reg_LGEEPA_MRETC: 32 artículos, 7 transitorios y 1 decretos de reforma (0 registros derogados). Última reforma: DOF 31-10-2014.
- Reg_LGPC: 114 artículos, 6 transitorios y 1 decretos de reforma (0 registros derogados). Última reforma: DOF 09-12-2015.
- Reg_LGS_MCSAEPS: 1356 artículos, 4 transitorios y 3 decretos de reforma (1014 registros derogados). Última reforma: DOF 28-12-2004.

Convertidor de Diputados: al cargar esta tanda la prueba de cobertura rechazó 13 normas y se ajustó el convertidor (sin tocar la prueba): ids con ordinal y letra ("1o.-A"), letra Ñ y letra con número ("174-L-1"), sufijos en minúscula ("bis") y con número pegado por guion ("268 Bis-1"), "Artículo. 88.", ordinales compuestos y "ÚNICA" en encabezados, nombres largos de encabezado, encabezados derogados, apartados con número romano, notas partidas en dos renglones y notas largas, firmas de cierre en minúscula, y fecha de encabezado con "Últimas reformas" o con "1º". Lo ya cargado (LGPGIR, su Reglamento y la NOM-052) quedó idéntico.

Pendientes de esta tanda: la Ley Federal de Derechos (LFD) no se cargó porque el archivo de la carpeta es de la reforma DOF 07-11-2025 y el índice de Diputados marca DOF 13-11-2026 ("En actualización"). La LIGIE queda para una tanda aparte.

## v1.2 (27-nov-2026)

- Consulta y verificador de citas (`herramientas/consulta.py`) para la skill de consulta, con su prueba. Sin cambios en el corpus.

## v1.1 (27-nov-2026)

- Vigilante semanal de las leyes y reglamentos federales (GitHub Actions), con su prueba de lectura de índices. Sin cambios en el corpus.

## v1 (26-nov-2026)

Primera publicación: estructura, convertidores, revisión automática y primera tanda.

- LGPGIR: 126 artículos, 13 transitorios y 15 decretos de reforma. Última reforma: DOF 19-01-2026.
- Reglamento de la LGPGIR: 164 artículos, 12 transitorios y 1 decreto de reforma. Última reforma: DOF 31-10-2014.
- NOM-052-SEMARNAT-2005: preámbulo, prefacio, 76 numerales, 3 transitorios, cierre, 9 tablas, listados, figura y anexo, y 705 renglones de listado con su clave. Publicada: DOF 23-06-2006.

Esta versión se corrigió antes de darse por buena, tras dos revisiones independientes: renglones de listado delimitados por los bordes de celda y cotejados celda por celda, signos que el PDF trae sin letra, notas al pie de los listados, cobertura total del original, ids de artículo probados contra el corpus de leyes federales y manifiesto de todos los archivos.
