#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador de datos SINTETICOS y SUCIOS - Quema de gas natural (proyecto aislado).

Produce, de forma reproducible (semilla fija):
  datos/crudos_sucios/   archivos con defectos realistas para limpiar en Power Query
  datos/crudos_sucios/catalogo_causas.csv, parametros_emision.csv (limpios, de referencia)
  verificacion/limpio/   la "verdad" limpia
  verificacion/clave_defectos.csv   bitacora de cada defecto inyectado (NO ABRIR antes de practicar)

Uso:  python3 generar_datos.py            (escribe en la carpeta padre del script)
Los datos son FICTICIOS: operadora, campos, quemadores y coordenadas no representan instalaciones reales.
"""
import os, unicodedata
from datetime import date, datetime, timedelta
import numpy as np
import pandas as pd
from openpyxl import Workbook

SEED = 2026
MMPC_A_M3 = 28316.85                      # m3 por MMscf (MMpc)
START, END = date(2024, 1, 1), date(2026, 11, 26)
MES_ABR = ["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic"]
MES_LARGO = ["Enero","Febrero","Marzo","Abril","Mayo","Junio","Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"]
MES_EN = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SUCIOS = os.path.join(BASE, "datos", "crudos_sucios")
LIMPIO = os.path.join(BASE, "verificacion", "limpio")
for d in (SUCIOS, LIMPIO):
    os.makedirs(d, exist_ok=True)

rng = np.random.default_rng(SEED)
LOG = []   # bitacora de defectos


def L(did, archivo, fila, columna, desc, sucio="", limpio=""):
    LOG.append(dict(defecto_id=did, archivo=archivo, fila=fila, columna=columna,
                    descripcion=desc, valor_sucio=sucio, valor_limpio_esperado=limpio))


def sin_acentos(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def typo(s):
    if len(s) < 8:
        return s
    i = int(rng.integers(1, len(s) - 3)); m = int(rng.integers(0, 3))
    if m == 0: return s[:i] + s[i + 1:]
    if m == 1: return s[:i] + s[i + 1] + s[i] + s[i + 2:]
    return s[:i] + s[i] * 2 + s[i + 1:]

# ------------------------------------------------------------------ MODELO (verdad)
CAMPOS = [  # campo, activo, ambiente, lat, lon, prod_gas MMpcd, aceite kbd, bases de quemadores MMpcd
    ("Arrecife", "Activo Marino Alfa", "Marino", 19.55, -92.00, 320, 85, [18, 12, 7]),
    ("Coral Sur", "Activo Marino Alfa", "Marino", 19.38, -91.80, 240, 60, [15, 9, 5]),
    ("Ceibal", "Activo Terrestre Beta", "Terrestre", 17.95, -92.90, 150, 30, [8, 5, 3]),
    ("Nopalera", "Activo Terrestre Beta", "Terrestre", 18.05, -93.10, 220, 25, [14, 9, 6]),
    ("Ixmaya", "Activo Terrestre Gamma", "Terrestre", 18.30, -95.90, 200, 8, [10, 7, 4]),
    ("Tezcal", "Activo Terrestre Gamma", "Terrestre", 18.20, -95.70, 120, 20, [6, 4, 3]),
]
flares = []
n = 0
for campo, activo, amb, lat, lon, pg, ak, bases in CAMPOS:
    for j, b in enumerate(bases):
        n += 1
        if amb == "Marino":
            tipo = "Quemador marino (boom)" if j == 0 else "Quemador elevado"
        else:
            tipo = "Quemador de fosa" if j == 2 else "Quemador elevado"
        med = "Estimado" if tipo == "Quemador de fosa" else "Medido"
        arr = date(int(rng.integers(2005, 2020)), int(rng.integers(1, 13)), int(rng.integers(1, 28)))
        flares.append(dict(id=f"FL-{n:03d}", activo=activo, campo=campo, ambiente=amb, tipo=tipo,
                           lat=round(lat + float(rng.uniform(-.02, .02)), 5),
                           lon=round(lon + float(rng.uniform(-.02, .02)), 5),
                           base=b, cap=round(b * 2.2), medicion=med,
                           incert=25 if med == "Estimado" else 5, arranque=arr,
                           estado="Activo", proyecto=""))
FL = {f["id"]: f for f in flares}
FL["FL-016"]["estado"] = "Fuera de servicio"
FL["FL-018"]["arranque"] = date(2025, 3, 1)
for f in flares:
    if f["campo"] == "Arrecife": f["proyecto"] = "Compresor de recuperacion (ago-2025)"
    if f["campo"] == "Ixmaya": f["proyecto"] = "Ducto de gas en estudio"
    if f["id"] == "FL-016": f["proyecto"] = "Baja operativa 30-jun-2025"

dias = pd.date_range(START, END)
dias_d = [d.date() for d in dias]
T = np.arange(len(dias))


def factor(f, d, t):
    k = 1.0
    if f["campo"] == "Arrecife" and d >= date(2025, 8, 15): k *= 0.35
    if f["campo"] == "Ixmaya" and d >= date(2026, 3, 1):
        k *= 1.0 + 0.9 * min(1.0, (d - date(2026, 3, 1)).days / 120)
    if f["campo"] == "Nopalera": k *= 1 + 0.10 * t / 365
    if f["id"] == "FL-016" and d > date(2025, 6, 30): k = 0.0
    if f["id"] == "FL-018" and d < date(2025, 3, 1): k = np.nan
    return k

CATS = {
    "COMP": ("Paro de compresor", ["paro de compresor", "falla compresor de gas", "compresor fuera de servicio", "disparo de compresor por vibracion", "Paro compresor CG-2"]),
    "INFRA": ("Falta de infraestructura / ducto saturado", ["ducto saturado", "falta de capacidad de transporte", "sin infraestructura para manejo de gas", "restriccion en gasoducto", "capacidad de proceso insuficiente"]),
    "MTTO": ("Mantenimiento programado", ["mantenimiento programado", "mtto prog. de planta", "paro programado por mantenimiento", "mantenimiento preventivo"]),
    "H2S": ("Alto H2S / endulzadora fuera", ["alto contenido de H2S", "endulzadora fuera de operacion", "restriccion de proceso por acido sulfhidrico", "planta endulzadora en paro"]),
    "ELEC": ("Falla electrica / servicios", ["falla electrica", "perdida de energia electrica", "interrupcion de suministro de vapor", "falla en servicios auxiliares"]),
    "EMER": ("Emergencia / seguridad", ["desfogue por emergencia", "paro por emergencia", "alivio de presion por seguridad", "evento de seguridad en instalacion"]),
    "ARR": ("Arranque / paro de planta", ["arranque de planta", "puesta en marcha", "paro y arranque de planta"]),
}
PESOS = {
    "Marino": dict(COMP=.35, MTTO=.20, ELEC=.15, INFRA=.08, EMER=.12, ARR=.10, H2S=0),
    "Nopalera": dict(H2S=.40, COMP=.15, MTTO=.15, ELEC=.10, EMER=.08, ARR=.07, INFRA=.05),
    "Ixmaya": dict(INFRA=.50, COMP=.15, MTTO=.10, ELEC=.10, EMER=.05, ARR=.10, H2S=0),
    "Terrestre": dict(COMP=.25, MTTO=.25, ELEC=.20, INFRA=.10, EMER=.10, ARR=.10, H2S=0),
}
EVIT = {"COMP": "Si", "INFRA": "Si", "MTTO": "No", "H2S": "Si", "ELEC": "Si", "EMER": "No", "ARR": "No"}
TIPOQ = {"COMP": "No rutinaria", "INFRA": "Rutinaria", "MTTO": "No rutinaria", "H2S": "No rutinaria",
         "ELEC": "No rutinaria", "EMER": "No rutinaria", "ARR": "No rutinaria"}

# --- volumenes diarios base y eventos
daily = {}
events = []
for f in flares:
    ph = float(rng.uniform(0, 365))
    arr = []
    for t, d in zip(T, dias_d):
        k = factor(f, d, t)
        season = 1 + 0.06 * np.sin(2 * np.pi * (t + ph) / 365)
        arr.append(f["base"] * k * season * float(rng.lognormal(0, 0.12)))
    daily[f["id"]] = np.array(arr, dtype=float)
    pesos = PESOS.get(f["campo"], PESOS[f["ambiente"]])
    keys = list(pesos); p = np.array([pesos[k] for k in keys]); p = p / p.sum()
    nev = int(rng.poisson(9 * len(dias) / 365))
    for _ in range(nev):
        st = datetime.combine(START, datetime.min.time()) + timedelta(seconds=int(rng.integers(0, len(dias) * 86400 - 3600)))
        if f["id"] == "FL-016" and st.date() > date(2025, 6, 30): continue
        if f["id"] == "FL-018" and st.date() < date(2025, 3, 1): continue
        h = float(np.clip(rng.lognormal(3.2, 0.9), 2, 400))
        en = st + timedelta(hours=h)
        cat = str(rng.choice(keys, p=p))
        m = float(rng.uniform(0.5, 2.5))
        extra_tot = 0.0
        d0 = st.date()
        while d0 <= min(en.date(), END):
            a = max(st, datetime.combine(d0, datetime.min.time()))
            b = min(en, datetime.combine(d0, datetime.min.time()) + timedelta(days=1))
            ov = max(0.0, (b - a).total_seconds() / 3600)
            idx = (d0 - START).days
            ref = f["base"] * (factor(f, d0, idx) if not np.isnan(factor(f, d0, idx)) else 1)
            ex = m * ref * ov / 24
            daily[f["id"]][idx] += ex
            extra_tot += ex
            d0 += timedelta(days=1)
        events.append(dict(id_quemador=f["id"], inicio=st, fin=en, duracion_h=round(h, 1), cat=cat,
                           volumen_extra_mmpc=round(extra_tot, 3)))
events.sort(key=lambda e: e["inicio"])
for i, e in enumerate(events, 1):
    e["folio"] = f"EV-{i:05d}"

rows = []
for f in flares:
    for d, v in zip(dias_d, daily[f["id"]]):
        if np.isnan(v): continue
        rows.append((d, f["id"], f["campo"], round(float(v), 3)))
clean_daily = pd.DataFrame(rows, columns=["fecha", "id_quemador", "campo", "volumen_mmpcd"])

# ------------------------------------------------------------------ 1) LECTURAS DIARIAS (sucias)
ARCH = "flare_lecturas_diarias.csv"
cd = clean_daily.copy()
# huecos silenciosos
gaps = []
for _ in range(7):
    f = flares[int(rng.integers(0, len(flares)))]["id"]
    s = START + timedelta(days=int(rng.integers(30, 1000)))
    ln = int(rng.integers(3, 13))
    gaps.append((f, s, s + timedelta(days=ln - 1)))
mask = np.ones(len(cd), bool)
for f, a, b in gaps:
    m = (cd.id_quemador == f) & (cd.fecha >= a) & (cd.fecha <= b)
    mask &= ~m.values
    L("D11", ARCH, "", "fecha", f"Hueco silencioso: faltan {int(m.sum())} dias consecutivos de {f} entre {a} y {b} (no hay filas, ni nulos)", "", "dias con lectura")
cd = cd[mask].reset_index(drop=True)
nrow = len(cd)

perm = rng.permutation(nrow)
pos = 0
def take(k):
    global pos
    s = perm[pos:pos + k]; pos += k; return set(int(x) for x in s)
S_null = take(int(.012 * nrow)); S_neg = take(int(.0015 * nrow)); S_out = take(int(.0015 * nrow))
S_txt = take(int(.005 * nrow)); S_sent = take(int(.002 * nrow)); S_fut = take(5)
S_dup = take(int(.004 * nrow)); S_near = take(int(.002 * nrow))
S_special = S_null | S_neg | S_out | S_txt | S_sent | S_fut | S_dup | S_near

dk = rng.choice(5, p=[.55, .25, .10, .05, .05], size=nrow)
ik = rng.choice(4, p=[.90, .04, .03, .03], size=nrow)
uk = rng.choice(6, p=[.70, .08, .04, .06, .06, .06], size=nrow)
cm = rng.random(nrow) < 0.08
UN = ["MMpcd", "MMPCD", "mmpcd", "MMscfd", "Mm3/d", "Mm³/d"]
CAPT = ["jlopez", "mrodriguez", "atorres", "SCADA", "scada_auto", "lperez"]
MET = {f["id"]: f["medicion"] for f in flares}


def fdate(d, k):
    if k == 0: return d.isoformat()
    if k == 1: return d.strftime("%d/%m/%Y")
    if k == 2: return f"{d.day:02d}-{MES_ABR[d.month-1]}-{d.year}"
    if k == 3: return f"{MES_EN[d.month-1]} {d.day}, {d.year}"
    return d.strftime("%d.%m.%Y")

def fid(i, k):
    num = i.split("-")[1]
    if k == 0: return i
    if k == 1: return i.lower()
    if k == 2: return f"FL{num}" if rng.random() < .5 else f"FL {num}"
    return f"  {i} " if rng.random() < .5 else f"{i} "

cnt = dict(fecha_no_iso=0, id_variantes=0, unidad_variantes=0, unidad_convertida=0, coma_decimal=0)
out = []
for i, r in enumerate(cd.itertuples(index=False)):
    d, idq, campo, vol = r.fecha, r.id_quemador, r.campo, r.volumen_mmpcd
    k_d, k_i, k_u, c = int(dk[i]), int(ik[i]), int(uk[i]), bool(cm[i])
    if i in S_special: k_u, c = 0, False
    if k_d: cnt["fecha_no_iso"] += 1
    if k_i: cnt["id_variantes"] += 1
    if k_u: cnt["unidad_variantes"] += 1
    if k_u >= 4:
        val = vol * MMPC_A_M3 / 1000; cnt["unidad_convertida"] += 1
    else:
        val = vol
    s = f"{val:.{int(rng.choice([2, 3, 3, 3]))}f}"
    if c: s = s.replace(".", ","); cnt["coma_decimal"] += 1
    unidad = UN[k_u]
    tags = []
    fecha_s = fdate(d, k_d)
    if i in S_null:
        s = str(rng.choice(["", "N/D", "s/d", "-", "NULL", "n.d."])); tags.append(("D06", "volumen", f"Nulo disfrazado '{s}'", s, f"{vol}"))
    elif i in S_neg:
        s = f"{-abs(vol):.3f}"; tags.append(("D07", "volumen", "Volumen negativo (error de signo)", s, f"{abs(vol)}"))
    elif i in S_out:
        s = f"{vol*1000:.3f}"; tags.append(("D08", "volumen", "Atipico x1000: valor en Mscf rotulado como MMpcd", s, f"{vol}"))
    elif i in S_txt:
        s = f"{vol:.2f} MMpcd"; tags.append(("D09", "volumen", "Unidad pegada dentro del valor (texto)", s, f"{vol}"))
    elif i in S_sent:
        s = "-999"; tags.append(("D06", "volumen", "Valor centinela -999", s, f"{vol}"))
    elif i in S_fut:
        fecha_s = (date(2027, d.month, min(d.day, 28))).isoformat(); tags.append(("D12", "fecha", "Fecha futura (ano 2027 por error de captura)", fecha_s, d.isoformat()))
    met = MET[idq]
    met_s = str(rng.choice([met, met.upper(), met.lower(), met + " "], p=[.7, .1, .1, .1])) if rng.random() < .97 else "calculado por balance"
    com = ""
    if rng.random() < .03: com = str(rng.choice(["medidor en calibracion", "lectura tomada 06:00", "revisar con ingenieria", "dato SCADA reconstruido"]))
    rec = dict(fecha_lectura=fecha_s, id_quemador=fid(idq, k_i), volumen_reportado=s, unidad=unidad,
               metodo_medicion=met_s, capturista=str(rng.choice(CAPT)), comentario=com)
    out.append((rec, tags))
    if i in S_dup:
        out.append((dict(rec), [("D04", "*", "Fila duplicada exacta (se conserva la primera)", "", "eliminar duplicado")]))
    if i in S_near:
        r2 = dict(rec)
        nv = vol * float(rng.choice([.92, 1.08]))
        r2["volumen_reportado"] = f"{nv:.3f}"; r2["capturista"] = str(rng.choice(CAPT))
        out.append((r2, [("D05", "volumen", "Duplicado casi exacto: misma fecha+quemador con otro volumen (re-captura). Verdadero: la primera fila", r2["volumen_reportado"], f"{vol}")]))
final = [o[0] for o in out]
for ln, (rec, tags) in enumerate(out, start=2):
    for did, col, desc, su, li in tags:
        L(did, ARCH, ln, col, desc, su, li)
pd.DataFrame(final, dtype=str).to_csv(os.path.join(SUCIOS, ARCH), index=False, encoding="utf-8")
L("D01", ARCH, "", "fecha_lectura", f"Formatos de fecha mezclados (iso, dd/mm/aaaa, dd-mmm-aaaa, 'Mon d, yyyy', dd.mm.aaaa): {cnt['fecha_no_iso']} filas no ISO", "", "date")
L("D02", ARCH, "", "volumen_reportado", f"Coma decimal en {cnt['coma_decimal']} filas", "", "decimal")
L("D03", ARCH, "", "id_quemador", f"IDs con variantes (minusculas, sin guion, espacios): {cnt['id_variantes']} filas", "", "FL-###")
L("D10", ARCH, "", "unidad", f"Unidades con variantes de escritura: {cnt['unidad_variantes']} filas; {cnt['unidad_convertida']} en Mm3/d (miles de m3/d): convertir a MMpcd dividiendo entre 28.31685", "", "MMpcd")
clean_daily.to_csv(os.path.join(LIMPIO, "lecturas_diarias_limpias.csv"), index=False)

# ------------------------------------------------------------------ 2) CATALOGO (xlsx)
ARCH = "catalogo_instalaciones.xlsx"
wb = Workbook(); ws = wb.active; ws.title = "Instalaciones"
ws.append(["CATALOGO DE QUEMADORES - OPERADORA FICTICIA GOLFO SUR"])
ws.append(["Datos sinteticos con fines didacticos. Actualizado: ene-2026"])
ws.append([])
hdr = ["Activo", "Campo", "ID Quemador", "Tipo", "Latitud", "Longitud", "Capacidad diseno", "Medicion",
        "Incertidumbre %", "Estado", "Fecha arranque", "Proyecto asociado"]
ws.append(hdr)
cat_clean = []
def dms(v, pos_l, neg_l):
    h = pos_l if v >= 0 else neg_l; v = abs(v); g = int(v); m = int((v - g) * 60); s = ((v - g) * 60 - m) * 60
    return f"{g}°{m:02d}'{s:04.1f}\"{h}"
prev_act = prev_cam = None
for i, f in enumerate(flares):
    row = 5 + i
    lat, lon = f["lat"], f["lon"]
    kind = int(rng.choice(3, p=[.60, .15, .25]))
    lat_s, lon_s = lat, lon
    if kind == 1: lat_s, lon_s = str(lat).replace(".", ","), str(lon).replace(".", ",")
    if kind == 2: lat_s, lon_s = dms(lat, "N", "S"), dms(lon, "E", "W")
    if i in (4, 11):
        lat_s, lon_s = lon, lat; L("C04", ARCH, row, "Latitud/Longitud", "Latitud y longitud intercambiadas", f"{lat_s}, {lon_s}", f"{lat}, {lon}")
    if i == 7:
        lat_s, lon_s = lat, abs(lon); L("C05", ARCH, row, "Longitud", "Longitud sin signo negativo (hemisferio incorrecto)", str(abs(lon)), str(lon))
    cap = f["cap"]; cap_s = cap
    ck = int(rng.choice(3, p=[.55, .30, .15]))
    if ck == 1: cap_s = f"{cap} MMpcd"
    if ck == 2: cap_s = f"{cap*MMPC_A_M3/1000:,.0f} Mm3/d"
    est = "Fuera de servicio" if f["estado"] != "Activo" else str(rng.choice(["Activo", "ACTIVO", "activo ", "En operacion"], p=[.55, .15, .15, .15]))
    if f["id"] == "FL-016": est = "F/S"
    fa = f["arranque"]; fk = int(rng.choice(3, p=[.6, .25, .15]))
    fa_s = datetime(fa.year, fa.month, fa.day) if fk == 0 else (fa.strftime("%d/%m/%Y") if fk == 1 else f"{fa.day:02d}-{MES_ABR[fa.month-1]}-{fa.year}")
    idc = f["id"] + (" " if i == 9 else "")
    act = f["activo"] if f["activo"] != prev_act else None
    cam = f["campo"] if f["campo"] != prev_cam else None
    prev_act, prev_cam = f["activo"], f["campo"]
    ws.append([act, cam, idc, f["tipo"], lat_s, lon_s, cap_s, f["medicion"] if i != 3 else f["medicion"].upper(), f["incert"], est, fa_s, f["proyecto"] or None])
    cat_clean.append(dict(id_quemador=f["id"], activo=f["activo"], campo=f["campo"], ambiente=f["ambiente"], tipo=f["tipo"],
                          latitud=lat, longitud=lon, capacidad_mmpcd=cap, medicion=f["medicion"], incertidumbre_pct=f["incert"],
                          estado="Activo" if f["estado"] == "Activo" else "Fuera de servicio", fecha_arranque=fa.isoformat(), proyecto=f["proyecto"]))
ws.append([None, None, "Total quemadores:", len(flares)])
ws.append(["Fuente: registro interno (sintetico)"])
L("C01", ARCH, "1-3", "(encabezado)", "Titulo y subtitulo sobre el encabezado real: omitir 3 filas / promover encabezados (el encabezado esta en la fila 4)", "", "")
L("C02", ARCH, "5-22", "Activo, Campo", "Celdas en blanco por agrupacion (valor solo en la primera fila del grupo): rellenar hacia abajo", "", "")
L("C03", ARCH, "5-22", "Latitud, Longitud", "Coordenadas en 3 formatos: decimal numerico, decimal con coma (texto) y grados-minutos-segundos con N/S/E/W", "", "decimal con signo")
L("C06", ARCH, "5-22", "Capacidad diseno", "Capacidad mezclada: numero, texto con unidad y 'Mm3/d' (convertir a MMpcd)", "", "MMpcd")
L("C07", ARCH, "5-22", "Estado", "Variantes de Estado: ACTIVO, 'activo ', 'En operacion', 'F/S'", "", "Activo / Fuera de servicio")
L("C08", ARCH, "5-22", "Fecha arranque", "Fecha como fecha de Excel o texto dd/mm/aaaa o dd-mmm-aaaa", "", "date")
L("C09", ARCH, "14", "ID Quemador", "Espacio al final del ID en FL-010", "FL-010 ", "FL-010")
L("C10", ARCH, "8", "Medicion", "Medicion en MAYUSCULAS en una fila (FL-004)", "MEDIDO", "Medido")
L("C11", ARCH, "23-24", "(pie)", "Fila 'Total quemadores' y nota de fuente al final: no son datos, filtrar", "", "")
ws2 = wb.create_sheet("Notas")
ws2.append(["Notas del catalogo"]); ws2.append(["FL-016: baja operativa 30-jun-2025; sigue apareciendo en el catalogo."])
ws2.append(["FL-018: arranque 01-mar-2025; no hay lecturas anteriores (ausencia legitima, no es hueco)."])
wb.save(os.path.join(SUCIOS, ARCH))
pd.DataFrame(cat_clean).to_csv(os.path.join(LIMPIO, "catalogo_limpio.csv"), index=False)

# ------------------------------------------------------------------ 3) EVENTOS (cp1252, ';')
ARCH = "eventos_quema.csv"
ev_out = []; ev_clean = []
dup_folios = set(int(x) for x in rng.choice(len(events), size=max(3, int(.01 * len(events))), replace=False))
for i, e in enumerate(events):
    cat = e["cat"]; txt = str(rng.choice(CATS[cat][1]))
    t_flags = []
    if rng.random() < .15: txt = typo(txt)
    if rng.random() < .10: txt = txt.upper()
    if rng.random() < .10: txt = sin_acentos(txt)
    if rng.random() < .08: txt = txt + " "
    st, en = e["inicio"], e["fin"]
    k = int(rng.choice(3, p=[.6, .3, .1]))
    fs = lambda x: (x.strftime("%Y-%m-%d %H:%M") if k == 0 else (x.strftime("%d/%m/%Y %H:%M") if k == 1 else x.strftime("%d/%m/%Y %I:%M %p")))
    ini, fin = fs(st), fs(en)
    dur = f"{e['duracion_h']}"
    r = rng.random()
    if r < .08: dur = f"{e['duracion_h']:.0f} hrs"
    elif r < .12: dur = f"{e['duracion_h']/24:.1f} dias".replace(".", ",")
    elif r < .14: dur = ""
    cls = ""
    if rng.random() < .55:
        cls = CATS[cat][0] if rng.random() < .85 else CATS[str(rng.choice(list(CATS)))][0]
        cls = str(rng.choice([cls, cls.split(" /")[0], cls.upper()], p=[.6, .25, .15]))
    vol = f"{e['volumen_extra_mmpc']:.3f}"
    if rng.random() < .1: vol = vol.replace(".", ",")
    ln = len(ev_out) + 2
    if e["fin"] > st and rng.random() < .03:
        ini, fin = fin, ini; L("E01", ARCH, ln, "inicio/fin", "Inicio posterior al fin (columnas invertidas); la duracion correcta es la reportada", f"{ini} -> {fin}", f"{fin} -> {ini}")
    elif rng.random() < .05:
        fin = str(rng.choice(["", "en curso", "pendiente"])); L("E02", ARCH, ln, "fin", "Fin ausente o texto ('en curso'/'pendiente') en evento ya concluido", fin, en.strftime("%Y-%m-%d %H:%M"))
    ev_out.append(dict(folio=e["folio"], id_quemador=e["id_quemador"], inicio=ini, fin=fin, duracion=dur,
                       causa_reportada=txt, clasificacion_operador=cls, volumen_extra_mmpc=vol, responsable=str(rng.choice(["Operacion", "Mantenimiento", "Ingenieria", "Seguridad"]))))
    ev_clean.append(dict(folio=e["folio"], id_quemador=e["id_quemador"], inicio=st.strftime("%Y-%m-%d %H:%M"), fin=en.strftime("%Y-%m-%d %H:%M"),
                         duracion_h=e["duracion_h"], categoria_codigo=cat, categoria=CATS[cat][0], volumen_extra_mmpc=e["volumen_extra_mmpc"]))
    if i in dup_folios:
        ev_out.append(dict(ev_out[-1])); L("E03", ARCH, len(ev_out) + 1, "folio", "Folio duplicado (fila repetida)", e["folio"], "eliminar duplicado")
ev_df = pd.DataFrame(ev_out, dtype=str)
ev_df.to_csv(os.path.join(SUCIOS, ARCH), index=False, sep=";", encoding="cp1252")
L("E04", ARCH, "", "(archivo)", "Codificacion cp1252/Latin-1 y separador ';' (no UTF-8): si se importa como UTF-8 se rompen acentos y enes", "", "")
L("E05", ARCH, "", "causa_reportada", "Texto libre con typos, mayusculas, sin acentos: clasificar en 7 categorias con catalogo_causas.csv (coincidencia aproximada)", "", "categoria")
L("E06", ARCH, "", "clasificacion_operador", "Solo ~55% llena y ~15% de las llenas contradice la causa real: no es confiable", "", "")
L("E07", ARCH, "", "duracion", "Duracion mezclada: numero, '48 hrs', '2,0 dias' o vacia: recalcular desde inicio y fin", "", "horas")
L("E08", ARCH, "", "inicio/fin", "Formatos de fecha-hora mezclados (24 h, dd/mm/aaaa, 12 h con AM/PM)", "", "datetime")
pd.DataFrame(ev_clean).to_csv(os.path.join(LIMPIO, "eventos_limpios.csv"), index=False)
pd.DataFrame([dict(codigo=k, categoria=v[0], evitable=EVIT[k], tipo_quema_didactico=TIPOQ[k]) for k, v in CATS.items()]).to_csv(
    os.path.join(SUCIOS, "catalogo_causas.csv"), index=False, encoding="utf-8")

# ------------------------------------------------------------------ 4) BALANCE MENSUAL + ACEITE ANCHO
meses = pd.period_range("2024-01", "2026-10", freq="M")
cdm = clean_daily.copy(); cdm["mes"] = pd.to_datetime(cdm["fecha"]).dt.to_period("M")
q_mes = cdm.groupby(["campo", "mes"]).apply(lambda g: g.groupby("fecha").volumen_mmpcd.sum().mean(), include_groups=False)
bal_clean = []; oil_clean = []
for campo, activo, amb, lat, lon, pg, ak, bases in CAMPOS:
    for mi, m in enumerate(meses):
        qd = float(q_mes[(campo, m)])
        qrep = qd * (1 + float(rng.normal(0, .03)))
        P = pg * (1 - 0.01 * mi / 12) * (1 + float(rng.normal(0, .02)))
        P = max(P, qrep / 0.45)
        aut = P * float(rng.uniform(.04, .06))
        rei = P * (float(rng.uniform(.08, .12)) if amb == "Marino" else float(rng.uniform(0, .02)))
        P, qrep, aut, rei = round(P, 2), round(qrep, 2), round(aut, 2), round(rei, 2)
        ent = round(P - qrep - aut - rei, 2)
        kbd = round(ak * (1 - 0.015 * mi / 12) * (1 + float(rng.normal(0, .02))), 2)
        bal_clean.append(dict(campo=campo, periodo=str(m), gas_producido_mmpcd=P, autoconsumo_mmpcd=aut, reinyeccion_mmpcd=rei,
                              entrega_ductos_mmpcd=ent, quema_reportada_mmpcd=qrep))
        oil_clean.append(dict(campo=campo, periodo=str(m), aceite_kbd=kbd))
bal = pd.DataFrame(bal_clean); oil = pd.DataFrame(oil_clean)
bal.to_csv(os.path.join(LIMPIO, "balance_gas_limpio.csv"), index=False)
oil.to_csv(os.path.join(LIMPIO, "aceite_limpio.csv"), index=False)

ARCH = "balance_gas_mensual.csv"
def per_s(p):
    k = int(rng.choice(4, p=[.4, .25, .2, .15]))
    if k == 0: return str(p)
    if k == 1: return f"{MES_ABR[p.month-1]}-{str(p.year)[2:]}"
    if k == 2: return f"{MES_LARGO[p.month-1]} {p.year}"
    return f"{p.month:02d}/{p.year}"
def num_s(x):
    k = int(rng.choice(3, p=[.5, .3, .2]))
    if k == 0: return f"{x:.2f}"
    if k == 1: return f"{x:,.2f}"
    return f"{x:,.2f}".replace(",", " ")
def campo_s(c):
    k = int(rng.choice(5, p=[.7, .1, .08, .07, .05]))
    return [c, c.upper(), sin_acentos(c).replace(" ", "-"), c + " ", c.lower()][k]
brow = []
for i, r in bal.iterrows():
    p = pd.Period(r.periodo)
    brow.append(dict(campo=campo_s(r.campo), periodo=per_s(p), gas_producido_mmpcd=num_s(r.gas_producido_mmpcd),
                     autoconsumo_mmpcd=num_s(r.autoconsumo_mmpcd), reinyeccion_mmpcd=num_s(r.reinyeccion_mmpcd),
                     entrega_ductos_mmpcd=num_s(r.entrega_ductos_mmpcd), quema_reportada_mmpcd=num_s(r.quema_reportada_mmpcd)))
bdf = pd.DataFrame(brow, dtype=str)
for ix in rng.choice(len(bdf), size=6, replace=False):
    ix = int(ix); old = bdf.at[ix, "entrega_ductos_mmpcd"]
    bdf.at[ix, "entrega_ductos_mmpcd"] = f"{float(bal.iloc[ix].entrega_ductos_mmpcd)*1.15:.2f}"
    L("B03", ARCH, ix + 2, "entrega_ductos_mmpcd", "No cuadra el balance: produccion != autoconsumo+reinyeccion+entrega+quema (entrega alterada +15%)", bdf.at[ix, "entrega_ductos_mmpcd"], f"{bal.iloc[ix].entrega_ductos_mmpcd}")
for ix in rng.choice(len(bdf), size=5, replace=False):
    ix = int(ix); col = str(rng.choice(["gas_producido_mmpcd", "quema_reportada_mmpcd"])); old = bdf.at[ix, col]
    bdf.at[ix, col] = str(rng.choice(["", "s/d", "N/D"])); L("B04", ARCH, ix + 2, col, "Nulo o texto en campo numerico", bdf.at[ix, col], old)
dups = bdf.sample(4, random_state=7)
for ix, r in dups.iterrows():
    r2 = r.copy(); r2["quema_reportada_mmpcd"] = f"{float(str(bal.iloc[ix].quema_reportada_mmpcd))*1.20:.2f}"
    bdf = pd.concat([bdf, r2.to_frame().T], ignore_index=True)
    L("B05", ARCH, len(bdf) + 1, "campo+periodo", "Clave campo+periodo repetida con otra cifra de quema (re-expresion); conservar la ORIGINAL", r2["quema_reportada_mmpcd"], f"{bal.iloc[ix].quema_reportada_mmpcd}")
bdf.to_csv(os.path.join(SUCIOS, ARCH), index=False, sep=";", decimal=",", encoding="utf-8")
L("B01", ARCH, "", "periodo", "Periodo en 4 formatos (aaaa-mm, 'ene-24', 'Enero 2024', mm/aaaa): usar configuracion regional es-MX al parsear", "", "date (primer dia del mes)")
L("B02", ARCH, "", "numericos", "Numeros como texto con separador de miles (',' o espacio) y 2 decimales; separador de campos ';'", "", "decimal")
L("B06", ARCH, "", "campo", "Nombres de campo con variantes (mayusculas, guion, sin acento, espacio final)", "", "nombre canonico")

ARCH = "produccion_aceite_ancho.csv"
cols = [str(m) for m in meses]
orow = []
for campo, *_ in CAMPOS:
    sub = oil[oil.campo == campo]
    d = dict(campo=campo, unidad="kbd")
    for m, v in zip(cols, sub.aceite_kbd): d[m] = f"{v:.2f}".replace(".", ",") if rng.random() < .1 else f"{v:.2f}"
    orow.append(d)
for r in orow:
    for m in rng.choice(cols, size=2, replace=False):
        old = r[m]; r[m] = str(rng.choice(["", "s/d"])); L("A01", ARCH, "", f"{r['campo']}/{m}", "Celda vacia o 's/d' en matriz ancha", r[m], old)
tot = dict(campo="TOTAL", unidad="kbd")
for m in cols: tot[m] = f"{oil[oil.periodo==m].aceite_kbd.sum():.2f}"
orow.append(tot); orow.append(dict(campo="Nota: cifras preliminares", unidad=""))
pd.DataFrame(orow, dtype=str).fillna("").to_csv(os.path.join(SUCIOS, ARCH), index=False, encoding="utf-8")
L("A02", ARCH, "", "(estructura)", "Matriz ANCHA (un mes por columna): despivotar columnas; fila TOTAL y fila de nota al final: quitarlas", "", "")
L("A03", ARCH, "", "valores", "Algunos decimales con coma dentro de una columna por lo demas con punto", "", "")

# ------------------------------------------------------------------ 5) SATELITE (inspirado en VIIRS Nightfire)
ARCH = "vnf_detecciones_sinteticas.csv"
sat = []
for f in flares:
    vols = clean_daily[clean_daily.id_quemador == f["id"]].set_index("fecha").volumen_mmpcd
    for d, v in vols.items():
        if v <= 0.05 or rng.random() > .62: continue
        rh = 0.9 * (v ** 0.8) * float(rng.lognormal(0, .20))
        t = datetime.combine(d, datetime.min.time()) + timedelta(hours=7, minutes=int(rng.integers(0, 50)), seconds=int(rng.integers(0, 60)))
        sat.append(dict(fecha_utc=t, lat=f["lat"] + float(rng.normal(0, .0012)), lon=f["lon"] + float(rng.normal(0, .0012)),
                        temp_bb_k=round(float(rng.normal(1750, 150)), 0), rh_mw=round(rh, 3), cloud_mask=0,
                        satelite=str(rng.choice(["NPP", "NOAA-20"])), _id=f["id"]))
sd = pd.DataFrame(sat)
nube = sd.sample(frac=.05, random_state=3).copy(); nube["cloud_mask"] = 1; nube["rh_mw"] = np.nan; nube["temp_bb_k"] = np.nan
sd = pd.concat([sd, nube], ignore_index=True).sort_values(["fecha_utc", "_id"]).reset_index(drop=True)
sd[["fecha_utc", "lat", "lon", "temp_bb_k", "rh_mw", "cloud_mask", "satelite", "_id"]].rename(columns={"_id": "id_verdad"}).to_csv(
    os.path.join(LIMPIO, "vnf_verdad_con_id.csv"), index=False)
sd = sd.drop(columns="_id")
so = sd.astype(object)
for i in range(len(so)):
    k = int(rng.choice(3, p=[.7, .2, .1])); t = sd.at[i, "fecha_utc"]
    so.at[i, "fecha_utc"] = t.strftime("%Y-%m-%dT%H:%M:%SZ") if k == 0 else (t.strftime("%Y-%m-%d %H:%M:%S") if k == 1 else t.strftime("%d/%m/%Y %H:%M"))
    if rng.random() < .03:
        so.at[i, "lat"] = str(round(sd.at[i, "lat"], 5)).replace(".", ","); so.at[i, "lon"] = str(round(sd.at[i, "lon"], 5)).replace(".", ",")
ix = rng.choice(len(so), size=6, replace=False)
for j in ix[:3]:
    so.at[int(j), "lat"] = 0; so.at[int(j), "lon"] = 0; L("S02", ARCH, int(j) + 2, "lat/lon", "Coordenadas 0,0 (valor de relleno)", "0,0", "descartar")
for j in ix[3:]:
    so.at[int(j), "temp_bb_k"] = -999; L("S03", ARCH, int(j) + 2, "temp_bb_k", "Temperatura centinela -999", "-999", "nulo")
for j in rng.choice(len(so), size=5, replace=False):
    so.at[int(j), "rh_mw"] = -abs(float(so.at[int(j), "rh_mw"])) if not pd.isna(so.at[int(j), "rh_mw"]) else 0.0; L("S04", ARCH, int(j) + 2, "rh_mw", "Potencia radiante negativa", "", "")
so = pd.concat([so, so.sample(30, random_state=9)], ignore_index=True)
L("S05", ARCH, "", "(filas)", "30 filas duplicadas exactas", "", "eliminar")
so.to_csv(os.path.join(SUCIOS, ARCH), index=False, encoding="utf-8")
L("S01", ARCH, "", "fecha_utc", "Formatos de fecha-hora mezclados: ISO con T/Z, con espacio, dd/mm/aaaa hh:mm", "", "datetime UTC")
L("S06", ARCH, "", "lat/lon", "Detecciones SIN id de quemador: asociar al catalogo por cercania (<= ~500 m); ~3% con coma decimal", "", "id_quemador")
L("S07", ARCH, "", "cloud_mask", "Filas con cloud_mask=1 (nube) traen RH y temperatura nulos: no son detecciones validas", "", "")

# ------------------------------------------------------------------ 6) HENRY HUB (mixto real/sintetico)
ARCH = "henry_hub_mensual.csv"
REAL = {"2024-01": 3.25, "2024-03": 1.51, "2025-07": 3.20, "2025-08": 2.91, "2025-09": 2.97, "2025-10": 3.19, "2025-11": 3.79,
        "2025-12": 4.26, "2026-01": 7.72, "2026-02": 3.62, "2026-03": 3.04, "2026-04": 2.77, "2026-05": 2.94, "2026-06": 3.15}
hh = []; hh_c = []
for m in pd.period_range("2024-01", "2026-11", freq="M"):
    ms = str(m)
    if ms in REAL: p, o = REAL[ms], "real_EIA_FRED"
    else: p, o = round(float(rng.uniform(1.6, 3.4)), 2), "sintetico"
    hh_c.append(dict(periodo=ms, precio_usd_mmbtu=p, origen=o))
    k = int(rng.choice(4, p=[.4, .25, .2, .15]))
    ps = f"{p:.2f}" if k == 0 else (f"${p:.2f}" if k == 1 else (f"{p:.2f}".replace(".", ",") if k == 2 else f"{p:.2f} USD"))
    hh.append(dict(mes=per_s(m), precio_usd_mmbtu=ps, origen=o))
pd.DataFrame(hh).to_csv(os.path.join(SUCIOS, ARCH), index=False)
pd.DataFrame(hh_c).to_csv(os.path.join(LIMPIO, "henry_hub_limpio.csv"), index=False)
L("H01", ARCH, "", "precio_usd_mmbtu", "Precio como texto: '$', coma decimal o sufijo 'USD'", "", "decimal")
L("H02", ARCH, "", "origen", "Mezcla de meses reales (EIA/FRED) y sinteticos: filtrar/etiquetar; reemplazar por la serie completa de EIA cuando la descargues", "", "")

# ------------------------------------------------------------------ 7) PARAMETROS (limpio, de referencia)
pd.DataFrame([
    ("mmpc_a_m3", 28316.85, "m3 por MMscf", "Conversion de volumen (1 ft3 = 0.0283168 m3)", "verificado: constante fisica; revisar condiciones estandar de cada operador"),
    ("poder_calorifico", 1037, "Btu/scf", "Valor tipico citado por EPA para gas natural", "por verificar contra EPA GHG Emission Factors Hub"),
    ("factor_co2_gas_natural", 53.06, "kg CO2/MMBtu", "Factor de combustion de gas natural (EPA)", "por verificar contra EPA GHG Emission Factors Hub"),
    ("eficiencia_combustion", 0.98, "fraccion", "Supuesto didactico de quemador bien operado", "supuesto"),
    ("fraccion_ch4", 0.85, "fraccion volumetrica", "Supuesto sintetico", "supuesto"),
    ("densidad_ch4", 0.68, "kg/m3", "Aprox. a 15 C y 1 atm", "por verificar"),
    ("gwp100_ch4", 28, "adimensional", "IPCC AR5 (AR6 fosil: 29.8)", "por verificar contra IPCC"),
    ("meta_aprovechamiento", 0.98, "fraccion", "Meta citada en prensa y regulacion mexicana de aprovechamiento de gas asociado", "por verificar texto vigente (CNH->CNE)"),
], columns=["parametro", "valor", "unidad", "fuente_o_nota", "estado_verificacion"]).to_csv(os.path.join(SUCIOS, "parametros_emision.csv"), index=False, encoding="utf-8")

# ------------------------------------------------------------------ CLAVE
key = pd.DataFrame(LOG)
key.to_csv(os.path.join(BASE, "verificacion", "clave_defectos.csv"), index=False, encoding="utf-8")
print("Archivos sucios:")
for fn in sorted(os.listdir(SUCIOS)):
    print(f"  {fn:40s} {os.path.getsize(os.path.join(SUCIOS, fn))/1024:8.0f} KB")
print(f"Defectos registrados: {len(key)}  (por archivo:)")
print(key.groupby('archivo').size().to_string())
print("Lecturas limpias:", len(clean_daily), "| eventos:", len(events), "| detecciones sat:", len(so))
tot = clean_daily.groupby("fecha").volumen_mmpcd.sum()
print("Quema total diaria MMpcd  2024: %.0f | 2025: %.0f | 2026: %.0f" % tuple(tot[pd.to_datetime(tot.index).year == y].mean() for y in (2024, 2025, 2026)))
b = bal.groupby("periodo")[["gas_producido_mmpcd", "quema_reportada_mmpcd"]].sum()
print("Aprovechamiento global (min / ultimo mes): %.1f%% / %.1f%%" % (100 * (1 - b.quema_reportada_mmpcd / b.gas_producido_mmpcd).min(), 100 * (1 - b.iloc[-1].quema_reportada_mmpcd / b.iloc[-1].gas_producido_mmpcd)))
