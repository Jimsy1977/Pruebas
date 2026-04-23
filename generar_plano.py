"""
Generador de Plano de Ubicación para Nuevo Suministro Eléctrico
Coordenadas: Lat -8.15817022 / Lon -79.01352704
"""
import ezdxf
from ezdxf import colors
from ezdxf.enums import TextEntityAlignment
import math

# ── Parámetros del proyecto ──────────────────────────────────────────────────
LAT       = -8.15817022
LON       = -79.01352704
ESCALA    = "1:500"
PROPIETARIO = "SOLICITANTE"
DIRECCION   = "Coordenadas: " + f"{abs(LAT):.6f}°S / {abs(LON):.6f}°O"
DISTRITO    = "Trujillo"
PROVINCIA   = "Trujillo"
DEPARTAMENTO= "La Libertad"
FECHA       = "Abril 2026"

# ── Dimensiones referenciales del lote (m) ──────────────────────────────────
FRENTE = 10.0
FONDO  = 20.0

# ── Crear documento DXF ────────────────────────────────────────────────────
doc = ezdxf.new("R2010")
doc.header["$INSUNITS"] = 6   # metros
doc.header["$LUNITS"]   = 2   # decimal
doc.header["$LUPREC"]   = 2

msp = doc.modelspace()

# ── Capas ──────────────────────────────────────────────────────────────────
def add_layer(name, color, ltype="Continuous", lw=25):
    doc.layers.add(name, color=color, linetype=ltype, lineweight=lw)

doc.linetypes.add("DASHED2", pattern=[2.5, -1.25])

add_layer("TERRENO",        colors.YELLOW,      lw=50)
add_layer("CONSTRUCCION",   colors.CYAN,        lw=35)
add_layer("VIAS",           7,                  lw=25)   # blanco/negro
add_layer("ELECTRICIDAD",   colors.RED,         lw=35)
add_layer("COTAS",          colors.GREEN,       lw=18)
add_layer("TEXTO",          7,                  lw=18)
add_layer("TITULO",         7,                  lw=25)
add_layer("NORTE",          colors.YELLOW,      lw=25)
add_layer("EJES",           colors.MAGENTA,     lw=18)
add_layer("LINDEROS",       colors.YELLOW,      lw=50)

# ──────────────────────────────────────────────────────────────────────────
# COORDENADAS BASE DEL DIBUJO
# ──────────────────────────────────────────────────────────────────────────
# Origen del lote en el plano
LX, LY = 40.0, 60.0          # esquina inferior-izquierda del lote

# Calle al frente (al sur del lote)
CALLE_W = LX - 20.0
CALLE_E = LX + FRENTE + 20.0
CALLE_Y_INF = LY - 8.0
CALLE_Y_SUP = LY

# Veredas
VEREDA_H = 1.5

# ──────────────────────────────────────────────────────────────────────────
# 1. VÍAS Y MANZANA
# ──────────────────────────────────────────────────────────────────────────
# Calzada
msp.add_lwpolyline(
    [(CALLE_W, CALLE_Y_INF), (CALLE_E, CALLE_Y_INF),
     (CALLE_E, CALLE_Y_SUP), (CALLE_W, CALLE_Y_SUP)],
    close=True, dxfattribs={"layer": "VIAS", "color": 8}
)
# Vereda (acera)
msp.add_lwpolyline(
    [(CALLE_W, CALLE_Y_SUP - VEREDA_H),
     (CALLE_E, CALLE_Y_SUP - VEREDA_H),
     (CALLE_E, CALLE_Y_SUP),
     (CALLE_W, CALLE_Y_SUP)],
    close=True,
    dxfattribs={"layer": "VIAS", "color": 251}
)
# Hatch vereda
hatch_vereda = msp.add_hatch(dxfattribs={"layer": "VIAS", "color": 251})
hatch_vereda.set_pattern_fill("ANSI31", scale=0.15, angle=0)
hatch_vereda.paths.add_polyline_path(
    [(CALLE_W, CALLE_Y_SUP - VEREDA_H),
     (CALLE_E, CALLE_Y_SUP - VEREDA_H),
     (CALLE_E, CALLE_Y_SUP),
     (CALLE_W, CALLE_Y_SUP)],
    is_closed=True
)

# Hatch calzada
hatch_calzada = msp.add_hatch(dxfattribs={"layer": "VIAS", "color": 9})
hatch_calzada.set_pattern_fill("ANSI31", scale=0.3, angle=45)
hatch_calzada.paths.add_polyline_path(
    [(CALLE_W, CALLE_Y_INF),
     (CALLE_E, CALLE_Y_INF),
     (CALLE_E, CALLE_Y_SUP - VEREDA_H),
     (CALLE_W, CALLE_Y_SUP - VEREDA_H)],
    is_closed=True
)

# Línea central de calle
msp.add_line(
    (CALLE_W, (CALLE_Y_INF + CALLE_Y_SUP - VEREDA_H) / 2),
    (CALLE_E, (CALLE_Y_INF + CALLE_Y_SUP - VEREDA_H) / 2),
    dxfattribs={"layer": "VIAS", "color": colors.YELLOW, "linetype": "DASHED2"}
)

# Nombre de la vía
msp.add_text(
    "AV. / CALLE (REFERENCIAL)",
    dxfattribs={"layer": "TEXTO", "height": 0.6, "color": 7}
).set_placement(
    ((CALLE_W + CALLE_E) / 2, (CALLE_Y_INF + CALLE_Y_SUP) / 2 - 0.3),
    align=TextEntityAlignment.MIDDLE_CENTER
)

# Manzana vecina (norte del lote)
msp.add_lwpolyline(
    [(CALLE_W, LY + FONDO),
     (CALLE_E, LY + FONDO),
     (CALLE_E, LY + FONDO + 25),
     (CALLE_W, LY + FONDO + 25)],
    close=True, dxfattribs={"layer": "VIAS", "color": 8}
)
msp.add_text(
    "MANZANA COLINDANTE",
    dxfattribs={"layer": "TEXTO", "height": 0.6, "color": 8}
).set_placement(
    ((CALLE_W + CALLE_E) / 2, LY + FONDO + 12.5),
    align=TextEntityAlignment.MIDDLE_CENTER
)

# Manzana vecina lado izq
msp.add_lwpolyline(
    [(CALLE_W - 15, LY), (CALLE_W, LY),
     (CALLE_W, LY + FONDO), (CALLE_W - 15, LY + FONDO)],
    close=True, dxfattribs={"layer": "VIAS", "color": 8}
)
# Manzana vecina lado der
msp.add_lwpolyline(
    [(CALLE_E, LY), (CALLE_E + 15, LY),
     (CALLE_E + 15, LY + FONDO), (CALLE_E, LY + FONDO)],
    close=True, dxfattribs={"layer": "VIAS", "color": 8}
)

# ──────────────────────────────────────────────────────────────────────────
# 2. LOTE (TERRENO DEL PREDIO)
# ──────────────────────────────────────────────────────────────────────────
lote_pts = [
    (LX,          LY),
    (LX + FRENTE, LY),
    (LX + FRENTE, LY + FONDO),
    (LX,          LY + FONDO),
]
msp.add_lwpolyline(lote_pts, close=True,
    dxfattribs={"layer": "LINDEROS", "lineweight": 70, "color": colors.YELLOW})

# Hatch lote
hatch_lote = msp.add_hatch(dxfattribs={"layer": "TERRENO", "color": 52})
hatch_lote.set_pattern_fill("DOTS", scale=0.4)
hatch_lote.paths.add_polyline_path(lote_pts, is_closed=True)

# Texto área del lote
area = FRENTE * FONDO
msp.add_text(
    f"PREDIO\nÁREA = {area:.2f} m²",
    dxfattribs={"layer": "TEXTO", "height": 0.8, "color": colors.YELLOW}
).set_placement(
    (LX + FRENTE / 2, LY + FONDO / 2),
    align=TextEntityAlignment.MIDDLE_CENTER
)

# ──────────────────────────────────────────────────────────────────────────
# 3. COTAS
# ──────────────────────────────────────────────────────────────────────────
TS = 0.55   # tamaño texto cota
OFF = 2.5   # offset de cota

def cota_horizontal(x1, x2, y, valor, layer="COTAS"):
    yc = y - OFF
    # líneas de extensión
    msp.add_line((x1, y - 0.5), (x1, yc - 0.5), dxfattribs={"layer": layer, "color": colors.GREEN})
    msp.add_line((x2, y - 0.5), (x2, yc - 0.5), dxfattribs={"layer": layer, "color": colors.GREEN})
    # línea de cota
    msp.add_line((x1, yc), (x2, yc), dxfattribs={"layer": layer, "color": colors.GREEN})
    # flechas
    arr = 0.3
    msp.add_line((x1, yc), (x1 + arr, yc + arr / 2), dxfattribs={"layer": layer, "color": colors.GREEN})
    msp.add_line((x1, yc), (x1 + arr, yc - arr / 2), dxfattribs={"layer": layer, "color": colors.GREEN})
    msp.add_line((x2, yc), (x2 - arr, yc + arr / 2), dxfattribs={"layer": layer, "color": colors.GREEN})
    msp.add_line((x2, yc), (x2 - arr, yc - arr / 2), dxfattribs={"layer": layer, "color": colors.GREEN})
    msp.add_text(f"{valor:.2f} m", dxfattribs={"layer": layer, "height": TS, "color": colors.GREEN}
    ).set_placement(((x1 + x2) / 2, yc + 0.3), align=TextEntityAlignment.BOTTOM_CENTER)

def cota_vertical(x, y1, y2, valor, layer="COTAS"):
    xc = x + OFF
    msp.add_line((x + 0.5, y1), (xc + 0.5, y1), dxfattribs={"layer": layer, "color": colors.GREEN})
    msp.add_line((x + 0.5, y2), (xc + 0.5, y2), dxfattribs={"layer": layer, "color": colors.GREEN})
    msp.add_line((xc, y1), (xc, y2), dxfattribs={"layer": layer, "color": colors.GREEN})
    arr = 0.3
    msp.add_line((xc, y1), (xc - arr / 2, y1 + arr), dxfattribs={"layer": layer, "color": colors.GREEN})
    msp.add_line((xc, y1), (xc + arr / 2, y1 + arr), dxfattribs={"layer": layer, "color": colors.GREEN})
    msp.add_line((xc, y2), (xc - arr / 2, y2 - arr), dxfattribs={"layer": layer, "color": colors.GREEN})
    msp.add_line((xc, y2), (xc + arr / 2, y2 - arr), dxfattribs={"layer": layer, "color": colors.GREEN})
    txt = msp.add_text(f"{valor:.2f} m", dxfattribs={"layer": layer, "height": TS, "color": colors.GREEN})
    txt.dxf.rotation = 90
    txt.set_placement((xc - 0.3, (y1 + y2) / 2), align=TextEntityAlignment.BOTTOM_CENTER)

cota_horizontal(LX, LX + FRENTE, LY, FRENTE)
cota_vertical(LX + FRENTE, LY, LY + FONDO, FONDO)

# ──────────────────────────────────────────────────────────────────────────
# 4. RED ELÉCTRICA
# ──────────────────────────────────────────────────────────────────────────
# Postes en la vereda
POSTE1_X = CALLE_W + 3.0
POSTE1_Y = CALLE_Y_SUP - 0.75
POSTE2_X = CALLE_E - 3.0
POSTE2_Y = CALLE_Y_SUP - 0.75

def dibujar_poste(x, y, etiqueta):
    r = 0.4
    msp.add_circle((x, y), r, dxfattribs={"layer": "ELECTRICIDAD", "color": colors.RED})
    msp.add_line((x - r, y), (x + r, y), dxfattribs={"layer": "ELECTRICIDAD", "color": colors.RED})
    msp.add_line((x, y - r), (x, y + r), dxfattribs={"layer": "ELECTRICIDAD", "color": colors.RED})
    msp.add_text(etiqueta, dxfattribs={"layer": "ELECTRICIDAD", "height": 0.5, "color": colors.RED}
    ).set_placement((x, y - r - 0.6), align=TextEntityAlignment.TOP_CENTER)

dibujar_poste(POSTE1_X, POSTE1_Y, "POSTE\nEXIST.")
dibujar_poste(POSTE2_X, POSTE2_Y, "POSTE\nEXIST.")

# Red aérea entre postes
msp.add_line(
    (POSTE1_X, POSTE1_Y), (POSTE2_X, POSTE2_Y),
    dxfattribs={"layer": "ELECTRICIDAD", "color": colors.RED, "linetype": "DASHED2", "lineweight": 35}
)
msp.add_text(
    "RED AÉREA BT EXISTENTE",
    dxfattribs={"layer": "ELECTRICIDAD", "height": 0.5, "color": colors.RED}
).set_placement(
    ((POSTE1_X + POSTE2_X) / 2, POSTE1_Y + 0.8),
    align=TextEntityAlignment.BOTTOM_CENTER
)

# Punto de conexión (empalme) en el frente del lote
CONEX_X = LX + FRENTE / 2
CONEX_Y = LY
msp.add_circle((CONEX_X, CONEX_Y), 0.3,
    dxfattribs={"layer": "ELECTRICIDAD", "color": colors.RED})
# Línea desde poste más cercano al punto de empalme
msp.add_line(
    (POSTE2_X, POSTE2_Y), (CONEX_X, CONEX_Y),
    dxfattribs={"layer": "ELECTRICIDAD", "color": colors.RED,
                "linetype": "DASHED2", "lineweight": 50}
)
msp.add_text(
    "PUNTO DE EMPALME\n(ACOMETIDA)",
    dxfattribs={"layer": "ELECTRICIDAD", "height": 0.5, "color": colors.RED}
).set_placement((CONEX_X + 1.5, CONEX_Y + 0.5), align=TextEntityAlignment.BOTTOM_LEFT)

# Medidor / caja dentro del lote
MED_X = LX + 0.5
MED_Y = LY + 1.5
msp.add_lwpolyline(
    [(MED_X, MED_Y), (MED_X + 0.8, MED_Y),
     (MED_X + 0.8, MED_Y + 0.8), (MED_X, MED_Y + 0.8)],
    close=True, dxfattribs={"layer": "ELECTRICIDAD", "color": colors.RED}
)
msp.add_text("MEDIDOR", dxfattribs={"layer": "ELECTRICIDAD", "height": 0.45, "color": colors.RED}
).set_placement((MED_X + 0.4, MED_Y - 0.6), align=TextEntityAlignment.TOP_CENTER)

# Línea acometida interior
msp.add_line(
    (CONEX_X, CONEX_Y), (MED_X + 0.4, MED_Y),
    dxfattribs={"layer": "ELECTRICIDAD", "color": colors.RED, "linetype": "DASHED2"}
)

# ──────────────────────────────────────────────────────────────────────────
# 5. SÍMBOLO DE NORTE
# ──────────────────────────────────────────────────────────────────────────
NX, NY = CALLE_W - 10, LY + FONDO + 10
R_N = 3.0
msp.add_circle((NX, NY), R_N, dxfattribs={"layer": "NORTE", "color": colors.YELLOW})
# Flecha norte
msp.add_lwpolyline(
    [(NX, NY + R_N + 0.5),
     (NX - 0.8, NY - 0.5),
     (NX, NY + 0.3),
     (NX + 0.8, NY - 0.5)],
    close=True, dxfattribs={"layer": "NORTE", "color": colors.YELLOW}
)
msp.add_text("N", dxfattribs={"layer": "NORTE", "height": 1.5, "color": colors.YELLOW}
).set_placement((NX, NY + R_N + 1.2), align=TextEntityAlignment.BOTTOM_CENTER)

# ──────────────────────────────────────────────────────────────────────────
# 6. LEYENDA
# ──────────────────────────────────────────────────────────────────────────
LEY_X = CALLE_E + 20
LEY_Y = LY + FONDO
ley_items = [
    ("LINDERO DEL PREDIO",     colors.YELLOW, "___"),
    ("POSTE EXISTENTE",        colors.RED,    "⊕"),
    ("RED AÉREA BT EXIST.",    colors.RED,    "---"),
    ("PUNTO DE EMPALME",       colors.RED,    "○"),
    ("MEDIDOR",                colors.RED,    "□"),
    ("VÍA / CALZADA",          8,             "///"),
    ("VEREDA",                 251,           "///"),
]
msp.add_lwpolyline(
    [(LEY_X - 1, LEY_Y + 1),
     (LEY_X + 22, LEY_Y + 1),
     (LEY_X + 22, LEY_Y - len(ley_items) * 2 - 2),
     (LEY_X - 1, LEY_Y - len(ley_items) * 2 - 2)],
    close=True, dxfattribs={"layer": "TITULO", "color": 7}
)
msp.add_text("LEYENDA", dxfattribs={"layer": "TITULO", "height": 1.0, "color": 7}
).set_placement((LEY_X + 10.5, LEY_Y), align=TextEntityAlignment.BOTTOM_CENTER)

for i, (desc, col, sym) in enumerate(ley_items):
    y_i = LEY_Y - 1.8 - i * 2.0
    msp.add_text(sym, dxfattribs={"layer": "TEXTO", "height": 0.7, "color": col}
    ).set_placement((LEY_X + 0.5, y_i), align=TextEntityAlignment.MIDDLE_LEFT)
    msp.add_text(desc, dxfattribs={"layer": "TEXTO", "height": 0.7, "color": 7}
    ).set_placement((LEY_X + 3.5, y_i), align=TextEntityAlignment.MIDDLE_LEFT)

# ──────────────────────────────────────────────────────────────────────────
# 7. CAJETÍN / TÍTULO
# ──────────────────────────────────────────────────────────────────────────
CX = CALLE_W - 5
CY = CALLE_Y_INF - 5
CW = (CALLE_E + 25) - CX
CH = 22

# Marco exterior
msp.add_lwpolyline(
    [(CX, CY), (CX + CW, CY),
     (CX + CW, CY + CH), (CX, CY + CH)],
    close=True, dxfattribs={"layer": "TITULO", "lineweight": 70, "color": 7}
)

def caj_linea(x1, y1, x2, y2):
    msp.add_line((x1, y1), (x2, y2), dxfattribs={"layer": "TITULO", "color": 7, "lineweight": 25})

def caj_txt(txt, x, y, h=0.9, al=TextEntityAlignment.MIDDLE_LEFT, col=7):
    msp.add_text(txt, dxfattribs={"layer": "TITULO", "height": h, "color": col}
    ).set_placement((x, y), align=al)

# Divisiones internas
rows = [4, 4, 3, 3, 3, 2.5]
y_cur = CY + CH
for r in rows:
    y_cur -= r
    caj_linea(CX, y_cur, CX + CW, y_cur)

# Columnas internas
mid = CX + CW / 2
caj_linea(mid, CY, mid, CY + rows[-1] + rows[-2] + rows[-3] + rows[-4] + rows[-5])

y_cur = CY + CH

# Fila 1 – Título principal
y_cur -= rows[0]
caj_txt("PLANO DE UBICACIÓN Y LOCALIZACIÓN", CX + CW / 2, y_cur + rows[0] / 2,
        h=1.4, al=TextEntityAlignment.MIDDLE_CENTER, col=colors.CYAN)

# Fila 2 – Subtítulo
y_cur -= rows[1]
caj_txt("SOLICITUD DE NUEVO SUMINISTRO ELÉCTRICO", CX + CW / 2, y_cur + rows[1] / 2,
        h=1.1, al=TextEntityAlignment.MIDDLE_CENTER, col=colors.YELLOW)

# Fila 3 – Propietario / Distrito
y_cur -= rows[2]
caj_txt("SOLICITANTE:", CX + 0.5, y_cur + rows[2] * 0.7, h=0.75)
caj_txt(PROPIETARIO,   CX + 5.5, y_cur + rows[2] * 0.7, h=0.75, col=colors.CYAN)
caj_txt("DISTRITO:", CX + 0.5, y_cur + rows[2] * 0.25, h=0.75)
caj_txt(DISTRITO,    CX + 5.5, y_cur + rows[2] * 0.25, h=0.75, col=colors.CYAN)

caj_txt("PROVINCIA:",    mid + 0.5, y_cur + rows[2] * 0.7, h=0.75)
caj_txt(PROVINCIA,       mid + 5.5, y_cur + rows[2] * 0.7, h=0.75, col=colors.CYAN)
caj_txt("DEPARTAMENTO:", mid + 0.5, y_cur + rows[2] * 0.25, h=0.75)
caj_txt(DEPARTAMENTO,    mid + 6.5, y_cur + rows[2] * 0.25, h=0.75, col=colors.CYAN)

# Fila 4 – Dirección / Coordenadas
y_cur -= rows[3]
caj_txt("DIRECCIÓN:", CX + 0.5, y_cur + rows[3] * 0.65, h=0.75)
caj_txt(DIRECCION,    CX + 5.5, y_cur + rows[3] * 0.65, h=0.65, col=colors.CYAN)
caj_txt(f"LATITUD:  {LAT:.8f}°",  CX + 0.5, y_cur + rows[3] * 0.25, h=0.7, col=colors.GREEN)
caj_txt(f"LONGITUD: {LON:.8f}°",  mid + 0.5, y_cur + rows[3] * 0.25, h=0.7, col=colors.GREEN)

# Fila 5 – Escala / Fecha
y_cur -= rows[4]
caj_txt("ESCALA:", CX + 0.5, y_cur + rows[4] * 0.6, h=0.75)
caj_txt(ESCALA,    CX + 5.5, y_cur + rows[4] * 0.6, h=0.75, col=colors.CYAN)
caj_txt("FECHA:", mid + 0.5, y_cur + rows[4] * 0.6, h=0.75)
caj_txt(FECHA,    mid + 5.0, y_cur + rows[4] * 0.6, h=0.75, col=colors.CYAN)
caj_txt("SISTEMA: WGS-84 / UTM Zona 17S", CX + 0.5, y_cur + rows[4] * 0.2, h=0.65, col=7)

# Fila 6 – Nro de plano
y_cur -= rows[5]
caj_txt("PLANO Nº:", CX + 0.5, y_cur + rows[5] / 2, h=0.75)
caj_txt("PU-SE-001", CX + 5.5, y_cur + rows[5] / 2, h=0.75, col=colors.CYAN)
caj_txt("REV: 0", mid + 0.5, y_cur + rows[5] / 2, h=0.75)

# ──────────────────────────────────────────────────────────────────────────
# 8. MARCO GENERAL DEL PLANO
# ──────────────────────────────────────────────────────────────────────────
MX0 = CX - 3
MY0 = CY - 3
MX1 = CX + CW + 3
MY1 = CY + CH + (LY + FONDO + 30) - CY

msp.add_lwpolyline(
    [(MX0, MY0), (MX1, MY0), (MX1, MY1), (MX0, MY1)],
    close=True, dxfattribs={"layer": "TITULO", "lineweight": 100, "color": 7}
)
# Marco interior (línea decorativa)
pad = 1.2
msp.add_lwpolyline(
    [(MX0 + pad, MY0 + pad), (MX1 - pad, MY0 + pad),
     (MX1 - pad, MY1 - pad), (MX0 + pad, MY1 - pad)],
    close=True, dxfattribs={"layer": "TITULO", "lineweight": 35, "color": 8}
)

# ──────────────────────────────────────────────────────────────────────────
# GUARDAR
# ──────────────────────────────────────────────────────────────────────────
output = "/home/user/Pruebas/PLANO_UBICACION_SUMINISTRO_ELECTRICO.dxf"
doc.saveas(output)
print(f"Plano generado: {output}")
