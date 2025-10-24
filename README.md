# Algoritmo Memetico para Ruta Mas Corta

## Descripcion

Esta implementacion demuestra el funcionamiento del **Algoritmo Memetico** para resolver el problema de encontrar la ruta mas corta en un mapa de cuadricula. El algoritmo combina un algoritmo genetico con busqueda local (2-opt) para mejorar las soluciones encontradas.

## Caracteristicas Principales

### Algoritmo Memetico
- **Componente Evolutivo**: Algoritmo genetico con seleccion por torneo, cruce de un punto y mutacion
- **Componente Memetico**: Busqueda local 2-opt aplicada a los mejores individuos de cada generacion
- **Elitismo**: El mejor individuo se mantiene en cada generacion

### Visualizacion Interactiva
- Mapa de cuadricula con obstaculos aleatorios
- Punto inicial (verde) y punto final (rojo)
- Animacion en tiempo real de la mejor ruta encontrada (azul)
- Panel de informacion con estadisticas del algoritmo

## Como Ejecutar

### Requisitos
- Python 3.6 o superior
- tkinter (incluido con Python)

### Ejecucion
```bash
python memetic_pathfinding.py
```

## Controles de la Aplicacion

- **Iniciar**: Comienza la ejecucion del algoritmo memetico
- **Pausar**: Pausa la ejecucion (puede reanudarse con "Iniciar")
- **Reiniciar**: Reinicia completamente el algoritmo con un nuevo mapa

## Parametros del Algoritmo

Los siguientes parametros estan configurados en el codigo:

- **Tamano del mapa**: 20x20 celdas
- **Tamano de poblacion**: 50 individuos
- **Maximo de generaciones**: 100
- **Tasa de mutacion**: 0.1 (10%)
- **Tasa de cruce**: 0.8 (80%)
- **Porcentaje busqueda local**: 20% de los mejores individuos
- **Probabilidad de obstaculos**: 20%

## Como Funciona el Algoritmo

### 1. Inicializacion
- Se genera un mapa aleatorio con obstaculos
- Se crea una poblacion inicial de rutas aleatorias

### 2. Evolucion (por cada generacion)
- **Evaluacion**: Se calcula el fitness de cada individuo
- **Seleccion**: Se seleccionan padres usando torneo
- **Cruce**: Se generan hijos combinando las rutas de los padres
- **Mutacion**: Se modifican aleatoriamente algunas direcciones
- **Busqueda Local**: Se aplica 2-opt a los mejores individuos
- **Reemplazo**: Se forma la nueva generacion

### 3. Funcion de Fitness
- **Ruta valida que llega al destino**: Fitness positivo (1000 - longitud)
- **Ruta que no llega**: Fitness negativo basado en distancia al objetivo
- **Penalizaciones**: Por colisiones con obstaculos y longitud excesiva

### 4. Busqueda Local 2-opt
- Intenta invertir subsecuencias de la ruta
- Busca mejoras locales para escapar de optimos locales
- Se aplica solo a los mejores individuos para eficiencia

## Interpretacion de Resultados

- **Fitness positivo**: Indica que se encontro una ruta valida al destino
- **Fitness negativo**: Indica que la ruta no llega al destino
- **Longitud de ruta**: Numero de pasos en la mejor ruta encontrada
- **Generacion**: Numero de iteraciones completadas

## Personalizacion

Para modificar los parametros del algoritmo, edita las constantes al inicio del archivo `memetic_pathfinding.py`:

```python
MAP_SIZE = 20                    # Tamano del mapa
POPULATION_SIZE = 50             # Tamano de poblacion
MAX_GENERATIONS = 100            # Maximo de generaciones
MUTATION_RATE = 0.1             # Tasa de mutacion
CROSSOVER_RATE = 0.8            # Tasa de cruce
LOCAL_SEARCH_PERCENTAGE = 0.2   # Porcentaje para busqueda local
OBSTACLE_PROBABILITY = 0.2      # Probabilidad de obstaculos
```

## Notas Tecnicas

- El algoritmo usa codificacion directa (secuencia de movimientos)
- La busqueda local 2-opt es el componente memetico clave
- La visualizacion se actualiza cada 200ms para mostrar el progreso
- El elitismo garantiza que la mejor solucion nunca se pierda
