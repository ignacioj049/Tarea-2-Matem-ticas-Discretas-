import os
from collections import deque

"""Función que lee el archivo de texto del castillo y devuelve la info inicial dada"""
def cargar_castillo(nombre_archivo):
    if not os.path.exists(nombre_archivo):
        """Devolvemos none para indicar el error"""
        return None
    try:
        with open(nombre_archivo, 'r') as f:
            """Dimensiones"""
            linea_dim = f.readline().split()
            dimensiones = (int(linea_dim[0]), int(linea_dim[1]), int(linea_dim[2]))
            """Posición Inicial"""
            linea_inicio = f.readline().split()
            inicio = (int(linea_inicio[0]), int(linea_inicio[1]), int(linea_inicio[2]))
            """Posición de la salida"""
            linea_salida = f.readline().split()
            salida = (int(linea_salida[0]), int(linea_salida[1]), int(linea_salida[2]))
            
            """Posición de muros, monstruos, portales y escaleras"""
            muros_data = []
            monstruos_data = []
            portales_data = []
            escaleras_data = []

            """Primero leemos los muros"""
            modo_actual = "muros"
            for line in f:
                line = line.strip()
                """Se ignoran las líneas vacías"""
                if not line:
                    continue
                """Cambiamos el modo según los strings de monstruos, portales o escaleras"""
                if line == "monstruos":
                    modo_actual = "monstruos"
                    continue
                elif line == "portales":
                    modo_actual = "portales"
                    continue
                elif line == "escaleras":
                    modo_actual = "escaleras"
                    continue

                """Procesamos la línea según el modo actual"""
                partes = [int(s) for s in line.split()]
                if modo_actual == "muros":
                    '''Con las coordenadas (p,x1,y1,x2,y2)'''
                    muros_data.append(tuple(partes))
                elif modo_actual == "monstruos":
                    '''Con las coordenadas (p,x,y,vidas)'''
                    monstruos_data.append(tuple(partes))
                elif modo_actual == "portales":
                    '''Con las coordenadas (p1,x1,y1,p2,x2,y2)'''
                    portales_data.append(tuple(partes))
                elif modo_actual == "escaleras":
                    '''Con las coordenadas (p_inferior,x,y)'''
                    escaleras_data.append(tuple(partes))

            return (dimensiones, inicio, salida, muros_data, monstruos_data, portales_data, escaleras_data)
    except Exception as e:
        """Manejo de errores si el archivo está mal escrito o no se puede leer"""
        print(f"Error al procesar el archivo '{nombre_archivo}': {e}")
        return None

"""Función para procesar los muros y bloquear el paso entre vértices"""
def procesar_muros(muros_data, dimensiones):
    """Convierte la lista de las líneas de los muros en un conjunto de transiciones bloqueadas"""
    (num_pisos, ancho, alto) = dimensiones
    muros_bloqueados = set()

    for (p, x1, y1, x2, y2) in muros_data:
        """Muro vertical, que bloquea el paso entre x1 y x1-1"""
        if x1 == x2:
            x_muro = x1
            for y_coord in range(min(y1, y2), max(y1, y2)):
                if 0 <= x_muro - 1 < ancho:
                    pos1 = (p, x_muro - 1, y_coord)
                    pos2 = (p, x_muro, y_coord)
                    muros_bloqueados.add((pos1, pos2))
                    """Se bloquea de forma bidireccional"""
                    muros_bloqueados.add((pos2, pos1))
        
            """Muro horizontal, que bloquea el paso entre y1 y y1-1"""
        elif y1 == y2:
            y_muro = y1
            for x_coord in range(min(x1, x2), max(x1, x2)):
                if 0 <= y_muro - 1 < alto:
                    pos1 = (p, x_coord, y_muro - 1)
                    pos2 = (p, x_coord, y_muro)
                    muros_bloqueados.add((pos1, pos2))
                    """Se bloquea de forma bidireccional"""
                    muros_bloqueados.add((pos2, pos1))
    return muros_bloqueados

"""Función para construir la lista de adyacencia (diccionario)"""
def construir_lista_adyacencia(dimensiones, muros_bloqueados, portales_data, escaleras_data):
    """
    Una celda normal tiene como vecinos a los nodos que se encuentran arriba, abajo y a los lados, además de las escaleras.
    Una celda de portal (P1) tiene vecinos a los nodos que se encuentran arriba, abajo y a los lados, las escaleras y además 
    su destino de portal (P2)
    """
    (num_pisos, ancho, alto) = dimensiones
    lista_ady = {}

    """ (p,x,y)->(p_dest,x_dest,y_dest)"""
    portal_map = {}
    for (p1, x1, y1, p2, x2, y2) in portales_data:
        portal_map[(p1, x1, y1)] = (p2, x2, y2)
        portal_map[(p2, x2, y2)] = (p1, x1, y1)

    """ (p,x,y)->(p_dest,x,y)"""
    escalera_map = {}
    for (p_inf, x, y) in escaleras_data:
        if p_inf + 1 < num_pisos:
            """Desde abajo se sube"""
            escalera_map[(p_inf, x, y)] = (p_inf + 1, x, y)
            """Desde arriba se baja"""
            escalera_map[(p_inf + 1, x, y)] = (p_inf, x, y)

    """Iteración por todas las celdas del castillo"""
    for p in range(num_pisos):
        for y in range(alto):
            for x in range(ancho):
                pos_actual = (p, x, y)
                vecinos = []
                
                """1) movimientos en las 4 direcciones"""
                candidatos = [
                    (p, x + 1, y),
                    (p, x - 1, y),
                    (p, x, y + 1),
                    (p, x, y - 1),
                ]
                for pos_vecino in candidatos:
                    (vp, vx, vy) = pos_vecino
                    """Se validan los límites del castillo"""
                    if not (0 <= vp < num_pisos and 0 <= vx < ancho and 0 <= vy < alto):
                        continue
                    """Se validan los muros"""
                    if (pos_actual, pos_vecino) in muros_bloqueados:
                        continue
                    
                    """Si pasa ambas validaciones, entonces es un vecino"""
                    vecinos.append(pos_vecino)

                """2) Es una escalera?"""
                if pos_actual in escalera_map:
                    vecinos.append(escalera_map[pos_actual])
                
                """3) Movimiento de portal"""
                if pos_actual in portal_map:
                    """Si estoy en P1, agrego P2 como vecino"""
                    vecinos.append(portal_map[pos_actual])

                """Se añaden la lista de vecinos al grafo"""
                if vecinos:
                    """Usamos set() para eliminar duplicados si los hubiera"""
                    lista_ady[pos_actual] = list(set(vecinos))

    return lista_ady


"""Función para retroceder desde el estado final usando el diccionario padre y así construir la ruta"""
def reconstruir_camino(padre, inicio_estado, estado_final):
    camino = []
    actual = estado_final
    
    while actual is not None:
        """Guardamos solo (p,x,y) de la tupla de estado"""
        (pos, vino_de_portal) = actual
        camino.append([pos[0], pos[1], pos[2]])
        
        """Si hemos vuelto al inicio, paramos"""
        if actual == inicio_estado:
            break
        
        actual = padre.get(actual, None)
        
        """Seguridad por si 'padre' está mal formado"""
        if actual is None:
             return [] 
    
    """Invertimos para obtener inicio->fin"""
    camino.reverse()
    return camino

"""Función que ejecuta el BFS sobre el grafo de los estados,
   para encontrar el camino más corto y que la vida sea mayor a 0"""
def encontrar_camino_bfs(lista_ady, monstruos_data, portales_data, inicio, salida, vidas_iniciales):
    
    """Se convierte la lista de monstruos en un diccionario"""
    monstruos_map = {(p, x, y): costo for (p, x, y, costo) in monstruos_data}
    
    """Se convierte la lista de portales en un diccionario"""
    portal_map = {}
    for (p1, x1, y1, p2, x2, y2) in portales_data:
        portal_map[(p1, x1, y1)] = (p2, x2, y2)
        portal_map[(p2, x2, y2)] = (p1, x1, y1)

    """
    El estado es una tupla: ( (p,x,y), vino_de_portal_par )
    False = Llegó a esta celda caminando (N/S/E/W/Escalera)
    True = Acaba de llegar a esta celda usando un portal (ej: P1 -> P2)
    """
    
    """Asumimos que Hrognan empieza en estado False"""
    estado_inicio = (inicio, False)

    """Hrognan debe tener al menos 1 vida después del costo inicial"""
    costo_inicial = monstruos_map.get(inicio, 0)
    if vidas_iniciales <= costo_inicial:
        return None, None, "No hay escapatoria para Hrognan"
        
    vidas_inicio = vidas_iniciales - costo_inicial

    """Usamos deque para una cola eficiente"""
    cola = deque([estado_inicio])
    
    """
    Usamos diccionarios para el 'padre', 'distancia' y 'vidas_max'
    La clave es el estado ( (p,x,y), bool )
    """
    padre = {estado_inicio: None}
    distancia = {estado_inicio: 0}
    vidas_max = {estado_inicio: vidas_inicio}

    """Guardará el mejor camino donde sobreviva encontrado hasta ahora"""
    mejor_salida = {
        "dist": float('inf'),
        "vidas": 0,
        "estado_final": None
    }

    """Mientras queden estados por explorar"""
    while cola:
        estado_act = cola.popleft()
        (pos_act, vino_de_portal_par) = estado_act
        
        v_act = vidas_max[estado_act]
        dist_act = distancia[estado_act]
        
        """Lógica de la salida"""
        if pos_act == salida:
            
            """¿Es este camino sobrevivible?"""
            if v_act > 0:
                """ ¿Es el más corto hasta ahora?"""
                if dist_act < mejor_salida["dist"]:
                    """Nuevo camino más corto Y sobrevivible"""
                    mejor_salida["dist"] = dist_act
                    mejor_salida["vidas"] = v_act
                    mejor_salida["estado_final"] = estado_act
                elif dist_act == mejor_salida["dist"]:
                    """Mismo largo, ¿más vidas?"""
                    if v_act > mejor_salida["vidas"]:
                        mejor_salida["vidas"] = v_act
                        mejor_salida["estado_final"] = estado_act
            
            """
            Continuamos explorando, ya que no podemos parar,
            porque un camino más largo podría ser el único donde Hrognan pueda sobrevivir
            """
            continue
        
        """Comprobamos si la posición actual es un portal"""
        es_portal_act = pos_act in portal_map

        """Si la celda no tiene salidas"""
        if pos_act not in lista_ady:
            continue

        for pos_sig in lista_ady[pos_act]:

            """
            Si estoy en un portal (P1) Y no acabo de llegar de su
            par (P2), mi unico movimiento permitido es a P2
            """
            if es_portal_act and not vino_de_portal_par:
                destino_portal = portal_map[pos_act]
                if pos_sig != destino_portal:
                    """Este movimiento es hacia arriba, abajo, y a los lados (o escalera) desde P1"""
                    """Ya que pasar por encima no es posible."""
                    continue
            
            """Se define el estado siguiente"""
            es_portal_sig = pos_sig in portal_map
            vino_de_portal_par_sig = False 
            
            """Si el movimiento fue de P1 -> P2, marcamos el nuevo estado como True"""
            if es_portal_act and es_portal_sig and portal_map[pos_act] == pos_sig:
                vino_de_portal_par_sig = True
                
            estado_sig = (pos_sig, vino_de_portal_par_sig)

            """La lógica de las vidas con los monstruos"""
            costo_monstruo = monstruos_map.get(pos_sig, 0)
            
            """¿Puede sobrevivir al *movimiento*? (v_actual > costo)"""
            if v_act <= costo_monstruo:
                continue
                
            v_sig = v_act - costo_monstruo
            dist_sig = dist_act + 1

            """Lógica de los nodos visitados"""
            if estado_sig not in distancia:
                """Es la primera vez que llegamos a este estado"""
                distancia[estado_sig] = dist_sig
                vidas_max[estado_sig] = v_sig
                padre[estado_sig] = estado_act
                cola.append(estado_sig)
                
            elif dist_sig == distancia[estado_sig]:
                """
                Llegamos a este ESTADO por otro camino
                con la misma longitud. ¿Con más vidas?
                """
                if v_sig > vidas_max[estado_sig]:
                    vidas_max[estado_sig] = v_sig
                    padre[estado_sig] = estado_act
    
    """El BFS ha terminado y se comprueba la mejor salida encontrada"""
    if mejor_salida["estado_final"] is not None:
        
        estado_final = mejor_salida["estado_final"]
        camino = reconstruir_camino(padre, estado_inicio, estado_final)
        largo = mejor_salida["dist"]
        vidas = mejor_salida["vidas"]
        
        return largo, vidas, camino
    else:
        """No se encontró ningún camino donde Hrognan sobreviva"""
        return None, None, "No hay escapatoria para Hrognan"

"""Función para crear los mapas para la visualización del castillo"""
def construir_maps_rapidos(monstruos_data, portales_data, escaleras_data):
    monstruos_map = {(p, x, y): vidas for (p, x, y, vidas) in monstruos_data}

    portales_map = {}
    portales_parejas = []
    for (p1, x1, y1, p2, x2, y2) in portales_data:
        portales_map[(p1, x1, y1)] = (p2, x2, y2)
        portales_map[(p2, x2, y2)] = (p1, x1, y1)
        portales_parejas.append(((p1, x1, y1), (p2, x2, y2)))

    escaleras_map = {}
    for (p_inf, x, y) in escaleras_data:
        escaleras_map[(p_inf, x, y)] = True
        if p_inf + 1 >= 0: 
             escaleras_map[(p_inf + 1, x, y)] = True

    return monstruos_map, portales_map, escaleras_map, portales_parejas

"""Función que define el texto de una celda"""
def _texto_celda(celda, inicio, salida, monstruos_map, portales_map, escaleras_map):
    if celda == inicio:
        return "H"
    if celda == salida:
        return "EX"
    if celda in monstruos_map:
        return f"M{monstruos_map[celda]}"
    if celda in portales_map:
        return "PO"
    if celda in escaleras_map:
        return "ST"
    return ".."

"""Función que imprime el castillo en la consola"""
def visualizar_castillo(dimensiones, inicio, salida, muros_bloqueados,
                        monstruos_data, portales_data, escaleras_data):
    (num_pisos, ancho, alto) = dimensiones
    monstruos_map, portales_map, escaleras_map, portales_parejas = construir_maps_rapidos(
        monstruos_data, portales_data, escaleras_data
    )

    CELDA_ANCHO = 5 

    print("\n==================== CASTILLO ====================")
    for p in range(num_pisos):
        print(f"\nPISO {p}")
        """La línea superior del piso"""
        top = "┌" + ("─" * (CELDA_ANCHO) + "┬") * (ancho - 1) + "─" * (CELDA_ANCHO) + "┐"
        print(top)

        for y in range(alto):
            """Línea de contenido de la celda"""
            linea = "│"
            for x in range(ancho):
                celda = (p, x, y)
                texto = _texto_celda(celda, inicio, salida, monstruos_map, portales_map, escaleras_map)
                linea += texto.center(CELDA_ANCHO)
                if x < ancho - 1:
                    if ((p, x, y), (p, x + 1, y)) in muros_bloqueados:
                        linea += "│" # Muro vertical
                    else:
                        linea += " " # Sin muro vertical
            linea += "│"
            print(linea)

            """Línea de separación horizontal"""
            if y < alto - 1:
                linea_muros = "├"
                for x in range(ancho):
                    if ((p, x, y), (p, x, y + 1)) in muros_bloqueados:
                        linea_muros += "─" * CELDA_ANCHO
                    else:
                        linea_muros += " " * CELDA_ANCHO
                    if x < ancho - 1:
                        linea_muros += "+"
                linea_muros += "┤"
                print(linea_muros)

        """La línea inferior del piso"""
        bottom = "└" + ("─" * (CELDA_ANCHO) + "┴") * (ancho - 1) + "─" * (CELDA_ANCHO) + "┘"
        print(bottom)

    if portales_parejas:
        print("\nConexiones de portales (bi-direccionales):")
        for i, (a, b) in enumerate(portales_parejas, start=1):
            (p1, x1, y1) = a
            (p2, x2, y2) = b
            print(f"  #{i}: ({p1},{x1},{y1}) <--> ({p2},{x2},{y2})")
    print("==================================================\n")

"""Función que imprime el castillo con el camino '@@'"""
def visualizar_castillo_con_camino(dimensiones, inicio, salida, muros_bloqueados,
                                   monstruos_data, portales_data, escaleras_data, camino):
    """Convertir la lista de listas del camino a un set de tuplas"""
    camino_set = {(p, x, y) for (p, x, y) in camino}

    (num_pisos, ancho, alto) = dimensiones
    monstruos_map, portales_map, escaleras_map, portales_parejas = construir_maps_rapidos(
        monstruos_data, portales_data, escaleras_data
    )

    CELDA_ANCHO = 5

    print("\n==================== CAMINO ENCONTRADO ====================")
    for p in range(num_pisos):
        print(f"\nPISO {p}")
        """La línea superior del piso"""
        top = "┌" + ("─" * (CELDA_ANCHO) + "┬") * (ancho - 1) + "─" * (CELDA_ANCHO) + "┐"
        print(top)

        for y in range(alto):
            """Línea de contenido de la celda"""
            linea = "│"
            for x in range(ancho):
                celda = (p, x, y)
                if celda in camino_set and celda not in (inicio, salida):
                    texto = "@@"
                else:
                    texto = _texto_celda(celda, inicio, salida, monstruos_map, portales_map, escaleras_map)
                linea += texto.center(CELDA_ANCHO)
                if x < ancho - 1:
                    if ((p, x, y), (p, x + 1, y)) in muros_bloqueados:
                        linea += "│" 
                    else:
                        linea += " " 
            linea += "│"
            print(linea)

            """Línea de separación horizontal"""
            if y < alto - 1:
                linea_muros = "├"
                for x in range(ancho):
                    if ((p, x, y), (p, x, y + 1)) in muros_bloqueados:
                        linea_muros += "─" * CELDA_ANCHO
                    else:
                        linea_muros += " " * CELDA_ANCHO
                    if x < ancho - 1:
                        linea_muros += "+"
                linea_muros += "┤"
                print(linea_muros)

        """La línea inferior del piso"""
        bottom = "└" + ("─" * (CELDA_ANCHO) + "┴") * (ancho - 1) + "─" * (CELDA_ANCHO) + "┘"
        print(bottom)

    if portales_parejas:
        print("\nConexiones de portales (bi-direccionales):")
        for i, (a, b) in enumerate(portales_parejas, start=1):
            (p1, x1, y1) = a
            (p2, x2, y2) = b
            print(f"  #{i}: ({p1},{x1},{y1}) <--> ({p2},{x2},{y2})")
    print("===========================================================\n")

"""Función main"""
def main():
    while True:
        """Se piden los archivos"""
        datos_castillo = None
        while datos_castillo is None:
            nombre_archivo = input("Ingrese el nombre del archivo del castillo: ").strip()
            datos_castillo = cargar_castillo(nombre_archivo)
            
            """Intentar agregar .txt si no se proveyó extensión"""
            if datos_castillo is None and not (nombre_archivo.lower().endswith('.txt') or '.' in nombre_archivo):
                nombre_archivo_con_txt = nombre_archivo + ".txt"
                datos_castillo = cargar_castillo(nombre_archivo_con_txt)
            if datos_castillo is None:
                print("Archivo no encontrado o inválido. Por favor, intente de nuevo.")

        (dimensiones, inicio, salida, muros_data, monstruos_data,
         portales_data, escaleras_data) = datos_castillo

        """Se piden las vidas"""
        vidas_iniciales = 0
        while vidas_iniciales <= 0:
            try:
                vidas_str = input("Ingrese el número de vidas de Hrognan: ")
                vidas_iniciales = int(vidas_str)
                """La vida inicial debe ser > 0"""
                if vidas_iniciales <= 0:
                    print("El número de vidas debe ser un entero positivo")
            except ValueError:
                print("Entrada inválida, ingrese un número entero")

        """Se construye el grafo y se ejecuta el BFS"""
        print("\nProcesando el castillo...")
        muros_bloqueados = procesar_muros(muros_data, dimensiones)
        
        """El grafo permite todos los movimientos"""
        lista_ady = construir_lista_adyacencia(dimensiones, muros_bloqueados, portales_data, escaleras_data)

        """Se visualiza el castillo antes de la búsqueda"""
        visualizar_castillo(dimensiones, inicio, salida, muros_bloqueados,
                             monstruos_data, portales_data, escaleras_data)

        print("\nBuscando el mejor camino para nuestro amigo...")
        
        """Pasamos portales_data para que el BFS pueda verificar que no se pueda pasar por encima de un portal """
        largo, vidas, camino = encontrar_camino_bfs(
            lista_ady, monstruos_data, portales_data, inicio, salida, vidas_iniciales
        )

        """Se muestran los resultados"""
        if largo is not None:
            print(f"\n¡Hrognan ha escapado!")
            print(f"Largo del camino mínimo: {largo}")
            print(f"Vidas restantes: {vidas}")
            print(f"Secuencia del camino: {camino}")
            
            """Se visualiza el camino encontrado"""
            visualizar_castillo_con_camino(
                dimensiones, inicio, salida, muros_bloqueados,
                monstruos_data, portales_data, escaleras_data, camino
            )
        else:
            """'camino' contiene el mensaje de error"""
            print(f"\n{camino}") 

        """Preguntar si desea continuar"""
        while True:
            respuesta = input("\n¿Desea consultar por otro castillo? (s,n): ").lower().strip()
            if respuesta in ('s', 'n'):
                break
            else:
                print("Respuesta inválida, por favor ingrese 's' o 'n'")
        if respuesta == 'n':
            print("\n¡Adiós, Hrognan!")
            break

"""Punto de entrada principal del programa"""
if __name__ == "__main__":
    main()