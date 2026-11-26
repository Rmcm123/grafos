from tkinter import ttk

CAPACIDADES_VALIDAS = {str(numero) for numero in range(1, 13)}


#valida la operación y modifica el diccionario de rutas activas
def modificar_ruta(rutas, centros, accion, origen, destino, texto_capacidad=""):
    arco = (origen, destino)
    if origen not in centros or destino not in centros:
        raise ValueError("Selecciona dos centros de la red.")
    if origen == destino:
        raise ValueError("Una ruta debe unir dos centros distintos.")

    if accion == "agregar":
        if arco in rutas:
            raise ValueError("La ruta ya existe.")
        if (destino, origen) in rutas:
            raise ValueError("Ya existe una ruta en sentido contrario.")
    
    elif accion in ("desactivar", "cambiar"):
        if arco not in rutas:
            raise ValueError("La ruta seleccionada no está activa.")
        if accion == "desactivar":
            del rutas[arco]
            return


    texto_capacidad = texto_capacidad.strip()

    if texto_capacidad not in CAPACIDADES_VALIDAS:
        raise ValueError("Escribe una capacidad entera entre 1 y 12.")
    
    rutas[arco] = int(texto_capacidad)


#crea los controles para modificar rutas en la ventana
def crear_editor(padre, centros, rutas, actualizar, mostrar_mensaje):
    panel = ttk.LabelFrame(padre, text="Modificar rutas", padding=8)
    panel.pack(fill="x", padx=10, pady=(0, 5))

    opciones = tuple(centros)
    origen = ttk.Combobox(panel, values=opciones, state="readonly", width=4)
    destino = ttk.Combobox(panel, values=opciones, state="readonly", width=4)
    capacidad = ttk.Entry(panel, width=4)
    for etiqueta, campo in (("Desde", origen), ("Hasta", destino), ("Capacidad", capacidad)):
        ttk.Label(panel, text=etiqueta).pack(side="left")
        campo.pack(side="left", padx=(4, 8))
    inicial = rutas.copy()

    #lee los campos, aplica el cambio y actualiza el dibujo si es valido
    def aplicar(accion):
        try:
            modificar_ruta(rutas, centros, accion, origen.get(), destino.get(), capacidad.get())
        except ValueError as error:
            mostrar_mensaje(str(error))
            return
        actualizar()
        mostrar_mensaje(f"Ruta {origen.get()} → {destino.get()} actualizada. Pulsa Calcular.")

    #recupera las rutas iniciales y vuelve a dibujar la red
    def restablecer():
        rutas.clear()
        rutas.update(inicial)
        actualizar()
        mostrar_mensaje("Red inicial restaurada. Pulsa Calcular.")

    def desactivar():
        aplicar("desactivar")

    def cambiar():
        aplicar("cambiar")

    def agregar():
        aplicar("agregar")

    for etiqueta, ejecutar in (
        ("Desactivar ruta", desactivar),
        ("Cambiar capacidad", cambiar),
        ("Agregar conexión", agregar),
        ("Restablecer red", restablecer),
    ):
        ttk.Button(panel, text=etiqueta, command=ejecutar).pack(side="left", padx=3)
