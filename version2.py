
import sys


ORDEN_INTENSIDAD = {
    "baja": 1,
    "moderada": 2,
    "alta": 3
}

ORDEN_NIVEL = {
    "principiante": 1,
    "intermedio": 2,
    "avanzado": 3
}


# nombre, tipo, METs, intensidad y nivel mínimo

EJERCICIOS = [
    # Cardio
    ("Caminata lenta", "cardio", 2.5, "baja", "principiante"),
    ("Marcha en el lugar", "cardio", 2.8, "baja", "principiante"),
    ("Caminata rápida", "cardio", 4.3, "moderada", "principiante"),
    ("Bicicleta estática", "cardio", 5.5, "moderada", "intermedio"),
    ("Jumping jacks", "cardio", 8.0, "alta", "intermedio"),
    ("Burpees", "cardio", 10.0, "alta", "avanzado"),
    ("Saltar la cuerda", "cardio", 11.0, "alta", "avanzado"),

    # Fuerza
    ("Flexiones en la pared", "fuerza", 2.5, "baja", "principiante"),
    ("Sentadilla con silla", "fuerza", 2.8, "baja", "principiante"),
    ("Puente de glúteos", "fuerza", 3.0, "moderada", "principiante"),
    ("Plancha", "fuerza", 4.0, "moderada", "intermedio"),
    ("Sentadillas", "fuerza", 5.0, "moderada", "intermedio"),
    ("Flexiones de brazos", "fuerza", 6.0, "moderada", "intermedio"),
    ("Zancadas con salto", "fuerza", 8.0, "alta", "avanzado"),
    ("Flexiones con palmada", "fuerza", 8.0, "alta", "avanzado"),

    # Flexibilidad
    ("Estiramiento de cuello", "flexibilidad", 2.0, "baja", "principiante"),
    ("Estiramiento de piernas", "flexibilidad", 2.3, "baja", "principiante"),
    ("Yoga gato-vaca", "flexibilidad", 2.5, "baja", "principiante"),
    ("Saludo al sol", "flexibilidad", 3.3, "moderada", "intermedio"),
    ("Yoga guerrero", "flexibilidad", 3.5, "moderada", "intermedio"),
    ("Yoga flow", "flexibilidad", 4.0, "moderada", "avanzado")
]


OBJETIVOS = {
    "1": ("bajar_peso", "cardio"),
    "2": ("ganar_fuerza", "fuerza"),
    "3": ("flexibilidad", "flexibilidad")
}

# (series, minutos por serie, descanso en segundos)

ESTRUCTURA_POR_NIVEL = {
    "principiante": (2, 1, 60),
    "intermedio": (3, 2, 30),
    "avanzado": (4, 2, 20)
}


PREGUNTAS = [
    "¿Cuántos días a la semana haces ejercicio? (0=ninguno, 3=5 o más)",
    "¿Puedes caminar 30 min sin parar? (0=no, 3=sí, con facilidad)",
    "¿Puedes subir 3 pisos de escaleras sin cansarte? (0=no, 3=sí, fácil)",
    "¿Cuántas flexiones/sentadillas puedes hacer seguidas? (0=ninguna, 3=más de 20)",
    "¿Qué tan seguido te agitas al hacer esfuerzo? (0=siempre, 3=casi nunca)",
    "¿Cuánto tiempo llevas entrenando? (0=nada, 3=más de 1 año)",
    "¿Puedes tocar la punta de tus pies sin doblar rodillas? (0=no, 3=con facilidad)",
    "¿Cómo te recuperas después de entrenar? (0=muy mal, 3=muy bien)",
    "¿Cómo describes tu energía diaria? (0=muy baja, 3=muy alta)",
    "¿Cómo calificas tu condición física general? (0=muy mala, 3=excelente)"
]


def calcular_imc(h):
    h["imc"] = round(h["peso"] / (h["altura"] ** 2), 1)



def clasificar_imc(h):

    imc = h["imc"]

    if imc < 18.5:
        h["cat_imc"] = "bajo peso"

    elif imc < 25:
        h["cat_imc"] = "normal"

    elif imc < 30:
        h["cat_imc"] = "sobrepeso"

    else:
        h["cat_imc"] = "obesidad"


def clasificar_nivel(h):

    puntaje = h["puntaje"]

    if puntaje <= 10:
        h["nivel"] = "principiante"

    elif puntaje <= 20:
        h["nivel"] = "intermedio"

    else:
        h["nivel"] = "avanzado"


def clasificar_edad(h):

    edad = h["edad"]

    if edad < 18:
        h["grupo_oms"] = "joven"

    elif edad < 65:
        h["grupo_oms"] = "adulto"

    else:
        h["grupo_oms"] = "adulto mayor"


def calcular_intensidad(h):

    categoria = h["cat_imc"]
    grupo = h["grupo_oms"]

    # La salud determina la intensidad inicial

    if categoria == "obesidad" or grupo == "adulto mayor":
        intensidad_salud = "baja"

    elif categoria == "sobrepeso" or categoria == "bajo peso":
        intensidad_salud = "moderada"

    else:
        intensidad_salud = "alta"

    # El nivel físico también limita la intensidad

    if h["nivel"] == "principiante":
        intensidad_nivel = "baja"

    elif h["nivel"] == "intermedio":
        intensidad_nivel = "moderada"

    else:
        intensidad_nivel = "alta"

    # Se elige la intensidad más baja por seguridad

    if ORDEN_INTENSIDAD[intensidad_salud] < ORDEN_INTENSIDAD[intensidad_nivel]:
        h["intensidad"] = intensidad_salud
    else:
        h["intensidad"] = intensidad_nivel


def calcular_estructura(h):

    nivel = h["nivel"]

    estructura = ESTRUCTURA_POR_NIVEL[nivel]

    h["series"] = estructura[0]
    h["min_serie"] = estructura[1]
    h["descanso_seg"] = estructura[2]



def calcular_num_ejercicios(h):

    tiempo_activo = h["series"] * h["min_serie"] * 60

    tiempo_descanso = h["series"] * h["descanso_seg"]

    tiempo_por_ejercicio = tiempo_activo + tiempo_descanso


    tiempo_total = h["tiempo_disp"] * 60

    
    numero = tiempo_total // tiempo_por_ejercicio

    h["seg_por_ejercicio"] = tiempo_por_ejercicio
    h["num_ejercicios"] = max(1, int(numero))


def determinar_tipo_ejercicio(h):

    h["tipo_ejercicio"] = h["objetivo"][1]


def seleccionar_ejercicios(h):

    candidatos = []


    for ejercicio in EJERCICIOS:

        nombre = ejercicio[0]
        tipo = ejercicio[1]
        intensidad = ejercicio[3]
        nivel_minimo = ejercicio[4]

        # El tipo debe coincidir con el objetivo
        if tipo != h["tipo_ejercicio"]:
            continue

        # La intensidad no debe superar la recomendada
        if ORDEN_INTENSIDAD[intensidad] > ORDEN_INTENSIDAD[h["intensidad"]]:
            continue

        # El nivel mínimo no debe superar el nivel del usuario
        if ORDEN_NIVEL[nivel_minimo] > ORDEN_NIVEL[h["nivel"]]:
            continue

        candidatos.append(ejercicio)

    # Ordenar ejercicios de mayor a menor intensidad

    candidatos.sort(
        key=lambda ejercicio: ORDEN_INTENSIDAD[ejercicio[3]],
        reverse=True
    )

    rutina = []

    for i in range(h["num_ejercicios"]):

        posicion = i % len(candidatos)

        rutina.append(candidatos[posicion])

    h["rutina"] = rutina


def calcular_calorias(h):

    # Calcular las horas de actividad
    minutos_activos = h["series"] * h["min_serie"]
    horas = minutos_activos / 60

    total = 0
    detalle = []

    for ejercicio in h["rutina"]:

        nombre = ejercicio[0]
        mets = ejercicio[2]

        # Fórmula para calcular calorías
        calorias = mets * h["peso"] * horas

        calorias = round(calorias, 1)

        detalle.append((nombre, calorias))

        total = total + calorias

    h["calorias_detalle"] = detalle
    h["calorias_totales"] = round(total, 1)


def generar_advertencia(h):

    if h["cat_imc"] == "bajo peso" and h["objetivo"][0] == "bajar_peso":

        h["advertencia"] = (
            "Tu IMC indica bajo peso; bajar más de peso no es recomendable. "
            "Consulta a un profesional."
        )



# ID, descripcion, prioridad, especificidad, condicion, accion

REGLAS = [

    ("R0",  "Calcular IMC",  100,  1, lambda h: "imc" not in h,  calcular_imc),

    ("R1", "Clasificar IMC", 90, 1, lambda h: "cat_imc" not in h,  clasificar_imc),

    ("R2", "Clasificar nivel fisico", 90, 1,lambda h: "nivel" not in h, clasificar_nivel),

    ("R3", "Clasificar grupo de edad", 90, 1,
     lambda h: "grupo_oms" not in h,
     clasificar_edad),

    ("R4", "Determinar intensidad recomendada", 80, 3,
     lambda h: "intensidad" not in h,
     calcular_intensidad),

    ("R5", "Determinar estructura del entrenamiento", 70, 1,
     lambda h: "series" not in h,
     calcular_estructura),

    ("R6", "Calcular cantidad de ejercicios", 60, 1,
     lambda h: "num_ejercicios" not in h,
     calcular_num_ejercicios),

    ("R7", "Determinar tipo de ejercicio", 60, 1,
     lambda h: "tipo_ejercicio" not in h,
     determinar_tipo_ejercicio),

    ("R8", "Seleccionar ejercicios", 50, 3,
     lambda h: "rutina" not in h,
     seleccionar_ejercicios),

    ("R9", "Calcular calorias", 40, 1,
     lambda h: "calorias_totales" not in h,
     calcular_calorias),

    ("R10", "Comprobar advertencias", 85, 3,
     lambda h: "advertencia" not in h
     and h.get("cat_imc") == "bajo peso"
     and h["objetivo"][0] == "bajar_peso",
     generar_advertencia)
]



def motor_inferencia(h):

    reglas_ejecutadas = set()

    while True:

        reglas_aplicables = []

        # 1. Evaluar todas las reglas
        for regla in REGLAS:

            id_regla = regla[0]
            prioridad = regla[2]
            especificidad = regla[3]
            condicion = regla[4]

            # Evitar repetir reglas
            if id_regla in reglas_ejecutadas:
                continue

            # Comprobar si la regla puede ejecutarse
            if condicion(h):

                reglas_aplicables.append(regla)

        # 2. Comprobar si existen reglas aplicables
        if not reglas_aplicables:
            print("\nNo existen mas reglas aplicables.")
            break

        # 3. Seleccionar la regla con mayor prioridad
        # En caso de empate, elegir la mas especifica

        regla_seleccionada = max(
            reglas_aplicables,
            key=lambda r: (r[2], r[3])
        )

        # 4. Obtener informacion de la regla
        id_regla = regla_seleccionada[0]
        descripcion = regla_seleccionada[1]
        prioridad = regla_seleccionada[2]
        especificidad = regla_seleccionada[3]
        accion = regla_seleccionada[5]

        # 5. Ejecutar la regla seleccionada
        accion(h)

        # 6. Registrar la regla ejecutada
        reglas_ejecutadas.add(id_regla)

        print(
            f"[{id_regla}] {descripcion} "
            f"| Prioridad: {prioridad} "
            f"| Especificidad: {especificidad}"
        )

    return h



def pedir_numero(texto, minimo, maximo, tipo=float):

    while True:

        try:
            valor = tipo(input(texto))

            if minimo <= valor <= maximo:
                return valor

        except ValueError:
            pass

        print(f"Ingresa un valor entre {minimo} y {maximo}.")


def capturar_datos():

    h = {}

    print("\n=== DATOS DEL USUARIO ===")

    h["peso"] = pedir_numero("Peso (kg): ", 20, 300)

    h["altura"] = pedir_numero("Altura (m): ", 1.0, 2.5)

    h["edad"] = pedir_numero("Edad (años): ", 10, 100, int)

    h["tiempo_disp"] = pedir_numero(
        "Tiempo disponible por sesión (min): ", 5, 180
    )

    print("\nObjetivo:")
    print("1. Bajar peso")
    print("2. Ganar fuerza")
    print("3. Flexibilidad")

    while True:

        opcion = input("Elige una opción: ").strip()

        if opcion in OBJETIVOS:
            h["objetivo"] = OBJETIVOS[opcion]
            break

        print("Opción no válida.")

    print("\n=== EVALUACIÓN FÍSICA ===")

    puntaje = 0

    for i in range(len(PREGUNTAS)):

        print(f"\n{i + 1}. {PREGUNTAS[i]}")

        respuesta = pedir_numero("Respuesta (0-3): ", 0, 3, int)

        puntaje = puntaje + respuesta

    h["puntaje"] = puntaje

    return h




def datos_demo():

    h = {
        "peso": 82,
        "altura": 1.72,
        "edad": 30,
        "tiempo_disp": 30,
        "objetivo": OBJETIVOS["1"],
        "puntaje": 14
    }

    return h


def mostrar_rutina(h):

    print("\n" + "=" * 55)
    print("RUTINA RECOMENDADA")
    print("=" * 55)

    print(f"Objetivo:        {h['objetivo'][0]}")

    print(f"IMC:             {h['imc']} ({h['cat_imc']})")

    print(f"Grupo de edad:   {h['grupo_oms']}")

    print(f"Nivel:           {h['nivel']} ({h['puntaje']}/30)")

    print(f"Intensidad:      {h['intensidad']}")

    print(f"Estructura:      {h['series']} series x "
          f"{h['min_serie']} min")

    print(f"Descanso:        {h['descanso_seg']} segundos")

    duracion = h["num_ejercicios"] * h["seg_por_ejercicio"] / 60

    print(f"Duración total:  ~{round(duracion)} minutos")

    print("-" * 55)

    for i, ejercicio in enumerate(h["calorias_detalle"]):

        nombre = ejercicio[0]
        calorias = ejercicio[1]

        print(f"{i + 1}. {nombre:<28} ~{calorias} kcal")

    print("-" * 55)

    print(f"Calorías totales estimadas: ~{h['calorias_totales']} kcal")

    if "advertencia" in h:
        print("\nADVERTENCIA:")
        print(h["advertencia"])

    print("\nAviso: proyecto educativo; no sustituye la asesoría profesional.")



def main():

    if "--demo" in sys.argv:
        hechos = datos_demo()
    else:
        hechos = capturar_datos()

    print("\n=== INFERENCIA (REGLAS EJECUTADAS) ===")

    motor_inferencia(hechos)
    
    mostrar_rutina(hechos)


if __name__ == "__main__":
    main()
