from collections import deque

#arma la red residual a partir de nodos y arcos
#devuelve residual[u][v] con lo que aun se puede mandar por ese arco
def construir_residual(nodos, arcos):
    residual = {}
    for v in nodos:
        residual[v] = {}
    for (u, v) in arcos:
        c = arcos[(u, v)]
        if u == v:
            raise ValueError("no se permiten lazos: " + str(u))
        if u not in residual or v not in residual:
            raise ValueError("arco con vertice fuera de la red")
        residual[u][v] = c

        if u not in residual[v]:
            residual[v][u] = 0
    return residual

#busca un camino de s a t con BFS, solo pasa por arcos con cap > 0
#devuelve el diccionario padre para armar el camino, si esta t es que hay camino
def bfs_camino_aumentante(residual, s, t):
    padre = {}
    padre[s] = None
    cola = deque()
    cola.append(s)
    while len(cola) > 0:
        u = cola.popleft()
        for v in residual[u]:
            cap = residual[u][v]
            if cap > 0 and v not in padre:
                padre[v] = u
                if v == t:
                    return padre
                cola.append(v)
    return padre

#lo mismo pero con pila (DFS), es solo para comparar en el informe
#recibe lo mismo y devuelve lo mismo que el BFS
def dfs_camino_aumentante(residual, s, t):
    padre = {}
    padre[s] = None
    pila = [s]
    while len(pila) > 0:
        u = pila.pop()
        if u == t:
            return padre
        for v in residual[u]:
            if residual[u][v] > 0 and v not in padre:
                padre[v] = u
                pila.append(v)
    return padre


#reconstruye el camino [s..t] siguiendo los padres hacia atras
def armar_camino(padre, s, t):
    camino = [t]
    actual = t
    while actual != s:
        actual = padre[actual]
        camino.append(actual)
    camino.reverse()
    return camino

#algoritmo principal, recibe red + origen y destino
#devuelve valor, flujo por arco, residual final, lista de caminos y ultimo padre
def edmonds_karp(nodos, arcos, s, t):
    if s == t:
        raise ValueError("origen y destino tienen que ser distintos")
    if s not in nodos or t not in nodos:
        raise ValueError("s o t no estan en la red")

    residual = construir_residual(nodos, arcos)
    valor = 0
    caminos = []

    while True:
        padre = bfs_camino_aumentante(residual, s, t)
        if t not in padre:
            ultimo_padre = padre
            break
        camino = armar_camino(padre, s, t)
        delta = None
        for i in range(len(camino) - 1):
            u = camino[i]
            v = camino[i + 1]
            cap = residual[u][v]
            if delta is None or cap < delta:
                delta = cap
        for i in range(len(camino) - 1):
            u = camino[i]
            v = camino[i + 1]
            residual[u][v] = residual[u][v] - delta
            residual[v][u] = residual[v][u] + delta
        valor = valor + delta
        caminos.append((camino, delta))

    flujo = {}
    for (u, v) in arcos:
        flujo[(u, v)] = arcos[(u, v)] - residual[u][v]

    return valor, flujo, residual, caminos, ultimo_padre

#version con DFS para la comparacion, misma entrada y salida que edmonds_karp
def ford_fulkerson_dfs(nodos, arcos, s, t):
    if s == t:
        raise ValueError("origen y destino tienen que ser distintos")

    residual = construir_residual(nodos, arcos)
    valor = 0
    caminos = []

    while True:
        padre = dfs_camino_aumentante(residual, s, t)
        if t not in padre:
            break
        camino = armar_camino(padre, s, t)
        delta = None
        for i in range(len(camino) - 1):
            u = camino[i]
            v = camino[i + 1]
            cap = residual[u][v]
            if delta is None or cap < delta:
                delta = cap
        for i in range(len(camino) - 1):
            u = camino[i]
            v = camino[i + 1]
            residual[u][v] = residual[u][v] - delta
            residual[v][u] = residual[v][u] + delta
        valor = valor + delta
        caminos.append((camino, delta))

    flujo = {}
    for (u, v) in arcos:
        flujo[(u, v)] = arcos[(u, v)] - residual[u][v]

    return valor, flujo, residual, caminos

#saca el corte minimo con el padre del ultimo BFS fallido
#devuelve S, T, lista de (u,v,c) que cruzan y la suma de esas capacidades
def corte_minimo(nodos, arcos, ultimo_padre):
    alcanzables = set()
    for v in ultimo_padre:
        alcanzables.add(v)
    S = []
    T = []
    for v in nodos:
        if v in alcanzables:
            S.append(v)
        else:
            T.append(v)
    arcos_corte = []
    capacidad = 0
    for (u, v) in arcos:
        if u in alcanzables and v not in alcanzables:
            c = arcos[(u, v)]
            arcos_corte.append((u, v, c))
            capacidad = capacidad + c
    return S, T, arcos_corte, capacidad

#revisa lo del apartado 5: capacidad, conservacion, valor y que corte == valor
#devuelve un dict con True/False para cada cosa
def verificar(nodos, arcos, flujo, s, t, valor, S, capacidad_corte):
    ok_cap = True
    for a in arcos:
        x = flujo[a]
        c = arcos[a]
        if x < 0 or x > c:
            ok_cap = False

    ok_cons = True
    for v in nodos:
        if v == s or v == t:
            continue
        entra = 0
        sale = 0
        for (u, w) in flujo:
            if w == v:
                entra = entra + flujo[(u, w)]
            if u == v:
                sale = sale + flujo[(u, w)]
        if entra != sale:
            ok_cons = False

    sale_s = 0
    entra_s = 0
    for (u, w) in flujo:
        if u == s:
            sale_s = sale_s + flujo[(u, w)]
        if w == s:
            entra_s = entra_s + flujo[(u, w)]
    neto = sale_s - entra_s
    ok_valor = (neto == valor)

    ok_corte = (s in S) and (t not in S) and (capacidad_corte == valor)

    return {"capacidad": ok_cap, "conservacion": ok_cons,
            "valor": ok_valor, "corte": ok_corte}

#revisa que la red cumpla lo pedido (vertices, arcos, cap 1-12, sin lazos etc)
#devuelve lista de problemas, si esta vacia esta bien
def revisar_red(nodos, arcos):
    problemas = []

    if len(nodos) < 10 or len(nodos) > 12:
        problemas.append("la red inicial debe tener entre 10 y 12 vertices")
    if len(arcos) < 15 or len(arcos) > 20:
        problemas.append("la red inicial debe tener entre 15 y 20 arcos")

    for (u, v) in arcos:
        c = arcos[(u, v)]
        if u == v:
            problemas.append("lazo en " + str(u))
        if (v, u) in arcos:
            problemas.append("arcos reciprocos entre " + str(u) + " y " + str(v))
        if type(c) != int or c < 1 or c > 12:
            problemas.append("capacidad fuera de 1..12 en " + str((u, v)))

    #que nadie quede aislado
    for v in nodos:
        tiene = False
        for (u, w) in arcos:
            if u == v or w == v:
                tiene = True
        if not tiene:
            problemas.append("vertice aislado: " + str(v))

    return problemas

#junta todo, calcula flujo, corte y verificacion, lo usa la interfaz
#devuelve un dict con valor, flujo, S, T, corte y caminos
def resolver(nodos, arcos, s, t):
    valor, flujo, residual, caminos, ultimo_padre = edmonds_karp(nodos, arcos, s, t)
    S, T, arcos_corte, cap = corte_minimo(nodos, arcos, ultimo_padre)
    chequeo = verificar(nodos, arcos, flujo, s, t, valor, S, cap)
    return {"valor": valor, "flujo": flujo, "S": S, "T": T,
            "arcos_corte": arcos_corte, "capacidad_corte": cap,
            "caminos": caminos, "verificacion": chequeo}


#imprime flujo por arco, caminos, corte y verificacion (para probar a mano)
def mostrar(titulo, nodos, arcos, s, t):
    print("== " + titulo + " (s=" + s + ", t=" + t + ") ==")
    r = resolver(nodos, arcos, s, t)
    for (u, v) in arcos:
        print("  " + u + "->" + v + ": " + str(r["flujo"][(u, v)]) + "/" + str(arcos[(u, v)]))
    for (camino, d) in r["caminos"]:
        print("  camino: " + "->".join(camino) + " | delta = " + str(d))
    print("  flujo maximo: " + str(r["valor"]))
    print("  S = " + str(r["S"]) + "  T = " + str(r["T"]))
    print("  arcos del corte: " + str(r["arcos_corte"]) + " | c(S,T) = " + str(r["capacidad_corte"]))
    print("  verificacion: " + str(r["verificacion"]))
    v2, _, _, _ = ford_fulkerson_dfs(nodos, arcos, s, t)
    print("  DFS da valor = " + str(v2) + " (tiene que dar lo mismo)")
    print("")
    return r


if __name__ == "__main__":
    nodos = ["O", "A", "B", "C", "D", "E", "F", "G", "H", "T"]
    arcos = {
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

    print("Revision de la red:", revisar_red(nodos, arcos))
    print("Dos caminos O->T: O->A->B->T y O->F->G->H->T")
    print("")

    r1 = mostrar("Red inicial (10 centros)", nodos, arcos, "O", "T")
    assert r1["valor"] == 21
    assert r1["capacidad_corte"] == 21
    assert r1["S"] == ["O"]

    nodos2 = ["s", "A", "B", "t"]
    arcos2 = {
        ("s", "A"): 4,
        ("s", "B"): 2,
        ("A", "B"): 3,
        ("A", "t"): 2,
        ("B", "t"): 3,
    }
    r2 = mostrar("Caso manual (4 vertices)", nodos2, arcos2, "s", "t")
    assert r2["valor"] == 5
    assert r2["capacidad_corte"] == 5

    print("Todo ok.")
