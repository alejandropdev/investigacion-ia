#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Implementacion de Algoritmo Memetico para encontrar la ruta mas corta
en un mapa de cuadricula con visualizacion animada usando tkinter.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random
import math
import copy
from typing import List, Tuple, Optional
import time

# Constantes del mapa
MAP_SIZE = 15
BASE_GRID_SIZE = 400  # Tamaño base del grid en píxeles
OBSTACLE_PROBABILITY = 0.2

# Constantes del algoritmo genetico
POPULATION_SIZE = 50
MAX_GENERATIONS = 200
MUTATION_RATE = 0.3
CROSSOVER_RATE = 0.8
LOCAL_SEARCH_PERCENTAGE = 0.3
MAX_PATH_LENGTH = MAP_SIZE * 2
STAGNATION_THRESHOLD = 20  # Generaciones sin mejora antes de reiniciar
DIVERSITY_THRESHOLD = 0.1  # Umbral de diversidad mínima

# Direcciones de movimiento
DIRECTIONS = [(0, -1), (1, 0), (0, 1), (-1, 0)]  # arriba, derecha, abajo, izquierda
DIRECTION_NAMES = ['arriba', 'derecha', 'abajo', 'izquierda']


class Mapa:
    """Clase para representar el mapa de cuadricula con obstaculos."""
    
    def __init__(self, size: int = MAP_SIZE):
        self.size = size
        self.grid = [[0 for _ in range(size)] for _ in range(size)]
        self.start = (1, 1)
        self.end = (size - 2, size - 2)
        self._generar_obstaculos()
    
    def _generar_obstaculos(self):
        """Genera obstaculos aleatorios en el mapa."""
        for i in range(self.size):
            for j in range(self.size):
                if (i, j) != self.start and (i, j) != self.end:
                    if random.random() < OBSTACLE_PROBABILITY:
                        self.grid[i][j] = 1  # 1 = obstaculo
    
    def es_valida(self, pos: Tuple[int, int]) -> bool:
        """Verifica si una posicion es valida (dentro del mapa y sin obstaculos)."""
        x, y = pos
        return (0 <= x < self.size and 
                0 <= y < self.size and 
                self.grid[x][y] != 1)
    
    def distancia_manhattan(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
        """Calcula la distancia Manhattan entre dos posiciones."""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


class Individuo:
    """Representa un individuo (ruta) en el algoritmo genetico."""
    
    def __init__(self, mapa: Mapa, ruta: Optional[List[int]] = None):
        self.mapa = mapa
        self.ruta = ruta if ruta else self._generar_ruta_aleatoria()
        self.fitness = 0
        self.longitud_ruta = 0
        self.llego_al_final = False
        self._evaluar_fitness()
    
    def _generar_ruta_aleatoria(self) -> List[int]:
        """Genera una ruta aleatoria valida."""
        ruta = []
        pos_actual = self.mapa.start
        
        for _ in range(MAX_PATH_LENGTH):
            # Si llegamos al final, terminar
            if pos_actual == self.mapa.end:
                break
            
            # Intentar movimientos validos
            movimientos_validos = []
            for i, (dx, dy) in enumerate(DIRECTIONS):
                nueva_pos = (pos_actual[0] + dx, pos_actual[1] + dy)
                if self.mapa.es_valida(nueva_pos):
                    movimientos_validos.append(i)
            
            if movimientos_validos:
                movimiento = random.choice(movimientos_validos)
                ruta.append(movimiento)
                pos_actual = (pos_actual[0] + DIRECTIONS[movimiento][0], 
                            pos_actual[1] + DIRECTIONS[movimiento][1])
            else:
                # Si no hay movimientos validos, terminar
                break
        
        return ruta
    
    def _evaluar_fitness(self):
        """Evalua el fitness del individuo con mejor guia hacia el objetivo."""
        pos_actual = self.mapa.start
        longitud = 0
        penalizacion_colision = 0
        distancia_inicial = self.mapa.distancia_manhattan(self.mapa.start, self.mapa.end)
        progreso_hacia_objetivo = 0
        
        # Simular la ruta paso a paso
        for i, movimiento in enumerate(self.ruta):
            dx, dy = DIRECTIONS[movimiento]
            nueva_pos = (pos_actual[0] + dx, pos_actual[1] + dy)
            
            if self.mapa.es_valida(nueva_pos):
                pos_actual = nueva_pos
                longitud += 1
                
                # Calcular progreso hacia el objetivo
                distancia_actual = self.mapa.distancia_manhattan(pos_actual, self.mapa.end)
                progreso_hacia_objetivo += max(0, distancia_inicial - distancia_actual)
                distancia_inicial = distancia_actual
            else:
                penalizacion_colision += 20  # Penalizar colisiones más severamente
        
        # Verificar si llego al final
        if pos_actual == self.mapa.end:
            self.llego_al_final = True
            # Fitness muy alto para rutas que llegan al objetivo
            self.fitness = 10000 - longitud * 10  # Penalizar rutas muy largas
        else:
            self.llego_al_final = False
            # Fitness basado en progreso hacia el objetivo y distancia final
            distancia_final = self.mapa.distancia_manhattan(pos_actual, self.mapa.end)
            
            # Fitness que premia el progreso hacia el objetivo
            fitness_progreso = progreso_hacia_objetivo * 100
            fitness_distancia = -distancia_final * 50
            fitness_longitud = -len(self.ruta) * 5
            
            self.fitness = fitness_progreso + fitness_distancia + fitness_longitud - penalizacion_colision
        
        self.longitud_ruta = longitud
    
    def aplicar_mutacion(self):
        """Aplica mutacion al individuo con diferentes tipos de mutacion."""
        if random.random() < MUTATION_RATE and self.ruta:
            tipo_mutacion = random.choice(['cambio', 'insercion', 'eliminacion', 'inversion'])
            
            if tipo_mutacion == 'cambio' and len(self.ruta) > 0:
                # Cambiar una direccion aleatoria
                indice = random.randint(0, len(self.ruta) - 1)
                self.ruta[indice] = random.randint(0, 3)
                
            elif tipo_mutacion == 'insercion' and len(self.ruta) < MAX_PATH_LENGTH:
                # Insertar una nueva direccion
                indice = random.randint(0, len(self.ruta))
                nueva_direccion = random.randint(0, 3)
                self.ruta.insert(indice, nueva_direccion)
                
            elif tipo_mutacion == 'eliminacion' and len(self.ruta) > 1:
                # Eliminar una direccion
                indice = random.randint(0, len(self.ruta) - 1)
                del self.ruta[indice]
                
            elif tipo_mutacion == 'inversion' and len(self.ruta) > 2:
                # Invertir una subsecuencia
                inicio = random.randint(0, len(self.ruta) - 2)
                fin = random.randint(inicio + 1, len(self.ruta) - 1)
                self.ruta[inicio:fin+1] = self.ruta[inicio:fin+1][::-1]
            
            self._evaluar_fitness()
    
    def cruzar_con(self, otro: 'Individuo') -> Tuple['Individuo', 'Individuo']:
        """Cruza este individuo con otro para crear dos hijos con crossover mejorado."""
        if not self.ruta or not otro.ruta:
            return copy.deepcopy(self), copy.deepcopy(otro)
        
        # Crossover uniforme con probabilidad de seleccionar de cada padre
        hijo1_ruta = []
        hijo2_ruta = []
        
        max_len = max(len(self.ruta), len(otro.ruta))
        
        for i in range(max_len):
            # Para cada posicion, elegir aleatoriamente de cual padre tomar
            if i < len(self.ruta) and i < len(otro.ruta):
                if random.random() < 0.5:
                    hijo1_ruta.append(self.ruta[i])
                    hijo2_ruta.append(otro.ruta[i])
                else:
                    hijo1_ruta.append(otro.ruta[i])
                    hijo2_ruta.append(self.ruta[i])
            elif i < len(self.ruta):
                hijo1_ruta.append(self.ruta[i])
                hijo2_ruta.append(random.randint(0, 3))  # Generar aleatorio
            else:
                hijo1_ruta.append(random.randint(0, 3))  # Generar aleatorio
                hijo2_ruta.append(otro.ruta[i])
        
        # Limitar la longitud máxima
        hijo1_ruta = hijo1_ruta[:MAX_PATH_LENGTH]
        hijo2_ruta = hijo2_ruta[:MAX_PATH_LENGTH]
        
        hijo1 = Individuo(self.mapa, hijo1_ruta)
        hijo2 = Individuo(self.mapa, hijo2_ruta)
        
        return hijo1, hijo2


class BusquedaLocal:
    """Implementa busqueda local mejorada para refinamiento de rutas."""
    
    def __init__(self, visualizador=None):
        self.visualizador = visualizador
    
    def aplicar_busqueda_local(self, individuo: Individuo) -> Individuo:
        """Aplica busqueda local mejorada al individuo."""
        mejor_individuo = copy.deepcopy(individuo)
        mejorado = True
        iteraciones = 0
        max_iteraciones = 50
        
        while mejorado and iteraciones < max_iteraciones:
            mejorado = False
            iteraciones += 1
            
            # Intentar diferentes tipos de mejoras locales
            mejoras = [
                BusquedaLocal._mejorar_eliminando_ciclos,
                BusquedaLocal._mejorar_acortando_ruta,
                BusquedaLocal._mejorar_direccion_objetivo,
                BusquedaLocal._mejorar_2opt
            ]
            
            for mejora in mejoras:
                candidato = mejora(mejor_individuo)
                # Registrar intento de búsqueda local
                if self.visualizador:
                    self.visualizador.busquedas_locales.append(candidato)
                if candidato.fitness > mejor_individuo.fitness:
                    mejor_individuo = candidato
                    mejorado = True
                    break
        
        return mejor_individuo
    
    @staticmethod
    def _mejorar_eliminando_ciclos(individuo: Individuo) -> Individuo:
        """Elimina ciclos innecesarios en la ruta."""
        if not individuo.ruta:
            return copy.deepcopy(individuo)
        
        pos_actual = individuo.mapa.start
        ruta_optimizada = []
        posiciones_visitadas = {pos_actual: 0}
        
        for i, movimiento in enumerate(individuo.ruta):
            dx, dy = DIRECTIONS[movimiento]
            nueva_pos = (pos_actual[0] + dx, pos_actual[1] + dy)
            
            if individuo.mapa.es_valida(nueva_pos):
                pos_actual = nueva_pos
                
                # Si ya visitamos esta posicion, eliminar el ciclo
                if pos_actual in posiciones_visitadas:
                    # Eliminar el ciclo
                    inicio_ciclo = posiciones_visitadas[pos_actual]
                    ruta_optimizada = ruta_optimizada[:inicio_ciclo]
                    posiciones_visitadas = {k: v for k, v in posiciones_visitadas.items() if v < inicio_ciclo}
                
                ruta_optimizada.append(movimiento)
                posiciones_visitadas[pos_actual] = len(ruta_optimizada) - 1
            else:
                break
        
        return Individuo(individuo.mapa, ruta_optimizada)
    
    @staticmethod
    def _mejorar_acortando_ruta(individuo: Individuo) -> Individuo:
        """Intenta acortar la ruta eliminando pasos innecesarios."""
        if len(individuo.ruta) < 3:
            return copy.deepcopy(individuo)
        
        mejor_ruta = individuo.ruta.copy()
        
        # Intentar eliminar cada paso y ver si mejora
        for i in range(len(individuo.ruta)):
            ruta_candidata = individuo.ruta[:i] + individuo.ruta[i+1:]
            candidato = Individuo(individuo.mapa, ruta_candidata)
            
            if candidato.fitness > individuo.fitness:
                mejor_ruta = ruta_candidata
                break
        
        return Individuo(individuo.mapa, mejor_ruta)
    
    @staticmethod
    def _mejorar_direccion_objetivo(individuo: Individuo) -> Individuo:
        """Mejora la ruta moviéndose más directamente hacia el objetivo."""
        if not individuo.ruta:
            return copy.deepcopy(individuo)
        
        pos_actual = individuo.mapa.start
        ruta_mejorada = []
        
        for movimiento in individuo.ruta:
            dx, dy = DIRECTIONS[movimiento]
            nueva_pos = (pos_actual[0] + dx, pos_actual[1] + dy)
            
            if individuo.mapa.es_valida(nueva_pos):
                pos_actual = nueva_pos
                
                # Calcular dirección hacia el objetivo
                dx_objetivo = individuo.mapa.end[0] - pos_actual[0]
                dy_objetivo = individuo.mapa.end[1] - pos_actual[1]
                
                # Elegir movimiento que se acerque más al objetivo
                mejor_movimiento = movimiento
                mejor_distancia = float('inf')
                
                for i, (dx_dir, dy_dir) in enumerate(DIRECTIONS):
                    pos_candidata = (pos_actual[0] + dx_dir, pos_actual[1] + dy_dir)
                    if individuo.mapa.es_valida(pos_candidata):
                        distancia = individuo.mapa.distancia_manhattan(pos_candidata, individuo.mapa.end)
                        if distancia < mejor_distancia:
                            mejor_distancia = distancia
                            mejor_movimiento = i
                
                ruta_mejorada.append(mejor_movimiento)
            else:
                break
        
        return Individuo(individuo.mapa, ruta_mejorada)
    
    @staticmethod
    def _mejorar_2opt(individuo: Individuo) -> Individuo:
        """Aplica mejora 2-opt tradicional."""
        mejor_individuo = copy.deepcopy(individuo)
        
        if len(individuo.ruta) < 3:
            return mejor_individuo
        
        ruta_actual = mejor_individuo.ruta.copy()
        
        # Intentar todas las inversiones posibles
        for i in range(len(ruta_actual)):
            for j in range(i + 2, len(ruta_actual)):
                # Crear nueva ruta invirtiendo la subsecuencia i-j
                nueva_ruta = ruta_actual[:i] + ruta_actual[i:j+1][::-1] + ruta_actual[j+1:]
                
                # Evaluar la nueva ruta
                nuevo_individuo = Individuo(individuo.mapa, nueva_ruta)
                
                if nuevo_individuo.fitness > mejor_individuo.fitness:
                    mejor_individuo = nuevo_individuo
                    ruta_actual = nueva_ruta
                    break
            
            if mejor_individuo.fitness > individuo.fitness:
                break
        
        return mejor_individuo


class AlgoritmoMemetico:
    """Implementa el algoritmo memetico completo con deteccion de estancamiento."""
    
    def __init__(self, mapa: Mapa, visualizador=None):
        self.mapa = mapa
        self.poblacion = []
        self.mejor_individuo = None
        self.generacion_actual = 0
        self.historial_fitness = []
        self.generaciones_sin_mejora = 0
        self.mejor_fitness_historico = float('-inf')
        self.busqueda_local = BusquedaLocal(visualizador)
        
    def inicializar_poblacion(self):
        """Inicializa la poblacion con individuos aleatorios."""
        self.poblacion = []
        for _ in range(POPULATION_SIZE):
            individuo = Individuo(self.mapa)
            self.poblacion.append(individuo)
        
        self._actualizar_mejor_individuo()
    
    def _actualizar_mejor_individuo(self):
        """Actualiza el mejor individuo de la poblacion y detecta estancamiento."""
        mejor = max(self.poblacion, key=lambda x: x.fitness)
        
        if self.mejor_individuo is None or mejor.fitness > self.mejor_individuo.fitness:
            self.mejor_individuo = copy.deepcopy(mejor)
            self.generaciones_sin_mejora = 0
            if mejor.fitness > self.mejor_fitness_historico:
                self.mejor_fitness_historico = mejor.fitness
        else:
            self.generaciones_sin_mejora += 1
    
    def _calcular_diversidad(self) -> float:
        """Calcula la diversidad de la poblacion."""
        if len(self.poblacion) < 2:
            return 0.0
        
        diversidad_total = 0.0
        comparaciones = 0
        
        for i in range(len(self.poblacion)):
            for j in range(i + 1, len(self.poblacion)):
                # Calcular diferencia entre rutas
                ruta1 = self.poblacion[i].ruta
                ruta2 = self.poblacion[j].ruta
                
                # Calcular distancia de Hamming normalizada
                max_len = max(len(ruta1), len(ruta2))
                if max_len == 0:
                    continue
                
                diferencias = 0
                for k in range(max_len):
                    val1 = ruta1[k] if k < len(ruta1) else -1
                    val2 = ruta2[k] if k < len(ruta2) else -1
                    if val1 != val2:
                        diferencias += 1
                
                diversidad_total += diferencias / max_len
                comparaciones += 1
        
        return diversidad_total / comparaciones if comparaciones > 0 else 0.0
    
    def _reiniciar_poblacion_parcial(self):
        """Reinicia parcialmente la poblacion manteniendo los mejores individuos."""
        # Mantener el 20% de los mejores individuos
        num_mantener = max(1, int(POPULATION_SIZE * 0.2))
        mejores_indices = sorted(range(len(self.poblacion)), 
                               key=lambda i: self.poblacion[i].fitness, 
                               reverse=True)[:num_mantener]
        
        nueva_poblacion = [copy.deepcopy(self.poblacion[i]) for i in mejores_indices]
        
        # Generar nuevos individuos aleatorios para el resto
        while len(nueva_poblacion) < POPULATION_SIZE:
            individuo = Individuo(self.mapa)
            nueva_poblacion.append(individuo)
        
        self.poblacion = nueva_poblacion
        self.generaciones_sin_mejora = 0
        print(f"Poblacion reiniciada parcialmente en generacion {self.generacion_actual}")
    
    def seleccion_torneo(self, tamano_torneo: int = 3) -> Individuo:
        """Selecciona un individuo usando torneo."""
        torneo = random.sample(self.poblacion, tamano_torneo)
        return max(torneo, key=lambda x: x.fitness)
    
    def nueva_generacion(self):
        """Genera una nueva generacion con deteccion de estancamiento."""
        # Verificar si necesitamos reiniciar la poblacion
        if self.generaciones_sin_mejora >= STAGNATION_THRESHOLD:
            diversidad = self._calcular_diversidad()
            if diversidad < DIVERSITY_THRESHOLD:
                self._reiniciar_poblacion_parcial()
                return
        
        nueva_poblacion = []
        
        # Elitismo: mantener el mejor individuo
        nueva_poblacion.append(copy.deepcopy(self.mejor_individuo))
        
        # Generar el resto de la poblacion
        while len(nueva_poblacion) < POPULATION_SIZE:
            # Seleccionar padres
            padre1 = self.seleccion_torneo()
            padre2 = self.seleccion_torneo()
            
            # Cruce
            if random.random() < CROSSOVER_RATE:
                hijo1, hijo2 = padre1.cruzar_con(padre2)
                nueva_poblacion.extend([hijo1, hijo2])
            else:
                nueva_poblacion.extend([copy.deepcopy(padre1), copy.deepcopy(padre2)])
        
        # Truncar si excedemos el tamano
        nueva_poblacion = nueva_poblacion[:POPULATION_SIZE]
        
        # Mutacion adaptativa basada en estancamiento
        tasa_mutacion_actual = MUTATION_RATE
        if self.generaciones_sin_mejora > STAGNATION_THRESHOLD // 2:
            tasa_mutacion_actual = min(0.8, MUTATION_RATE * 2)  # Aumentar mutacion
        
        for individuo in nueva_poblacion[1:]:  # No mutar el elitista
            if random.random() < tasa_mutacion_actual:
                individuo.aplicar_mutacion()
        
        # Busqueda local mejorada en los mejores individuos
        num_local_search = int(POPULATION_SIZE * LOCAL_SEARCH_PERCENTAGE)
        mejores_indices = sorted(range(len(nueva_poblacion)), 
                               key=lambda i: nueva_poblacion[i].fitness, 
                               reverse=True)[:num_local_search]
        
        for i in mejores_indices:
            nueva_poblacion[i] = self.busqueda_local.aplicar_busqueda_local(nueva_poblacion[i])
        
        self.poblacion = nueva_poblacion
        self._actualizar_mejor_individuo()
        self.generacion_actual += 1
        
        # Guardar historial
        self.historial_fitness.append(self.mejor_individuo.fitness)


class VisualizadorMemetico:
    """Interfaz grafica para visualizar el algoritmo memetico."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Algoritmo Memético - Búsqueda del Tesoro")
        self.root.geometry("800x700")
        
        self.mapa = Mapa()
        self.algoritmo = AlgoritmoMemetico(self.mapa, self)
        self.ejecutando = False
        self.pausado = False
        self.rutas_exploradas = []  # Para almacenar todas las rutas exploradas
        self.busquedas_locales = []  # Para almacenar intentos de búsqueda local
        
        self._crear_interfaz()
        self._dibujar_mapa()
    
    def _calcular_tamano_celda(self) -> int:
        """Calcula el tamaño de celda dinámico basado en el tamaño del mapa."""
        return BASE_GRID_SIZE // self.mapa.size
    
    def _crear_interfaz(self):
        """Crea la interfaz grafica."""
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Canvas para el mapa (se actualizará dinámicamente)
        cell_size = self._calcular_tamano_celda()
        self.canvas = tk.Canvas(main_frame, width=self.mapa.size * cell_size, 
                               height=self.mapa.size * cell_size, bg='white')
        self.canvas.pack(side=tk.LEFT, padx=(0, 10))
        
        # Panel de controles
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Botones
        ttk.Button(control_frame, text="Iniciar", command=self.iniciar).pack(pady=5, fill=tk.X)
        ttk.Button(control_frame, text="Pausar", command=self.pausar).pack(pady=5, fill=tk.X)
        ttk.Button(control_frame, text="Reiniciar", command=self.reiniciar).pack(pady=5, fill=tk.X)
        
        # Informacion
        info_frame = ttk.LabelFrame(control_frame, text="Informacion")
        info_frame.pack(fill=tk.X, pady=10)
        
        self.label_generacion = ttk.Label(info_frame, text="Generacion: 0")
        self.label_generacion.pack(anchor=tk.W)
        
        self.label_fitness = ttk.Label(info_frame, text="Mejor Fitness: 0")
        self.label_fitness.pack(anchor=tk.W)
        
        self.label_longitud = ttk.Label(info_frame, text="Longitud Ruta: 0")
        self.label_longitud.pack(anchor=tk.W)
        
        self.label_estado = ttk.Label(info_frame, text="Estado: Detenido")
        self.label_estado.pack(anchor=tk.W)
        
        self.label_diversidad = ttk.Label(info_frame, text="Diversidad: 0.00")
        self.label_diversidad.pack(anchor=tk.W)
        
        self.label_estancamiento = ttk.Label(info_frame, text="Sin mejora: 0")
        self.label_estancamiento.pack(anchor=tk.W)
        
        # Controles de visualizacion
        viz_frame = ttk.LabelFrame(control_frame, text="Visualizacion")
        viz_frame.pack(fill=tk.X, pady=10)
        
        self.var_mostrar_todas_rutas = tk.BooleanVar(value=True)
        ttk.Checkbutton(viz_frame, text="Mostrar todas las rutas", 
                       variable=self.var_mostrar_todas_rutas).pack(anchor=tk.W)
        
        self.var_mostrar_busqueda_local = tk.BooleanVar(value=True)
        ttk.Checkbutton(viz_frame, text="Mostrar búsqueda local", 
                       variable=self.var_mostrar_busqueda_local).pack(anchor=tk.W)
        
        ttk.Button(viz_frame, text="Limpiar rutas", command=self._limpiar_rutas).pack(pady=5, fill=tk.X)
        
        # Parametros editables
        params_frame = ttk.LabelFrame(control_frame, text="Parametros")
        params_frame.pack(fill=tk.X, pady=10)
        
        # Tamaño del mapa
        ttk.Label(params_frame, text="Tamaño del mapa:").pack(anchor=tk.W)
        self.var_map_size = tk.IntVar(value=MAP_SIZE)
        map_size_frame = ttk.Frame(params_frame)
        map_size_frame.pack(fill=tk.X, pady=2)
        ttk.Entry(map_size_frame, textvariable=self.var_map_size, width=10).pack(side=tk.LEFT)
        ttk.Label(map_size_frame, text="x" + str(self.var_map_size.get())).pack(side=tk.LEFT, padx=(5,0))
        
        # Probabilidad de obstáculos
        ttk.Label(params_frame, text="Probabilidad obstáculos:").pack(anchor=tk.W)
        self.var_obstacle_prob = tk.DoubleVar(value=OBSTACLE_PROBABILITY)
        obstacle_frame = ttk.Frame(params_frame)
        obstacle_frame.pack(fill=tk.X, pady=2)
        ttk.Entry(obstacle_frame, textvariable=self.var_obstacle_prob, width=10).pack(side=tk.LEFT)
        ttk.Label(obstacle_frame, text="(0.0-1.0)").pack(side=tk.LEFT, padx=(5,0))
        
        # Tamaño de población
        ttk.Label(params_frame, text="Tamaño población:").pack(anchor=tk.W)
        self.var_population_size = tk.IntVar(value=POPULATION_SIZE)
        ttk.Entry(params_frame, textvariable=self.var_population_size, width=10).pack(anchor=tk.W, pady=2)
        
        # Tasa de mutación
        ttk.Label(params_frame, text="Tasa mutación:").pack(anchor=tk.W)
        self.var_mutation_rate = tk.DoubleVar(value=MUTATION_RATE)
        mutation_frame = ttk.Frame(params_frame)
        mutation_frame.pack(fill=tk.X, pady=2)
        ttk.Entry(mutation_frame, textvariable=self.var_mutation_rate, width=10).pack(side=tk.LEFT)
        ttk.Label(mutation_frame, text="(0.0-1.0)").pack(side=tk.LEFT, padx=(5,0))
        
        # Tasa de cruce
        ttk.Label(params_frame, text="Tasa cruce:").pack(anchor=tk.W)
        self.var_crossover_rate = tk.DoubleVar(value=CROSSOVER_RATE)
        crossover_frame = ttk.Frame(params_frame)
        crossover_frame.pack(fill=tk.X, pady=2)
        ttk.Entry(crossover_frame, textvariable=self.var_crossover_rate, width=10).pack(side=tk.LEFT)
        ttk.Label(crossover_frame, text="(0.0-1.0)").pack(side=tk.LEFT, padx=(5,0))
        
        # Porcentaje búsqueda local
        ttk.Label(params_frame, text="Búsqueda local:").pack(anchor=tk.W)
        self.var_local_search = tk.DoubleVar(value=LOCAL_SEARCH_PERCENTAGE)
        local_frame = ttk.Frame(params_frame)
        local_frame.pack(fill=tk.X, pady=2)
        ttk.Entry(local_frame, textvariable=self.var_local_search, width=10).pack(side=tk.LEFT)
        ttk.Label(local_frame, text="(0.0-1.0)").pack(side=tk.LEFT, padx=(5,0))
        
        # Máximo generaciones
        ttk.Label(params_frame, text="Máx. generaciones:").pack(anchor=tk.W)
        self.var_max_generations = tk.IntVar(value=MAX_GENERATIONS)
        ttk.Entry(params_frame, textvariable=self.var_max_generations, width=10).pack(anchor=tk.W, pady=2)
    
    def _dibujar_mapa(self):
        """Dibuja el mapa en el canvas."""
        self.canvas.delete("all")
        
        # Calcular tamaño de celda dinámico
        cell_size = self._calcular_tamano_celda()
        
        # Actualizar tamaño del canvas
        self.canvas.config(width=self.mapa.size * cell_size, height=self.mapa.size * cell_size)
        
        # Dibujar cuadricula
        for i in range(self.mapa.size + 1):
            self.canvas.create_line(i * cell_size, 0, i * cell_size, self.mapa.size * cell_size, fill='lightgray')
            self.canvas.create_line(0, i * cell_size, self.mapa.size * cell_size, i * cell_size, fill='lightgray')
        
        # Dibujar obstaculos como rocas
        for i in range(self.mapa.size):
            for j in range(self.mapa.size):
                if self.mapa.grid[i][j] == 1:
                    x = j * cell_size + cell_size // 2
                    y = i * cell_size + cell_size // 2
                    self.canvas.create_text(x, y, text='🪨', font=('Arial', max(8, cell_size//2)), tags="obstaculo")
        
        # Dibujar punto inicial como persona
        start_x, start_y = self.mapa.start[1] * cell_size + cell_size // 2, self.mapa.start[0] * cell_size + cell_size // 2
        self.canvas.create_text(start_x, start_y, text='🧑', font=('Arial', max(8, cell_size//2)), tags="persona")
        
        # Dibujar punto final como tesoro
        end_x, end_y = self.mapa.end[1] * cell_size + cell_size // 2, self.mapa.end[0] * cell_size + cell_size // 2
        self.canvas.create_text(end_x, end_y, text='🏆', font=('Arial', max(8, cell_size//2)), tags="tesoro")
    
    def _dibujar_ruta(self, individuo: Individuo):
        """Dibuja la ruta del individuo en el canvas."""
        # Limpiar ruta anterior
        self.canvas.delete("ruta")
        
        if not individuo.ruta:
            return
        
        # Calcular tamaño de celda dinámico
        cell_size = self._calcular_tamano_celda()
        
        pos_actual = self.mapa.start
        puntos_ruta = [pos_actual]
        
        # Simular la ruta
        for movimiento in individuo.ruta:
            dx, dy = DIRECTIONS[movimiento]
            nueva_pos = (pos_actual[0] + dx, pos_actual[1] + dy)
            
            if self.mapa.es_valida(nueva_pos):
                pos_actual = nueva_pos
                puntos_ruta.append(pos_actual)
            else:
                break
        
        # Dibujar la ruta como huellas
        for i in range(len(puntos_ruta) - 1):
            x1 = puntos_ruta[i][1] * cell_size + cell_size // 2
            y1 = puntos_ruta[i][0] * cell_size + cell_size // 2
            x2 = puntos_ruta[i + 1][1] * cell_size + cell_size // 2
            y2 = puntos_ruta[i + 1][0] * cell_size + cell_size // 2
            
            # Dibujar línea de conexión
            self.canvas.create_line(x1, y1, x2, y2, fill='gold', width=max(1, cell_size//12), tags="ruta")
            
            # Dibujar huella en cada punto intermedio
            if i < len(puntos_ruta) - 1:
                self.canvas.create_text(x1, y1, text='👣', font=('Arial', max(6, cell_size//4)), tags="ruta")
    
    def _dibujar_todas_las_rutas(self):
        """Dibuja todas las rutas exploradas en colores diferentes."""
        if not self.var_mostrar_todas_rutas.get():
            return
            
        cell_size = self._calcular_tamano_celda()
        
        # Dibujar rutas de la población actual
        for i, individuo in enumerate(self.algoritmo.poblacion):
            if individuo.ruta:
                self._dibujar_ruta_individual(individuo, cell_size, 'lightblue', f"ruta_pob_{i}")
    
    def _dibujar_busquedas_locales(self):
        """Dibuja los intentos de búsqueda local."""
        if not self.var_mostrar_busqueda_local.get():
            return
            
        cell_size = self._calcular_tamano_celda()
        
        # Dibujar búsquedas locales recientes
        for i, ruta in enumerate(self.busquedas_locales[-10:]):  # Solo las últimas 10
            if ruta:
                self._dibujar_ruta_individual(ruta, cell_size, 'lightgreen', f"busqueda_local_{i}")
    
    def _dibujar_ruta_individual(self, individuo: Individuo, cell_size: int, color: str, tag: str):
        """Dibuja una ruta individual con un color específico."""
        if not individuo.ruta:
            return
            
        pos_actual = self.mapa.start
        puntos_ruta = [pos_actual]
        
        # Simular la ruta
        for movimiento in individuo.ruta:
            dx, dy = DIRECTIONS[movimiento]
            nueva_pos = (pos_actual[0] + dx, pos_actual[1] + dy)
            
            if self.mapa.es_valida(nueva_pos):
                pos_actual = nueva_pos
                puntos_ruta.append(pos_actual)
            else:
                break
        
        # Dibujar la ruta
        for i in range(len(puntos_ruta) - 1):
            x1 = puntos_ruta[i][1] * cell_size + cell_size // 2
            y1 = puntos_ruta[i][0] * cell_size + cell_size // 2
            x2 = puntos_ruta[i + 1][1] * cell_size + cell_size // 2
            y2 = puntos_ruta[i + 1][0] * cell_size + cell_size // 2
            
            self.canvas.create_line(x1, y1, x2, y2, fill=color, width=1, tags=tag)
    
    def _limpiar_rutas(self):
        """Limpia todas las rutas exploradas del canvas."""
        self.canvas.delete("ruta_pob")
        self.canvas.delete("busqueda_local")
        self.rutas_exploradas.clear()
        self.busquedas_locales.clear()
    
    def _actualizar_informacion(self):
        """Actualiza la informacion mostrada en la interfaz."""
        if self.algoritmo.mejor_individuo:
            self.label_generacion.config(text=f"Generacion: {self.algoritmo.generacion_actual}")
            self.label_fitness.config(text=f"Mejor Fitness: {self.algoritmo.mejor_individuo.fitness:.2f}")
            self.label_longitud.config(text=f"Longitud Ruta: {self.algoritmo.mejor_individuo.longitud_ruta}")
            
            # Calcular y mostrar diversidad
            diversidad = self.algoritmo._calcular_diversidad()
            self.label_diversidad.config(text=f"Diversidad: {diversidad:.3f}")
            
            # Mostrar generaciones sin mejora
            self.label_estancamiento.config(text=f"Sin mejora: {self.algoritmo.generaciones_sin_mejora}")
            
            estado = "Ejecutando" if self.ejecutando else "Detenido"
            if self.pausado:
                estado = "Pausado"
            if self.algoritmo.mejor_individuo.llego_al_final:
                estado += " - Tesoro Encontrado"
            self.label_estado.config(text=f"Estado: {estado}")
    
    def iniciar(self):
        """Inicia la ejecucion del algoritmo."""
        if not self.ejecutando:
            if not self._validar_parametros():
                return
            self.ejecutando = True
            self.pausado = False
            self.algoritmo.inicializar_poblacion()
            self._ejecutar_algoritmo()
        else:
            self.pausado = False
    
    def pausar(self):
        """Pausa la ejecucion del algoritmo."""
        self.pausado = True
    
    def _validar_parametros(self) -> bool:
        """Valida que los parámetros estén en rangos válidos."""
        try:
            map_size = self.var_map_size.get()
            obstacle_prob = self.var_obstacle_prob.get()
            population_size = self.var_population_size.get()
            mutation_rate = self.var_mutation_rate.get()
            crossover_rate = self.var_crossover_rate.get()
            local_search = self.var_local_search.get()
            max_generations = self.var_max_generations.get()
            
            if map_size < 5 or map_size > 30:
                messagebox.showerror("Error", "Tamaño del mapa debe estar entre 5 y 30")
                return False
            
            if obstacle_prob < 0.0 or obstacle_prob > 1.0:
                messagebox.showerror("Error", "Probabilidad de obstáculos debe estar entre 0.0 y 1.0")
                return False
            
            if population_size < 10 or population_size > 200:
                messagebox.showerror("Error", "Tamaño de población debe estar entre 10 y 200")
                return False
            
            if mutation_rate < 0.0 or mutation_rate > 1.0:
                messagebox.showerror("Error", "Tasa de mutación debe estar entre 0.0 y 1.0")
                return False
            
            if crossover_rate < 0.0 or crossover_rate > 1.0:
                messagebox.showerror("Error", "Tasa de cruce debe estar entre 0.0 y 1.0")
                return False
            
            if local_search < 0.0 or local_search > 1.0:
                messagebox.showerror("Error", "Porcentaje de búsqueda local debe estar entre 0.0 y 1.0")
                return False
            
            if max_generations < 10 or max_generations > 1000:
                messagebox.showerror("Error", "Máximo de generaciones debe estar entre 10 y 1000")
                return False
            
            return True
            
        except tk.TclError:
            messagebox.showerror("Error", "Por favor ingrese valores numéricos válidos")
            return False
    
    def reiniciar(self):
        """Reinicia el algoritmo con nuevos parámetros."""
        if not self._validar_parametros():
            return
            
        self.ejecutando = False
        self.pausado = False
        
        # Crear nuevo mapa con los parámetros actualizados
        map_size = self.var_map_size.get()
        obstacle_prob = self.var_obstacle_prob.get()
        
        # Crear mapa temporal para generar obstáculos
        mapa_temp = Mapa(map_size)
        mapa_temp.grid = [[0 for _ in range(map_size)] for _ in range(map_size)]
        mapa_temp.start = (1, 1)
        mapa_temp.end = (map_size - 2, map_size - 2)
        
        # Generar obstáculos con la nueva probabilidad
        for i in range(map_size):
            for j in range(map_size):
                if (i, j) != mapa_temp.start and (i, j) != mapa_temp.end:
                    if random.random() < obstacle_prob:
                        mapa_temp.grid[i][j] = 1
        
        # Actualizar el mapa actual
        self.mapa = mapa_temp
        
        # Crear nuevo algoritmo con parámetros actualizados
        self.algoritmo = AlgoritmoMemetico(self.mapa, self)
        
        # Actualizar constantes globales para el algoritmo
        global POPULATION_SIZE, MUTATION_RATE, CROSSOVER_RATE, LOCAL_SEARCH_PERCENTAGE, MAX_GENERATIONS, MAX_PATH_LENGTH
        POPULATION_SIZE = self.var_population_size.get()
        MUTATION_RATE = self.var_mutation_rate.get()
        CROSSOVER_RATE = self.var_crossover_rate.get()
        LOCAL_SEARCH_PERCENTAGE = self.var_local_search.get()
        MAX_GENERATIONS = self.var_max_generations.get()
        MAX_PATH_LENGTH = map_size * 2
        
        self._limpiar_rutas()
        self._dibujar_mapa()
        self._actualizar_informacion()
        
        print(f"Mapa reiniciado: {map_size}x{map_size}, Obstáculos: {obstacle_prob:.2f}")
        print(f"Nuevos parámetros: Población={POPULATION_SIZE}, Mutación={MUTATION_RATE:.2f}, Cruce={CROSSOVER_RATE:.2f}")
    
    def _ejecutar_algoritmo(self):
        """Ejecuta el algoritmo memetico con animacion."""
        if not self.ejecutando:
            return
        
        if self.pausado:
            self.root.after(100, self._ejecutar_algoritmo)
            return
        
        # Ejecutar una generacion
        if self.algoritmo.generacion_actual < self.var_max_generations.get():
            self.algoritmo.nueva_generacion()
            
            # Actualizar visualizacion
            self._dibujar_ruta(self.algoritmo.mejor_individuo)
            self._dibujar_todas_las_rutas()
            self._dibujar_busquedas_locales()
            self._actualizar_informacion()
            
            # Verificar si se alcanzo el objetivo
            if self.algoritmo.mejor_individuo.llego_al_final:
                self.ejecutando = False
                self._actualizar_informacion()
                messagebox.showinfo("Tesoro Encontrado", 
                    f"El tesoro fue encontrado en {self.algoritmo.generacion_actual} generaciones\n"
                    f"Puntuación: {self.algoritmo.mejor_individuo.fitness:.2f}\n"
                    f"Pasos necesarios: {self.algoritmo.mejor_individuo.longitud_ruta}")
                return
            
            # Continuar con la siguiente generacion
            self.root.after(200, self._ejecutar_algoritmo)
        else:
            # Algoritmo terminado
            self.ejecutando = False
            self._actualizar_informacion()
            mensaje = f"Búsqueda completada después de {self.var_max_generations.get()} generaciones!\n"
            mensaje += f"Mejor puntuación: {self.algoritmo.mejor_individuo.fitness:.2f}\n"
            mensaje += f"Pasos en la ruta: {self.algoritmo.mejor_individuo.longitud_ruta}\n"
            if self.algoritmo.mejor_individuo.llego_al_final:
                mensaje += "Tesoro Encontrado"
            else:
                mensaje += "Tesoro no encontrado"
            messagebox.showinfo("Búsqueda Completada", mensaje)
    
    def ejecutar(self):
        """Inicia la aplicacion."""
        self.root.mainloop()


def main():
    """Funcion principal."""
    print("Iniciando Algoritmo Memetico para Ruta Mas Corta")
    print("=" * 50)
    print(f"Tamano del mapa: {MAP_SIZE}x{MAP_SIZE}")
    print(f"Tamano de poblacion: {POPULATION_SIZE}")
    print(f"Maximo de generaciones: {MAX_GENERATIONS}")
    print(f"Tasa de mutacion: {MUTATION_RATE}")
    print(f"Tasa de cruce: {CROSSOVER_RATE}")
    print(f"Porcentaje busqueda local: {LOCAL_SEARCH_PERCENTAGE*100}%")
    print("=" * 50)
    
    # Crear y ejecutar la aplicacion
    app = VisualizadorMemetico()
    app.ejecutar()


if __name__ == "__main__":
    main()
