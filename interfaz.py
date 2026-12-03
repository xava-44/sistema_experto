import tkinter as tk
from tkinter import ttk, messagebox
import version2 as se
import io
from contextlib import redirect_stdout

# ==========================================
# PALETA Y FUENTES
# ==========================================
FONDO = "#0E151D"
PANEL = "#17222E"
PANEL2 = "#213041"
VERDE = "#20D69B"
VERDE_H = "#16B982"
VERDE_OSC = "#17A67A"
TEXTO = "#F5F7FA"
SECUNDARIO = "#9AA9B8"
BORDE = "#2E3F52"
ALERTA = "#F5B642"

F_TITULO = ("Segoe UI", 24, "bold")
F_H2 = ("Segoe UI", 15, "bold")
F_NORMAL = ("Segoe UI", 10)
F_BOLD = ("Segoe UI", 10, "bold")
F_PEQ = ("Segoe UI", 9)
F_GRANDE = ("Segoe UI", 20, "bold")

ventana = tk.Tk()
ventana.title("FIT EXPERT | Sistema Experto")
ventana.geometry("1050x760")
ventana.minsize(900, 680)
ventana.configure(bg=FONDO)

# Estilos ttk (solo para barra de progreso y scrollbar)
estilo = ttk.Style()
estilo.theme_use("clam")
estilo.configure(
    "Verde.Horizontal.TProgressbar",
    troughcolor=PANEL, background=VERDE, bordercolor=PANEL,
    lightcolor=VERDE, darkcolor=VERDE, thickness=8,
)
estilo.configure(
    "Vertical.TScrollbar",
    background=BORDE, troughcolor=FONDO, bordercolor=FONDO,
    arrowcolor=SECUNDARIO, relief="flat",
)
estilo.map("Vertical.TScrollbar", background=[("active", SECUNDARIO)])


# ==========================================
# COMPONENTES REUTILIZABLES
# ==========================================
def tarjeta(parent, **kw):
    return tk.Frame(
        parent, bg=PANEL, highlightbackground=BORDE,
        highlightthickness=1, **kw
    )


def etiqueta(parent, texto, fuente=F_NORMAL, color=TEXTO, bg=None, **kw):
    return tk.Label(
        parent, text=texto, font=fuente, fg=color,
        bg=bg if bg else parent["bg"], **kw
    )


def boton(parent, texto, comando, primario=True):
    bg = VERDE if primario else PANEL2
    fg = FONDO if primario else TEXTO
    hover = VERDE_H if primario else BORDE
    b = tk.Button(
        parent, text=texto, command=comando, bg=bg, fg=fg,
        activebackground=hover, activeforeground=fg, relief="flat",
        bd=0, cursor="hand2", font=F_BOLD, padx=22, pady=10,
    )
    b.bind("<Enter>", lambda e: b.config(bg=hover))
    b.bind("<Leave>", lambda e: b.config(bg=bg))
    return b


def entrada_estilizada(parent, width=22):
    return tk.Entry(
        parent, font=("Segoe UI", 12), width=width, bg=PANEL2, fg=TEXTO,
        insertbackground=TEXTO, relief="flat", highlightthickness=2,
        highlightbackground=BORDE, highlightcolor=VERDE,
    )


class ScrollFrame(tk.Frame):
    """Contenedor con scroll vertical y soporte de rueda del mouse."""

    def __init__(self, parent, bg=FONDO):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        barra = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.interior = tk.Frame(self.canvas, bg=bg)
        self.ventana_id = self.canvas.create_window(
            (0, 0), window=self.interior, anchor="nw"
        )
        self.interior.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.ventana_id, width=e.width),
        )
        self.canvas.bind("<Enter>", self._activar_rueda)
        self.canvas.bind("<Leave>", self._desactivar_rueda)

    def _activar_rueda(self, _):
        self.canvas.bind_all("<MouseWheel>", self._rueda)
        self.canvas.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))

    def _desactivar_rueda(self, _):
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Button-4>")
        self.canvas.unbind_all("<Button-5>")

    def _rueda(self, e):
        self.canvas.yview_scroll(int(-e.delta / 120), "units")

    def limpiar(self):
        for w in self.interior.winfo_children():
            w.destroy()
        self.canvas.yview_moveto(0)


# ==========================================
# ENCABEZADO + INDICADOR DE PASOS
# ==========================================
encabezado = tk.Frame(ventana, bg=FONDO)
encabezado.pack(fill="x", padx=30, pady=(18, 6))

etiqueta(encabezado, "FAT FIT ", F_TITULO, VERDE).pack()
etiqueta(
    encabezado, "Recomendación de rutinas de ejercicio personalizadas",
    F_NORMAL, SECUNDARIO
).pack(pady=(0, 12))

barra_pasos = tk.Frame(encabezado, bg=FONDO)
barra_pasos.pack()

NOMBRES_PASOS = ["Datos personales", "Evaluación física", "Resultados"]
chips_pasos = []

for i, nombre in enumerate(NOMBRES_PASOS):
    chip = tk.Label(
        barra_pasos, text=f"  {i + 1}  {nombre}  ", font=F_BOLD,
        padx=10, pady=6,
    )
    chip.pack(side="left", padx=4)
    chips_pasos.append(chip)
    if i < len(NOMBRES_PASOS) - 1:
        etiqueta(barra_pasos, "›", ("Segoe UI", 14), BORDE).pack(side="left")


# ==========================================
# CUERPO (PÁGINAS) Y PIE
# ==========================================
cuerpo = tk.Frame(ventana, bg=FONDO)
cuerpo.pack(fill="both", expand=True, padx=30, pady=8)

pie = tk.Frame(ventana, bg=FONDO)
pie.pack(fill="x", padx=30, pady=(0, 14))

pagina_datos = tk.Frame(cuerpo, bg=FONDO)
pagina_eval = tk.Frame(cuerpo, bg=FONDO)
pagina_res = tk.Frame(cuerpo, bg=FONDO)
paginas = [pagina_datos, pagina_eval, pagina_res]


def mostrar_paso(indice):
    for p in paginas:
        p.pack_forget()
    paginas[indice].pack(fill="both", expand=True)
    for i, chip in enumerate(chips_pasos):
        if i == indice:
            chip.config(bg=VERDE, fg=FONDO)
        elif i < indice:
            chip.config(bg=VERDE_OSC, fg=TEXTO)
        else:
            chip.config(bg=PANEL, fg=SECUNDARIO)


# ==========================================
# PASO 1: DATOS PERSONALES
# ==========================================
etiqueta(pagina_datos, "Cuéntanos sobre ti", F_H2).pack(anchor="w")
etiqueta(
    pagina_datos, "Estos datos se usan para calcular tu IMC y ajustar la rutina.",
    F_NORMAL, SECUNDARIO
).pack(anchor="w", pady=(2, 14))

tarj_form = tarjeta(pagina_datos)
tarj_form.pack(fill="x")
form = tk.Frame(tarj_form, bg=PANEL)
form.pack(fill="x", padx=28, pady=24)
form.columnconfigure((0, 1), weight=1, uniform="col")

entradas = {}


def crear_campo(clave, titulo, ayuda, fila, col):
    celda = tk.Frame(form, bg=PANEL)
    celda.grid(row=fila, column=col, sticky="ew", padx=12, pady=10)
    etiqueta(celda, titulo, F_BOLD, TEXTO).pack(anchor="w")
    e = entrada_estilizada(celda)
    e.pack(fill="x", pady=(6, 3), ipady=6)
    etiqueta(celda, ayuda, F_PEQ, SECUNDARIO).pack(anchor="w")
    entradas[clave] = e
    return e


crear_campo("peso", "Peso (kg)", "Entre 20 y 300", 0, 0)
crear_campo("altura", "Altura (metros)", "Ejemplo: 1.70", 0, 1)
crear_campo("edad", "Edad (años)", "Entre 10 y 100", 1, 0)
crear_campo("tiempo", "Tiempo disponible (minutos)", "Entre 5 y 180", 1, 1)

# Objetivo como botones de selección
objetivo = tk.StringVar(value="Bajar peso")

celda_obj = tk.Frame(form, bg=PANEL)
celda_obj.grid(row=2, column=0, columnspan=2, sticky="ew", padx=12, pady=(14, 4))
etiqueta(celda_obj, "Objetivo", F_BOLD).pack(anchor="w")

fila_obj = tk.Frame(celda_obj, bg=PANEL)
fila_obj.pack(fill="x", pady=(8, 0))

for texto, icono in [
    ("Bajar peso", "🔥"),
    ("Ganar fuerza", "🏋"),
    ("Flexibilidad", "🧘"),
]:
    tk.Radiobutton(
        fila_obj, text=f"{icono}  {texto}", variable=objetivo, value=texto,
        indicatoron=0, font=F_BOLD, bg=PANEL2, fg=TEXTO,
        selectcolor=VERDE_OSC, activebackground=BORDE, activeforeground=TEXTO,
        relief="flat", bd=0, padx=22, pady=12, cursor="hand2",
    ).pack(side="left", padx=(0, 10))

# Vista previa del IMC
tarj_imc = tk.Frame(pagina_datos, bg=PANEL2)
tarj_imc.pack(fill="x", pady=14)
lbl_imc_prev = etiqueta(
    tarj_imc, "IMC estimado: ingresa peso y altura", F_NORMAL, SECUNDARIO
)
lbl_imc_prev.pack(anchor="w", padx=18, pady=12)


def actualizar_imc(_=None):
    try:
        p = float(entradas["peso"].get())
        a = float(entradas["altura"].get())
        imc = p / (a * a)
        lbl_imc_prev.config(text=f"IMC estimado: {imc:.1f}", fg=VERDE)
    except (ValueError, ZeroDivisionError):
        lbl_imc_prev.config(
            text="IMC estimado: ingresa peso y altura", fg=SECUNDARIO
        )


entradas["peso"].bind("<KeyRelease>", actualizar_imc)
entradas["altura"].bind("<KeyRelease>", actualizar_imc)


def leer_datos():
    """Lee y valida los datos personales. Lanza ValueError con mensaje claro."""

    def numero(clave, nombre, tipo):
        texto = entradas[clave].get().strip().replace(",", ".")
        if not texto:
            raise ValueError(f"Ingresa tu {nombre}.")
        try:
            return tipo(texto)
        except ValueError:
            raise ValueError(f"El campo «{nombre}» debe ser un número válido.")

    peso = numero("peso", "peso", float)
    altura = numero("altura", "altura", float)
    edad = numero("edad", "edad", int)
    tiempo = numero("tiempo", "tiempo disponible", float)

    if not 20 <= peso <= 300:
        raise ValueError("El peso debe estar entre 20 y 300 kg.")
    if not 1.0 <= altura <= 2.5:
        raise ValueError("La altura debe estar entre 1 y 2.5 metros.")
    if not 10 <= edad <= 100:
        raise ValueError("La edad debe estar entre 10 y 100 años.")
    if not 5 <= tiempo <= 180:
        raise ValueError("El tiempo debe estar entre 5 y 180 minutos.")

    return {"peso": peso, "altura": altura, "edad": edad, "tiempo_disp": tiempo}


def ir_evaluacion():
    try:
        leer_datos()
        mostrar_paso(1)
    except ValueError as error:
        messagebox.showerror("Datos incorrectos", str(error))


nav1 = tk.Frame(pagina_datos, bg=FONDO)
nav1.pack(fill="x", side="bottom")
boton(nav1, "Continuar a evaluación  →", ir_evaluacion).pack(side="right")


# ==========================================
# PASO 2: EVALUACIÓN FÍSICA
# ==========================================
etiqueta(pagina_eval, "Evaluación de condición física", F_H2).pack(anchor="w")
etiqueta(
    pagina_eval,
    "Elige un valor de 0 (mínimo) a 3 (máximo) para cada pregunta.",
    F_NORMAL, SECUNDARIO,
).pack(anchor="w", pady=(2, 8))

fila_prog = tk.Frame(pagina_eval, bg=FONDO)
fila_prog.pack(fill="x", pady=(0, 8))
barra_prog = ttk.Progressbar(
    fila_prog, style="Verde.Horizontal.TProgressbar",
    maximum=len(se.PREGUNTAS), mode="determinate",
)
barra_prog.pack(side="left", fill="x", expand=True)
lbl_prog = etiqueta(fila_prog, f"0 / {len(se.PREGUNTAS)}", F_BOLD, VERDE)
lbl_prog.pack(side="right", padx=(12, 0))

nav2 = tk.Frame(pagina_eval, bg=FONDO)
nav2.pack(fill="x", side="bottom", pady=(10, 0))

scroll_preg = ScrollFrame(pagina_eval)
scroll_preg.pack(fill="both", expand=True)

respuestas = []


def actualizar_progreso(*_):
    contestadas = sum(1 for r in respuestas if r.get() != "")
    barra_prog["value"] = contestadas
    lbl_prog.config(text=f"{contestadas} / {len(se.PREGUNTAS)}")


for i, pregunta in enumerate(se.PREGUNTAS):
    fila = tarjeta(scroll_preg.interior)
    fila.pack(fill="x", pady=4, padx=(0, 10))

    etiqueta(
        fila, f"{i + 1}.  {pregunta}", F_NORMAL, TEXTO, bg=PANEL,
        wraplength=620, justify="left",
    ).pack(side="left", fill="x", expand=True, padx=16, pady=12)

    var = tk.StringVar(value="")
    var.trace_add("write", actualizar_progreso)
    respuestas.append(var)

    opciones = tk.Frame(fila, bg=PANEL)
    opciones.pack(side="right", padx=14)
    for v in range(4):
        tk.Radiobutton(
            opciones, text=str(v), variable=var, value=str(v),
            indicatoron=0, width=4, font=F_BOLD, bg=PANEL2, fg=TEXTO,
            selectcolor=VERDE_OSC, activebackground=BORDE,
            activeforeground=TEXTO, relief="flat", bd=0, pady=6,
            cursor="hand2",
        ).pack(side="left", padx=2)


# ==========================================
# PASO 3: RESULTADOS
# ==========================================
scroll_res = ScrollFrame(pagina_res)
scroll_res.pack(fill="both", expand=True)

nav3 = tk.Frame(pagina_res, bg=FONDO)
nav3.pack(fill="x", side="bottom", pady=(10, 0))


def tile(parent, titulo, valor, detalle, col):
    t = tarjeta(parent)
    t.grid(row=0, column=col, sticky="nsew", padx=5)
    etiqueta(t, titulo.upper(), F_PEQ, SECUNDARIO, bg=PANEL).pack(
        anchor="w", padx=16, pady=(14, 0)
    )
    etiqueta(t, str(valor), F_GRANDE, VERDE, bg=PANEL).pack(
        anchor="w", padx=16, pady=2
    )
    etiqueta(t, str(detalle), F_PEQ, TEXTO, bg=PANEL).pack(
        anchor="w", padx=16, pady=(0, 14)
    )


def mostrar_resultados(h, reglas):
    scroll_res.limpiar()
    raiz = scroll_res.interior

    contenedor = tk.Frame(raiz, bg=FONDO)
    contenedor.pack(fill="both", expand=True, padx=(0, 10))

    etiqueta(contenedor, "Tu rutina recomendada", F_H2).pack(anchor="w")
    etiqueta(
        contenedor, f"Objetivo: {h['objetivo'][0]}", F_NORMAL, SECUNDARIO
    ).pack(anchor="w", pady=(2, 12))

    # Tarjetas de métricas
    fila_tiles = tk.Frame(contenedor, bg=FONDO)
    fila_tiles.pack(fill="x")
    fila_tiles.columnconfigure((0, 1, 2, 3), weight=1, uniform="t")
    tile(fila_tiles, "IMC", h["imc"], h["cat_imc"], 0)
    tile(fila_tiles, "Nivel físico", h["nivel"], f"{h['puntaje']}/30 puntos", 1)
    tile(fila_tiles, "Intensidad", h["intensidad"], f"Grupo: {h['grupo_oms']}", 2)
    tile(fila_tiles, "Calorías", f"{h['calorias_totales']}", "kcal totales", 3)

    # Plan de entrenamiento
    duracion = round(h["num_ejercicios"] * h["seg_por_ejercicio"] / 60)

    plan = tarjeta(contenedor)
    plan.pack(fill="x", pady=12)
    etiqueta(plan, "PLAN DE ENTRENAMIENTO", F_PEQ, SECUNDARIO, bg=PANEL).pack(
        anchor="w", padx=16, pady=(14, 6)
    )
    grid_plan = tk.Frame(plan, bg=PANEL)
    grid_plan.pack(fill="x", padx=16, pady=(0, 14))
    grid_plan.columnconfigure((0, 1, 2, 3), weight=1, uniform="p")
    datos_plan = [
        ("Series", h["series"]),
        ("Min. por serie", h["min_serie"]),
        ("Descanso", f"{h['descanso_seg']} s"),
        ("Duración estimada", f"{duracion} min"),
    ]
    for c, (k, v) in enumerate(datos_plan):
        celda = tk.Frame(grid_plan, bg=PANEL)
        celda.grid(row=0, column=c, sticky="w")
        etiqueta(celda, k, F_PEQ, SECUNDARIO, bg=PANEL).pack(anchor="w")
        etiqueta(celda, str(v), ("Segoe UI", 13, "bold"), TEXTO, bg=PANEL).pack(
            anchor="w"
        )

    # Ejercicios
    ej = tarjeta(contenedor)
    ej.pack(fill="x")
    etiqueta(ej, "EJERCICIOS RECOMENDADOS", F_PEQ, SECUNDARIO, bg=PANEL).pack(
        anchor="w", padx=16, pady=(14, 6)
    )
    for i, (nombre, calorias) in enumerate(h["calorias_detalle"]):
        fila = tk.Frame(ej, bg=PANEL2 if i % 2 == 0 else PANEL)
        fila.pack(fill="x", padx=10, pady=1)
        etiqueta(fila, f"{i + 1}", F_BOLD, VERDE, bg=fila["bg"], width=3).pack(
            side="left", pady=8
        )
        etiqueta(fila, nombre, F_NORMAL, TEXTO, bg=fila["bg"]).pack(side="left")
        etiqueta(fila, f"{calorias} kcal", F_BOLD, SECUNDARIO, bg=fila["bg"]).pack(
            side="right", padx=14
        )
    tk.Frame(ej, bg=PANEL, height=10).pack()

    # Advertencia
    if "advertencia" in h:
        adv = tk.Frame(contenedor, bg="#33290F", highlightbackground=ALERTA,
                       highlightthickness=1)
        adv.pack(fill="x", pady=12)
        etiqueta(adv, "⚠  ADVERTENCIA", F_BOLD, ALERTA, bg="#33290F").pack(
            anchor="w", padx=16, pady=(12, 2)
        )
        etiqueta(
            adv, h["advertencia"], F_NORMAL, TEXTO, bg="#33290F",
            wraplength=840, justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 12))

    etiqueta(
        contenedor,
        "Proyecto educativo. No sustituye la valoración de un profesional de salud.",
        F_PEQ, SECUNDARIO, wraplength=840, justify="left",
    ).pack(anchor="w", pady=(8, 4))

    # Reglas ejecutadas (desplegable)
    caja_reglas = tk.Frame(contenedor, bg=FONDO)
    texto_reglas = tk.Text(
        caja_reglas, font=("Consolas", 10), wrap="word", bg=PANEL, fg=SECUNDARIO,
        relief="flat", padx=14, pady=12, height=14, highlightthickness=1,
        highlightbackground=BORDE,
    )
    texto_reglas.insert("1.0", reglas)
    texto_reglas.config(state="disabled")
    texto_reglas.pack(fill="x")

    visible = {"v": False}

    def alternar():
        if visible["v"]:
            caja_reglas.pack_forget()
            btn_reglas.config(text="▸  Ver reglas ejecutadas")
        else:
            caja_reglas.pack(fill="x", pady=(6, 10))
            btn_reglas.config(text="▾  Ocultar reglas ejecutadas")
        visible["v"] = not visible["v"]

    btn_reglas = tk.Button(
        contenedor, text="▸  Ver reglas ejecutadas", command=alternar,
        bg=FONDO, fg=VERDE, activebackground=FONDO, activeforeground=VERDE_H,
        relief="flat", bd=0, cursor="hand2", font=F_BOLD,
    )
    btn_reglas.pack(anchor="w", pady=(6, 0))


# ==========================================
# EJECUCIÓN DEL SISTEMA EXPERTO
# ==========================================
def ejecutar_sistema():
    try:
        hechos = leer_datos()

        opciones = {"Bajar peso": "1", "Ganar fuerza": "2", "Flexibilidad": "3"}
        hechos["objetivo"] = se.OBJETIVOS[opciones[objetivo.get()]]

        puntaje = 0
        for r in respuestas:
            if r.get() == "":
                raise ValueError("Debes responder las 10 preguntas.")
            puntaje += int(r.get())
        hechos["puntaje"] = puntaje

        registro = io.StringIO()
        with redirect_stdout(registro):
            hechos = se.motor_inferencia(hechos)

        mostrar_resultados(hechos, registro.getvalue())
        mostrar_paso(2)

    except ValueError as error:
        messagebox.showerror("Error", str(error))
    except Exception as error:
        messagebox.showerror(
            "Error del sistema", f"No se pudo generar la rutina:\n{error}"
        )


boton(nav2, "←  Volver", lambda: mostrar_paso(0), primario=False).pack(side="left")
boton(nav2, "Generar rutina  ✓", ejecutar_sistema).pack(side="right")


# ==========================================
# LIMPIAR / NUEVA CONSULTA
# ==========================================
def limpiar_sistema():
    for e in entradas.values():
        e.delete(0, tk.END)
    objetivo.set("Bajar peso")
    for r in respuestas:
        r.set("")
    scroll_res.limpiar()
    actualizar_imc()
    mostrar_paso(0)


boton(nav3, "←  Editar respuestas", lambda: mostrar_paso(1), primario=False).pack(
    side="left"
)
boton(nav3, "Nueva consulta", limpiar_sistema).pack(side="right")

boton(pie, "Limpiar sistema", limpiar_sistema, primario=False).pack(side="left")
etiqueta(
    pie, "Sistema experto de rutinas de ejercicio", F_PEQ, SECUNDARIO
).pack(side="right")


# ==========================================
# INICIAR
# ==========================================
mostrar_paso(0)
ventana.mainloop()