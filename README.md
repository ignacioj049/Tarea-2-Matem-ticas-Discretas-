# Tarea 2:
Este proyecto implementa un algoritmo de Búsqueda en Anchura (BFS) modificado para encontrar el camino más corto y en el que logre sobrevivir Hrognan en un castillo, basado en las especificaciones de la Tarea 2 de Matemáticas Discretas.
El algoritmo maneja muros, monstruos con los costo de vidas, escaleras bidireccionales y portales mágicos con reglas de movimiento específicas

## Requisitos
* **Python 3**
El script no requiere ninguna librería externa más allá de las que vienen incluidas en la instalación estándar de Python (como `os` y `collections.deque`).

## Instrucciones para ejecucutarlo en Linux

Para correr el programa en una terminal de Linux, siga estos pasos:

1.  **Guardar el Archivo**: Asegúrese de que el código esté guardado en el archivo `Tarea2.py`.

2.  **Abrir una Terminal**: Abra su terminal de Linux.

3.  **Navegar al Directorio**: Use el comando `cd` para moverse al directorio donde guardó el archivo.
    ```bash
    # Ejemplo:
    cd /home/tu_usuario/Documentos/Tarea2
    ```

4.  **Ejecutar el programa**: Usa el intérprete de `python3` para ejecutar el script.
    ```bash
    python3 Tarea2.py
    ```

5.  **Interactuar con el Programa**:
    * El script se iniciará y le pedirá: `Ingrese el nombre del archivo del castillo:`.
    * Escribe el nombre de tu archivo de prueba (ej: `castillo_prueba`).
    * Luego le pedirá: `Ingrese el número de vidas de Hrognan:`.
    * Escriba el número de vidas (ej: `20`).

El programa procesará el castillo y mostrará el resultado del camino más corto, si es que existe uno donde Hrognan sobreviva.