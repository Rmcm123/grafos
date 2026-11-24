from math import hypot
import tkinter as tk
from tkinter import ttk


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


def dibujar_red(area_de_dibujo):
    area_de_dibujo.delete("all")

    for (origen, destino), capacidad in CAPACIDADES.items():
        x_origen, y_origen = POSICIONES[origen]
        x_destino, y_destino = POSICIONES[destino]

        distancia = hypot(x_destino - x_origen, y_destino - y_origen)
        direccion_x = (x_destino - x_origen) / distancia
        direccion_y = (y_destino - y_origen) / distancia

        area_de_dibujo.create_line(
            x_origen + RADIO_CENTRO * direccion_x,
            y_origen + RADIO_CENTRO * direccion_y,
            x_destino - RADIO_CENTRO * direccion_x,
            y_destino - RADIO_CENTRO * direccion_y,
            arrow=tk.LAST,
            width=2,
        )
        area_de_dibujo.create_text(
            (x_origen + x_destino) / 2 + 15 * direccion_y,
            (y_origen + y_destino) / 2 - 15 * direccion_x,
            text=str(capacidad),
        )

    for centro, (x, y) in POSICIONES.items():
        area_de_dibujo.create_oval(
            x - RADIO_CENTRO, y - RADIO_CENTRO,
            x + RADIO_CENTRO, y + RADIO_CENTRO,
            fill="#e5eef6",
            width=2,
        )
        area_de_dibujo.create_text(x, y, text=centro)


def crear_ventana():
    ventana = tk.Tk()
    ventana.title("Red de distribución de paquetes")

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

    def mostrar_seleccion():
        origen = selector_origen.get()
        destino = selector_destino.get()

        if origen == destino:
            mensaje.config(text="Elige dos centros distintos.")
            return

        mensaje.config(text=f"Selección: {origen} → {destino}")

    ttk.Button(
        controles, text="Calcular", command=mostrar_seleccion
    ).pack(side="left")

    area_de_dibujo = tk.Canvas(
        ventana, width=940, height=540, background="white"
    )
    area_de_dibujo.pack(fill="both", expand=True, padx=10)
    dibujar_red(area_de_dibujo)

    mensaje = ttk.Label(ventana, text="Selecciona un origen y un destino.", padding=10)
    mensaje.pack(fill="x")

    ventana.mainloop()


if __name__ == "__main__":
    crear_ventana()