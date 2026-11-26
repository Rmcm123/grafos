from math import hypot
import tkinter as tk
from tkinter import ttk
from rutas import crear_editor

POSICIONES = {
    "O": (70, 270),
    "A": (250, 90),
    "B": (670, 90),
    "C": (250, 300),
    "D": (490, 230),
    "E": (410, 145),
    "F": (250, 460),
    "G": (490, 460),
    "H": (690, 495),
    "T": (875, 270),
}

CAPACIDADES = {
    ("O", "A"): 8,
    ("A", "B"): 4,
    ("B", "T"): 8,
    ("O", "C"): 3,
    ("C", "D"): 4,
    ("D", "T"): 2,
    ("D", "B"): 4,
    ("A", "E"): 2,
    ("E", "D"): 2,
    ("O", "F"): 10,
    ("F", "G"): 10,
    ("G", "H"): 6,
    ("H", "T"): 6,
    ("G", "T"): 4,
    ("C", "T"): 2,
    ("A", "C"): 3,
}

RADIO_CENTRO = 22
COLOR_CENTRO = "#e5eef6"
COLOR_GRUPO_S = "#b9dfc7"
COLOR_GRUPO_T = "#f7d6aa"
COLOR_RUTA_DEL_CORTE = "#a23628"

# Dibuja los centros y las rutas en el area de dibujo
# Si recibe flujos por arco, muestra cada etiqueta como flujo/capacidad
# Si recibe los nodos de S, colorea ambos grupos y resalta las rutas del corte
# Actualiza el dibujo y no devuelve un valor
def dibujar_red(area_de_dibujo, flujos=None, nodos_corte_s=None):
    area_de_dibujo.delete("all")

    for (origen, destino), capacidad in CAPACIDADES.items():
        x_origen, y_origen = POSICIONES[origen]
        x_destino, y_destino = POSICIONES[destino]

        distancia = hypot(x_destino - x_origen, y_destino - y_origen)
        direccion_x = (x_destino - x_origen) / distancia
        direccion_y = (y_destino - y_origen) / distancia

        etiqueta = str(capacidad)
        if flujos is not None:
            flujo = flujos.get((origen, destino), 0)
            etiqueta = f"{flujo}/{capacidad}"

        color_ruta = "black"
        if (
            nodos_corte_s is not None
            and origen in nodos_corte_s
            and destino not in nodos_corte_s
        ):
            color_ruta = COLOR_RUTA_DEL_CORTE

        area_de_dibujo.create_line(
            x_origen + RADIO_CENTRO * direccion_x,
            y_origen + RADIO_CENTRO * direccion_y,
            x_destino - RADIO_CENTRO * direccion_x,
            y_destino - RADIO_CENTRO * direccion_y,
            arrow=tk.LAST,
            fill=color_ruta,
            width=2,
        )
        area_de_dibujo.create_text(
            (x_origen + x_destino) / 2 + 15 * direccion_y,
            (y_origen + y_destino) / 2 - 15 * direccion_x,
            text=etiqueta,
        )

    for centro, (x, y) in POSICIONES.items():
        color_centro = COLOR_CENTRO
        if nodos_corte_s is not None:
            color_centro = COLOR_GRUPO_S if centro in nodos_corte_s else COLOR_GRUPO_T

        area_de_dibujo.create_oval(
            x - RADIO_CENTRO,
            y - RADIO_CENTRO,
            x + RADIO_CENTRO,
            y + RADIO_CENTRO,
            fill=color_centro,
            width=2,
        )
        area_de_dibujo.create_text(x, y, text=centro)

# Crea la ventana del simulador con el grafo y los selectores de origen y destino
# Recibe la funcion que calcula el flujo maximo a partir de las capacidades de la red
# Al pulsar Calcular, actualiza las etiquetas de las rutas y muestra el flujo
# maximo, los conjuntos S y T y la capacidad del corte minimo
def crear_ventana(calcular_flujo=None):
    ventana = tk.Tk()
    ventana.title("Red de distribucion de paquetes")

    controles = ttk.Frame(ventana, padding=10)
    controles.pack(fill="x")

    ttk.Label(controles, text="Origen").pack(side="left")
    selector_origen = ttk.Combobox(
        controles, values=tuple(POSICIONES), state="readonly", width=5
    )
    selector_origen.set("O")
    selector_origen.pack(side="left", padx=(5, 15))

    ttk.Label(controles, text="Destino").pack(side="left")
    selector_destino = ttk.Combobox(
        controles, values=tuple(POSICIONES), state="readonly", width=5
    )
    selector_destino.set("T")
    selector_destino.pack(side="left", padx=(5, 15))

    def limpiar_resultado(evento):
        dibujar_red(area_de_dibujo)
        mensaje.config(text="Pulsa Calcular para obtener el flujo y el corte minimo.")

    def mostrar_resultado():
        origen = selector_origen.get()
        destino = selector_destino.get()

        if origen == destino:
            mensaje.config(text="Elige dos centros distintos.")
            return

        if calcular_flujo is None:
            mensaje.config(text="El modulo de calculo está pendiente de integración.")
            return

        flujo_maximo, flujos, nodos_corte_s = calcular_flujo(
            CAPACIDADES.copy(), origen, destino
        )
        nodos_corte_t = set(POSICIONES) - nodos_corte_s
        rutas_del_corte = [
            (salida, llegada)
            for salida, llegada in CAPACIDADES
            if salida in nodos_corte_s and llegada in nodos_corte_t
        ]
        capacidad_del_corte = sum(CAPACIDADES[ruta] for ruta in rutas_del_corte)
        rutas_en_texto = ", ".join(
            f"{salida} → {llegada}" for salida, llegada in rutas_del_corte
        )

        dibujar_red(area_de_dibujo, flujos, nodos_corte_s)
        mensaje.config(
            text=(
                f"Flujo máximo: {flujo_maximo} paquetes/hora"
                f"   |   Capacidad del corte minimo: {capacidad_del_corte} paquetes/hora\n"
                f"S (verde): {', '.join(sorted(nodos_corte_s))}"
                f"   |   T (naranja): {', '.join(sorted(nodos_corte_t))}\n"
                f"Rutas del corte: {rutas_en_texto or 'ninguna'}"
            )
        )

    ttk.Button(controles, text="Calcular", command=mostrar_resultado).pack(side="left")

    crear_editor(
        ventana,
        POSICIONES,
        CAPACIDADES,
        actualizar=lambda: limpiar_resultado(None),
        mostrar_mensaje=lambda texto: mensaje.config(text=texto),
    )

    area_de_dibujo = tk.Canvas(
        ventana, width=940, height=540, background="white"
    )
    area_de_dibujo.pack(fill="both", expand=True, padx=10)
    dibujar_red(area_de_dibujo)

    mensaje = ttk.Label(
        ventana, text="Selecciona un origen y un destino.", padding=10, wraplength=900
    )
    mensaje.pack(fill="x")

    selector_origen.bind("<<ComboboxSelected>>", limpiar_resultado)
    selector_destino.bind("<<ComboboxSelected>>", limpiar_resultado)

    ventana.mainloop()


if __name__ == "__main__":
    from flujo import resolver

    def calcular_flujo(capacidades, origen, destino):
        resultado = resolver(list(POSICIONES), capacidades, origen, destino)
        return resultado["valor"], resultado["flujo"], set(resultado["S"])

    crear_ventana(calcular_flujo)