"""
ANÁLISIS DE RENDIMIENTO ACADÉMICO UNIVERSITARIO
================================================
Solo usa bibliotecas estándar de Python (csv, collections, statistics, webbrowser).
No requiere instalar nada externo.

Uso:
  python analisis_rendimiento.py

Genera:
  - Reporte en consola
  - reporte.html  →  dashboard visual con la plantilla
"""

import csv
import statistics
import webbrowser
import os
from collections import defaultdict

# ─────────────────────────────────────────────
# CONFIGURACIÓN
# ─────────────────────────────────────────────
ARCHIVO_CSV            = "datos_rendimiento_universidad.csv"
ARCHIVO_HTML           = "reporte.html"
MINIMO_APROBATORIO     = 6.0
UMBRAL_RIESGO_MATERIA  = 0.30
UMBRAL_RIESGO_ALUMNO   = 6.5

# ─────────────────────────────────────────────
# UTILIDADES CONSOLA
# ─────────────────────────────────────────────
def separador(char="─", ancho=57): print(char * ancho)
def titulo(texto):
    separador("═"); print(f"  {texto}"); separador("═")
def barra_horizontal(valor, maximo, ancho=30):
    lleno = int((valor / maximo) * ancho) if maximo > 0 else 0
    return "█" * lleno + "░" * (ancho - lleno)

# ─────────────────────────────────────────────
# 1. CARGA DE DATOS
# ─────────────────────────────────────────────
def cargar_datos(ruta):
    datos = []
    with open(ruta, newline='', encoding='utf-8') as f:
        for fila in csv.DictReader(f):
            datos.append({
                'id'          : int(fila['id_estudiante']),
                'carrera'     : fila['carrera'].strip(),
                'materia'     : fila['materia'].strip(),
                'calificacion': float(fila['calificacion']),
                'semestre'    : int(fila['semestre']),
                'año'         : int(fila['año']),
            })
    titulo("ANÁLISIS DE RENDIMIENTO ACADÉMICO UNIVERSITARIO")
    print(f"  Registros cargados : {len(datos)}")
    print(f"  Carreras           : {len(set(d['carrera'] for d in datos))}")
    print(f"  Materias           : {len(set(d['materia'] for d in datos))}")
    print(f"  Años               : {sorted(set(d['año'] for d in datos))}")
    separador("═")
    return datos

# ─────────────────────────────────────────────
# 2. MATERIAS CON MAYOR ÍNDICE DE REPROBACIÓN
# ─────────────────────────────────────────────
def analizar_reprobacion(datos):
    print("\n── 1. MATERIAS CON MAYOR ÍNDICE DE REPROBACIÓN ────")
    por_materia = defaultdict(list)
    for d in datos:
        por_materia[d['materia']].append(d['calificacion'])

    resultados = []
    for materia, califs in por_materia.items():
        total      = len(califs)
        reprobados = sum(1 for c in califs if c < MINIMO_APROBATORIO)
        tasa       = reprobados / total
        promedio   = statistics.mean(califs)
        resultados.append((materia, total, reprobados, tasa, promedio))

    resultados.sort(key=lambda x: x[3], reverse=True)
    max_tasa = resultados[0][3] if resultados else 1

    for materia, total, reprobados, tasa, promedio in resultados:
        nivel = "ALTO" if tasa > 0.30 else "MEDIO" if tasa > 0.20 else "BAJO"
        barra = barra_horizontal(tasa, max_tasa)
        print(f"\n  {materia}")
        print(f"  {barra} {tasa*100:.1f}%  ({reprobados}/{total})  Prom: {promedio:.2f}  [{nivel}]")
    print()
    return resultados

# ─────────────────────────────────────────────
# 3. CARRERAS CON MAYOR PROMEDIO
# ─────────────────────────────────────────────
def analizar_promedios_carrera(datos):
    print("\n── 2. CARRERAS CON MAYOR PROMEDIO ─────────────────")
    por_carrera = defaultdict(list)
    for d in datos:
        por_carrera[d['carrera']].append(d['calificacion'])

    resultados = []
    for carrera, califs in por_carrera.items():
        resultados.append((carrera, statistics.mean(califs), min(califs), max(califs), len(califs)))
    resultados.sort(key=lambda x: x[1], reverse=True)

    medallas = {0: "[ORO]", 1: "[PLATA]", 2: "[BRONCE]"}
    for pos, (carrera, promedio, minimo, maximo, total) in enumerate(resultados):
        medalla = medallas.get(pos, f"   #{pos+1}")
        barra   = barra_horizontal(promedio, 10)
        print(f"\n  {medalla} {carrera}")
        print(f"         {barra} {promedio:.2f}  (min {minimo:.1f} – max {maximo:.1f}  |  {total} registros)")
    print()
    return resultados

# ─────────────────────────────────────────────
# 4. TENDENCIAS POR SEMESTRE
# ─────────────────────────────────────────────
def analizar_tendencias(datos):
    print("\n── 3. TENDENCIAS POR SEMESTRE ──────────────────────")
    por_periodo = defaultdict(list)
    for d in datos:
        por_periodo[(d['año'], d['semestre'])].append(d['calificacion'])

    resultados = []
    for (año, sem) in sorted(por_periodo):
        califs   = por_periodo[(año, sem)]
        promedio = statistics.mean(califs)
        tasa_rep = sum(1 for c in califs if c < MINIMO_APROBATORIO) / len(califs)
        resultados.append((año, sem, promedio, tasa_rep))

    print(f"\n  {'Periodo':<12} {'Promedio':>8}  Gráfica              Rep%   Tendencia")
    separador()
    prev = None
    for año, sem, promedio, tasa_rep in resultados:
        flecha = "  --" if prev is None else (f"  ▲ +{promedio-prev:.2f}" if promedio > prev else f"  ▼ {promedio-prev:.2f}")
        barra  = barra_horizontal(promedio, 10, ancho=20)
        print(f"  {año}-S{sem:<7} {promedio:>8.2f}  {barra}  {tasa_rep*100:4.1f}%  {flecha}")
        prev = promedio
    print()
    return resultados

# ─────────────────────────────────────────────
# 5. RIESGOS ACADÉMICOS
# ─────────────────────────────────────────────
def analizar_riesgos(datos, rep_materias, stats_carrera):
    print("\n── 4. RIESGOS ACADÉMICOS ───────────────────────────")
    materias_criticas = {m for m, *_, tasa, _ in rep_materias if tasa >= UMBRAL_RIESGO_MATERIA}
    carreras_riesgo   = {c for c, prom, *_ in stats_carrera if prom < 7.0}

    por_alumno = defaultdict(lambda: {'califs': [], 'carrera': '', 'mat_criticas': set()})
    for d in datos:
        por_alumno[d['id']]['califs'].append(d['calificacion'])
        por_alumno[d['id']]['carrera'] = d['carrera']
        if d['materia'] in materias_criticas and d['calificacion'] < UMBRAL_RIESGO_ALUMNO:
            por_alumno[d['id']]['mat_criticas'].add(d['materia'])

    en_riesgo = []
    for id_est, info in por_alumno.items():
        prom = statistics.mean(info['califs'])
        if prom < UMBRAL_RIESGO_ALUMNO and info['mat_criticas']:
            en_riesgo.append((id_est, info['carrera'], prom, len(info['mat_criticas'])))
    en_riesgo.sort(key=lambda x: x[2])

    print(f"\n  Materias criticas (reprobacion >= {UMBRAL_RIESGO_MATERIA*100:.0f}%):")
    if materias_criticas:
        for m in materias_criticas: print(f"    [!] {m}")
    else:
        print("    [OK] Ninguna materia supera el umbral critico")

    print(f"\n  Carreras con promedio general < 7.0:")
    if carreras_riesgo:
        for c in carreras_riesgo:
            prom = next(p for car, p, *_ in stats_carrera if car == c)
            print(f"    [!] {c}  (promedio: {prom:.2f})")
    else:
        print("    [OK] Todas las carreras superan 7.0")

    print(f"\n  Estudiantes en riesgo individual ({len(en_riesgo)} encontrados):")
    if en_riesgo:
        print(f"  {'ID':>6}  {'Carrera':<32}  {'Promedio':>8}  Mat. criticas")
        separador()
        for id_est, carrera, prom, n_mat in en_riesgo[:15]:
            print(f"  {id_est:>6}  {carrera:<32}  {prom:>8.2f}  {n_mat}")
    else:
        print("    [OK] Ningun estudiante en riesgo critico")
    print()
    return en_riesgo

# ─────────────────────────────────────────────
# 6. RESUMEN EJECUTIVO
# ─────────────────────────────────────────────
def resumen_ejecutivo(datos, rep_materias, stats_carrera, en_riesgo):
    todas_califs  = [d['calificacion'] for d in datos]
    prom_general  = statistics.mean(todas_califs)
    pct_reprobado = sum(1 for c in todas_califs if c < MINIMO_APROBATORIO) / len(todas_califs)

    print()
    titulo("RESUMEN EJECUTIVO")
    print(f"  Promedio general           : {prom_general:.2f}")
    print(f"  % reprobacion global       : {pct_reprobado*100:.1f}%")
    print()
    print(f"  Mejor carrera              : {stats_carrera[0][0]}")
    print(f"                               Promedio {stats_carrera[0][1]:.2f}")
    print(f"  Carrera con menor promedio : {stats_carrera[-1][0]}")
    print(f"                               Promedio {stats_carrera[-1][1]:.2f}")
    print()
    print(f"  Materia mas reprobada      : {rep_materias[0][0]}  ({rep_materias[0][3]*100:.1f}%)")
    print(f"  Materia menos reprobada    : {rep_materias[-1][0]}  ({rep_materias[-1][3]*100:.1f}%)")
    print()
    print(f"  Estudiantes en riesgo      : {len(en_riesgo)}")
    separador("═")

# ═════════════════════════════════════════════
# 7. GENERADOR DE REPORTE HTML
# ═════════════════════════════════════════════
def generar_html(datos, rep_materias, stats_carrera, tendencia, en_riesgo):
    """Toma los resultados ya calculados e inyecta los datos en la plantilla HTML."""

    todas_califs  = [d['calificacion'] for d in datos]
    prom_general  = statistics.mean(todas_califs)
    pct_reprobado = sum(1 for c in todas_califs if c < MINIMO_APROBATORIO) / len(todas_califs)

    # Tendencia vs semestre anterior
    if len(tendencia) >= 2:
        diff = tendencia[-1][2] - tendencia[-2][2]
        icono_tend = "trending_up" if diff >= 0 else "trending_down"
        color_tend = "text-green-600" if diff >= 0 else "text-red-500"
        texto_tend = f"{'+'if diff>=0 else ''}{diff:.2f} vs semestre anterior"
    else:
        icono_tend, color_tend, texto_tend = "trending_flat", "text-slate-400", "Sin datos previos"

    # ── Bloques HTML dinámicos ────────────────

    # Barras de reprobación
    bars_rep = ""
    for materia, total, reprobados, tasa, promedio in rep_materias:
        pct = tasa * 100
        color = "bg-red-400" if tasa > 0.30 else "bg-orange-400" if tasa > 0.20 else "bg-indigo-400"
        bars_rep += f"""
        <div class="space-y-2">
            <div class="flex justify-between text-xs font-medium">
                <span class="text-slate-600">{materia}</span>
                <span class="text-slate-900">{pct:.1f}%</span>
            </div>
            <div class="w-full bg-slate-100 h-2.5 rounded-full overflow-hidden">
                <div class="{color} h-full rounded-full" style="width:{max(pct,2):.1f}%"></div>
            </div>
        </div>"""

    # Barras de carreras
    opacidades = ["bg-indigo-500", "bg-indigo-400", "bg-indigo-300", "bg-indigo-200"]
    bars_carr = ""
    for i, (carrera, promedio, minimo, maximo, total) in enumerate(stats_carrera):
        pct  = promedio / 10 * 100
        nom  = carrera.replace("Ingeniería ", "Ing. ")
        op   = opacidades[i] if i < len(opacidades) else "bg-indigo-100"
        bars_carr += f"""
        <div>
            <div class="flex justify-between text-xs mb-2">
                <span class="text-slate-600 font-medium">{nom}</span>
                <span class="font-bold text-slate-900">{promedio:.2f}</span>
            </div>
            <div class="w-full bg-slate-100 h-8 rounded-lg overflow-hidden flex items-center">
                <div class="{op} h-full rounded-r-sm" style="width:{pct:.1f}%"></div>
            </div>
        </div>"""

    # SVG de tendencia
    W, H, pad = 500, 100, 5
    promedios = [t[2] for t in tendencia]
    if len(promedios) > 1:
        min_p = min(promedios) - 0.5
        max_p = max(promedios) + 0.5
        def to_x(i): return i / (len(promedios) - 1) * W
        def to_y(v): return H - pad - ((v - min_p) / (max_p - min_p)) * (H - pad * 2)
        pts = [(to_x(i), to_y(v)) for i, v in enumerate(promedios)]
        line_d = " ".join(f"{'M' if i==0 else 'L'}{x:.1f},{y:.1f}" for i,(x,y) in enumerate(pts))
        area_d = line_d + f" L{pts[-1][0]:.1f},{H} L0,{H} Z"
        dots   = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#4f46e5"/>' for x,y in pts)
    else:
        line_d = area_d = dots = ""

    # Labels SVG (máx 6)
    step = max(1, len(tendencia) // 6)
    labels_tend = " ".join(
        f"<span>{t[0]}-S{t[1]}</span>"
        for i, t in enumerate(tendencia)
        if i % step == 0 or i == len(tendencia) - 1
    )

    # Filas tabla riesgo
    if en_riesgo:
        filas_riesgo = ""
        for id_est, carrera, prom, n_mat in en_riesgo:
            nom = carrera.replace("Ingeniería ", "Ing. ")
            filas_riesgo += f"""
            <tr class="hover:bg-slate-50 transition-colors">
                <td class="px-6 py-4 text-sm font-semibold text-slate-900">#{id_est}</td>
                <td class="px-6 py-4 text-sm text-slate-600">{nom}</td>
                <td class="px-6 py-4 text-sm text-slate-600">Materias críticas: {n_mat}</td>
                <td class="px-6 py-4 text-center">
                    <span class="text-sm font-bold text-red-600">{prom:.2f}</span>
                </td>
                <td class="px-6 py-4 text-right">
                    <span class="px-2 py-0.5 rounded-full bg-red-100 text-red-700 text-[10px] font-bold">ALERTA</span>
                </td>
            </tr>"""
    else:
        filas_riesgo = """
            <tr>
                <td colspan="5" class="px-6 py-8 text-center text-slate-400 text-sm">
                    ✅ No se detectaron estudiantes en riesgo académico
                </td>
            </tr>"""

    # ── Plantilla HTML completa ───────────────
    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="utf-8" />
    <meta content="width=device-width, initial-scale=1.0" name="viewport" />
    <title>Academic Performance Dashboard</title>
    <script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
    <link href="https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500;600;700&display=swap" rel="stylesheet" />
    <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet" />
    <style type="text/tailwindcss">
        :root {{
            --primary-color: #4f46e5;
            --bg-soft: #f8fafc;
            --card-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.05), 0 2px 4px -2px rgb(0 0 0 / 0.05);
        }}
        body {{ font-family: 'Lexend', sans-serif; background-color: var(--bg-soft); }}
    </style>
    <script>
        tailwind.config = {{
            theme: {{
                extend: {{
                    colors: {{
                        "primary": "#4f46e5",
                        "accent-blue": "#e0f2fe",
                        "accent-red": "#fef2f2",
                        "accent-orange": "#fff7ed",
                        "accent-green": "#f0fdf4",
                    }},
                }},
            }},
        }}
    </script>
</head>

<body class="text-slate-800 antialiased">
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">

        <!-- ENCABEZADO -->
        <div class="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-8">
            <div>
                <h1 class="text-2xl font-bold text-slate-900">Rendimiento Académico</h1>
                <p class="text-sm text-slate-400 mt-0.5">
                    {len(datos)} registros &nbsp;·&nbsp;
                    {len(set(d['carrera'] for d in datos))} carreras &nbsp;·&nbsp;
                    {len(set(d['materia'] for d in datos))} materias &nbsp;·&nbsp;
                    Años {min(d['año'] for d in datos)}–{max(d['año'] for d in datos)}
                </p>
            </div>
            <div class="flex flex-wrap gap-3">
                <div class="flex flex-col gap-1">
                    <label class="text-[10px] font-bold text-slate-400 uppercase ml-1">Carrera</label>
                    <select class="form-select text-sm border-slate-200 rounded-lg bg-white focus:ring-primary focus:border-primary min-w-[180px]">
                        <option>Todas las Carreras</option>
                        {"".join(f"<option>{c}</option>" for c in sorted(set(d['carrera'] for d in datos)))}
                    </select>
                </div>
                <div class="flex flex-col gap-1">
                    <label class="text-[10px] font-bold text-slate-400 uppercase ml-1">Año</label>
                    <select class="form-select text-sm border-slate-200 rounded-lg bg-white focus:ring-primary focus:border-primary min-w-[100px]">
                        {"".join(f"<option>{a}</option>" for a in sorted(set(d['año'] for d in datos), reverse=True))}
                    </select>
                </div>
                <button class="self-end px-4 py-2 bg-primary text-white text-sm font-semibold rounded-lg hover:bg-indigo-700 transition-colors shadow-sm flex items-center gap-2">
                    <span class="material-symbols-outlined text-lg">download</span>Export Data
                </button>
            </div>
        </div>

        <!-- KPI CARDS -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
                <div class="flex justify-between items-start">
                    <div>
                        <p class="text-slate-500 text-sm font-medium">Promedio General</p>
                        <h3 class="text-3xl font-bold text-slate-900 mt-1">{prom_general:.2f}</h3>
                    </div>
                    <div class="p-3 rounded-lg bg-accent-blue text-blue-600">
                        <span class="material-symbols-outlined">grade</span>
                    </div>
                </div>
                <div class="mt-4 flex items-center gap-2 {color_tend} text-xs font-bold">
                    <span class="material-symbols-outlined text-sm">{icono_tend}</span>
                    <span>{texto_tend}</span>
                </div>
            </div>

            <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
                <div class="flex justify-between items-start">
                    <div>
                        <p class="text-slate-500 text-sm font-medium">Tasa de Reprobación</p>
                        <h3 class="text-3xl font-bold text-slate-900 mt-1">{pct_reprobado*100:.1f}%</h3>
                    </div>
                    <div class="p-3 rounded-lg bg-accent-red text-red-600">
                        <span class="material-symbols-outlined">assignment_late</span>
                    </div>
                </div>
                <div class="mt-4 flex items-center gap-2 text-slate-500 text-xs">
                    <span class="font-bold text-red-500">Mayor índice:</span>
                    <span>{rep_materias[0][0]} ({rep_materias[0][3]*100:.1f}%)</span>
                </div>
            </div>

            <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
                <div class="flex justify-between items-start">
                    <div>
                        <p class="text-slate-500 text-sm font-medium">Alumnos en Riesgo</p>
                        <h3 class="text-3xl font-bold text-slate-900 mt-1">{str(len(en_riesgo)).zfill(2)}</h3>
                    </div>
                    <div class="p-3 rounded-lg bg-accent-orange text-orange-600">
                        <span class="material-symbols-outlined">warning</span>
                    </div>
                </div>
                <div class="mt-4 flex items-center gap-2 text-orange-600 text-xs font-bold">
                    <span class="material-symbols-outlined text-sm">group</span>
                    <span>Promedio individual &lt; {UMBRAL_RIESGO_ALUMNO}</span>
                </div>
            </div>
        </div>

        <!-- GRÁFICAS -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">

            <!-- Reprobación por materia -->
            <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
                <h4 class="font-bold text-slate-900 mb-6 flex items-center gap-2">
                    Materias con mayor reprobación
                    <span class="text-xs font-normal text-slate-400">(Tasa %)</span>
                </h4>
                <div class="space-y-6">
                    {bars_rep}
                </div>
            </div>

            <!-- Tendencia por semestre -->
            <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
                <div class="flex justify-between items-center mb-6">
                    <h4 class="font-bold text-slate-900">Tendencia por Semestre</h4>
                    <div class="flex items-center gap-1.5 text-xs text-slate-500 font-medium">
                        <span class="size-2.5 bg-primary rounded-full"></span>Promedio Global
                    </div>
                </div>
                <div class="relative h-48 w-full mt-4 flex flex-col">
                    <svg class="w-full h-full overflow-visible" preserveAspectRatio="none" viewBox="0 0 500 100">
                        <defs>
                            <linearGradient id="lineGrad" x1="0%" x2="0%" y1="0%" y2="100%">
                                <stop offset="0%" style="stop-color:#4f46e5;stop-opacity:0.2"></stop>
                                <stop offset="100%" style="stop-color:#4f46e5;stop-opacity:0"></stop>
                            </linearGradient>
                        </defs>
                        <line stroke="#f1f5f9" stroke-width="1" x1="0" x2="500" y1="20" y2="20"></line>
                        <line stroke="#f1f5f9" stroke-width="1" x1="0" x2="500" y1="40" y2="40"></line>
                        <line stroke="#f1f5f9" stroke-width="1" x1="0" x2="500" y1="60" y2="60"></line>
                        <line stroke="#f1f5f9" stroke-width="1" x1="0" x2="500" y1="80" y2="80"></line>
                        <path d="{area_d}" fill="url(#lineGrad)"></path>
                        <path d="{line_d}" fill="none" stroke="#4f46e5" stroke-linecap="round" stroke-linejoin="round" stroke-width="3"></path>
                        {dots}
                    </svg>
                    <div class="flex justify-between mt-6 text-[10px] text-slate-400 font-bold uppercase tracking-widest">
                        {labels_tend}
                    </div>
                </div>
            </div>
        </div>

        <!-- CARRERAS + TABLA RIESGO -->
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">

            <!-- Promedios por carrera -->
            <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm lg:col-span-1">
                <h4 class="font-bold text-slate-900 mb-6">Carreras con mayor promedio</h4>
                <div class="space-y-6">
                    {bars_carr}
                </div>
            </div>

            <!-- Tabla de riesgo -->
            <div class="bg-white rounded-xl border border-slate-200 shadow-sm lg:col-span-2 overflow-hidden flex flex-col">
                <div class="p-6 border-b border-slate-100 flex justify-between items-center">
                    <div>
                        <h4 class="font-bold text-slate-900">Alumnos en Riesgo Académico</h4>
                        <p class="text-xs text-slate-500">Promedio individual &lt; {UMBRAL_RIESGO_ALUMNO} en materias críticas</p>
                    </div>
                    <span class="px-2 py-1 bg-accent-red text-red-600 text-[10px] font-bold rounded uppercase tracking-wider">Acción Crítica</span>
                </div>
                <div class="overflow-x-auto">
                    <table class="w-full text-left">
                        <thead class="bg-slate-50 text-slate-500 text-[10px] font-bold uppercase tracking-wider">
                            <tr>
                                <th class="px-6 py-4">ID Estudiante</th>
                                <th class="px-6 py-4">Carrera</th>
                                <th class="px-6 py-4">Detalle</th>
                                <th class="px-6 py-4 text-center">Promedio</th>
                                <th class="px-6 py-4 text-right">Estatus</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y divide-slate-100">
                            {filas_riesgo}
                        </tbody>
                    </table>
                </div>
                <div class="p-4 bg-slate-50 border-t border-slate-100 text-center">
                    <span class="text-xs text-slate-400">{len(en_riesgo)} caso(s) detectado(s) · Generado por analisis_rendimiento.py</span>
                </div>
            </div>
        </div>

    </main>
</body>
</html>"""

    with open(ARCHIVO_HTML, 'w', encoding='utf-8') as f:
        f.write(html)

    ruta_abs = os.path.abspath(ARCHIVO_HTML)
    print(f"\n  📄 Reporte HTML generado → {ruta_abs}")
    webbrowser.open(f"file://{ruta_abs}")

# ─────────────────────────────────────────────
# PROGRAMA PRINCIPAL
# ─────────────────────────────────────────────
def main():
    datos         = cargar_datos(ARCHIVO_CSV)
    rep_materias  = analizar_reprobacion(datos)
    stats_carrera = analizar_promedios_carrera(datos)
    tendencia     = analizar_tendencias(datos)
    en_riesgo     = analizar_riesgos(datos, rep_materias, stats_carrera)
    resumen_ejecutivo(datos, rep_materias, stats_carrera, en_riesgo)
    generar_html(datos, rep_materias, stats_carrera, tendencia, en_riesgo)

if __name__ == "__main__":
    main()