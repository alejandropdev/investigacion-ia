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
MAP_SIZE = 20
CELL_SIZE = 25
OBSTACLE_PROBABILITY = 0.2

# Constantes del algoritmo genetico
POPULATION_SIZE = 50
MAX_GENERATIONS = 100
MUTATION_RATE = 0.1
CROSSOVER_RATE = 0.8
LOCAL_SEARCH_PERCENTAGE = 0.2
MAX_PATH_LENGTH = MAP_SIZE * 2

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
        """Evalua el fitness del individuo."""
        pos_actual = self.mapa.start
        longitud = 0
        penalizacion_colision = 0
        penalizacion_longitud = 0
        
        # Simular la ruta
        for movimiento in self.ruta:
            dx, dy = DIRECTIONS[movimiento]
            nueva_pos = (pos_actual[0] + dx, pos_actual[1] + dy)
            
            if self.mapa.es_valida(nueva_pos):
                pos_actual = nueva_pos
                longitud += 1
            else:
                penalizacion_colision += 10  # Penalizar colisiones
        
        # Verificar si llego al final
        if pos_actual == self.mapa.end:
            self.llego_al_final = True
            # Fitness positivo basado en longitud (mas corta = mejor)
            self.fitness = 1000 - longitud
        else:
            self.llego_al_final = False
            # Fitness negativo basado en distancia al objetivo
            distancia_final = self.mapa.distancia_manhattan(pos_actual, self.mapa.end)
            self.fitness = -distancia_final - penalizacion_colision - len(self.ruta)
        
        self.longitud_ruta = longitud
    
    def aplicar_mutacion(self):
        """Aplica mutacion al individuo."""
        if random.random() < MUTATION_RATE and self.ruta:
            # Mutacion: cambiar una direccion aleatoria
            indice = random.randint(0, len(self.ruta) - 1)
            self.ruta[indice] = random.randint(0, 3)
            self._evaluar_fitness()
    
    def cruzar_con(self, otro: 'Individuo') -> Tuple['Individuo', 'Individuo']:
        """Cruza este individuo con otro para crear dos hijos."""
        if not self.ruta or not otro.ruta:
            return copy.deepcopy(self), copy.deepcopy(otro)
        
        # Crossover de un punto
        punto_cruce = random.randint(1, min(len(self.ruta), len(otro.ruta)) - 1)
        
        hijo1_ruta = self.ruta[:punto_cruce] + otro.ruta[punto_cruce:]
        hijo2_ruta = otro.ruta[:punto_cruce] + self.ruta[punto_cruce:]
        
        hijo1 = Individuo(self.mapa, hijo1_ruta)
        hijo2 = Individuo(self.mapa, hijo2_ruta)
        
        return hijo1, hijo2


class BusquedaLocal:
    """Implementa busqueda local 2-opt para refinamiento de rutas."""
    
    @staticmethod
    def aplicar_2opt(individuo: Individuo) -> Individuo:
        """Aplica busqueda local 2-opt al individuo."""
        mejor_individuo = copy.deepcopy(individuo)
        mejorado = True
        
        while mejorado:
            mejorado = False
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
                        mejorado = True
                        break
                
                if mejorado:
                    break
        
        return mejor_individuo


class AlgoritmoMemetico:
    """Implementa el algoritmo memetico completo."""
    
    def __init__(self, mapa: Mapa):
        self.mapa = mapa
        self.poblacion = []
        self.mejor_individuo = None
        self.generacion_actual = 0
        self.historial_fitness = []
        
    def inicializar_poblacion(self):
        """Inicializa la poblacion con individuos aleatorios."""
        self.poblacion = []
        for _ in range(POPULATION_SIZE):
            individuo = Individuo(self.mapa)
            self.poblacion.append(individuo)
        
        self._actualizar_mejor_individuo()
    
    def _actualizar_mejor_individuo(self):
        """Actualiza el mejor individuo de la poblacion."""
        mejor = max(self.poblacion, key=lambda x: x.fitness)
        if self.mejor_individuo is None or mejor.fitness > self.mejor_individuo.fitness:
            self.mejor_individuo = copy.deepcopy(mejor)
    
    def seleccion_torneo(self, tamano_torneo: int = 3) -> Individuo:
        """Selecciona un individuo usando torneo."""
        torneo = random.sample(self.poblacion, tamano_torneo)
        return max(torneo, key=lambda x: x.fitness)
    
    def nueva_generacion(self):
        """Genera una nueva generacion."""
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
        
        # Mutacion
        for individuo in nueva_poblacion[1:]:  # No mutar el elitista
            individuo.aplicar_mutacion()
        
        # Busqueda local en los mejores individuos
        num_local_search = int(POPULATION_SIZE * LOCAL_SEARCH_PERCENTAGE)
        mejores_indices = sorted(range(len(nueva_poblacion)), 
                               key=lambda i: nueva_poblacion[i].fitness, 
                               reverse=True)[:num_local_search]
        
        for i in mejores_indices:
            nueva_poblacion[i] = BusquedaLocal.aplicar_2opt(nueva_poblacion[i])
        
        self.poblacion = nueva_poblacion
        self._actualizar_mejor_individuo()
        self.generacion_actual += 1
        
        # Guardar historial
        self.historial_fitness.append(self.mejor_individuo.fitness)


class VisualizadorMemetico:
    """Interfaz grafica para visualizar el algoritmo memetico."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Algoritmo Memetico - Ruta Mas Corta")
        self.root.geometry("800x700")
        
        self.mapa = Mapa()
        self.algoritmo = AlgoritmoMemetico(self.mapa)
        self.ejecutando = False
        self.pausado = False
        
        self._crear_interfaz()
        self._dibujar_mapa()
    
    def _crear_interfaz(self):
        """Crea la interfaz grafica."""
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Canvas para el mapa
        self.canvas = tk.Canvas(main_frame, width=MAP_SIZE * CELL_SIZE, 
                               height=MAP_SIZE * CELL_SIZE, bg='white')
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
        
        # Parametros
        params_frame = ttk.LabelFrame(control_frame, text="Parametros")
        params_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(params_frame, text=f"Poblacion: {POPULATION_SIZE}").pack(anchor=tk.W)
        ttk.Label(params_frame, text=f"Mutacion: {MUTATION_RATE}").pack(anchor=tk.W)
        ttk.Label(params_frame, text=f"Cruce: {CROSSOVER_RATE}").pack(anchor=tk.W)
        ttk.Label(params_frame, text=f"Busqueda Local: {LOCAL_SEARCH_PERCENTAGE*100}%").pack(anchor=tk.W)
    
    def _dibujar_mapa(self):
        """Dibuja el mapa en el canvas."""
        self.canvas.delete("all")
        
        # Dibujar cuadricula
        for i in range(MAP_SIZE + 1):
            self.canvas.create_line(i * CELL_SIZE, 0, i * CELL_SIZE, MAP_SIZE * CELL_SIZE, fill='lightgray')
            self.canvas.create_line(0, i * CELL_SIZE, MAP_SIZE * CELL_SIZE, i * CELL_SIZE, fill='lightgray')
        
        # Dibujar obstaculos
        for i in range(MAP_SIZE):
            for j in range(MAP_SIZE):
                if self.mapa.grid[i][j] == 1:
                    x1, y1 = j * CELL_SIZE + 1, i * CELL_SIZE + 1
                    x2, y2 = (j + 1) * CELL_SIZE - 1, (i + 1) * CELL_SIZE - 1
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill='black')
        
        # Dibujar punto inicial
        start_x, start_y = self.mapa.start[1] * CELL_SIZE + CELL_SIZE // 2, self.mapa.start[0] * CELL_SIZE + CELL_SIZE // 2
        self.canvas.create_oval(start_x - 8, start_y - 8, start_x + 8, start_y + 8, fill='green', outline='darkgreen')
        
        # Dibujar punto final
        end_x, end_y = self.mapa.end[1] * CELL_SIZE + CELL_SIZE // 2, self.mapa.end[0] * CELL_SIZE + CELL_SIZE // 2
        self.canvas.create_oval(end_x - 8, end_y - 8, end_x + 8, end_y + 8, fill='red', outline='darkred')
    
    def _dibujar_ruta(self, individuo: Individuo):
        """Dibuja la ruta del individuo en el canvas."""
        # Limpiar ruta anterior
        self.canvas.delete("ruta")
        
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
            x1 = puntos_ruta[i][1] * CELL_SIZE + CELL_SIZE // 2
            y1 = puntos_ruta[i][0] * CELL_SIZE + CELL_SIZE // 2
            x2 = puntos_ruta[i + 1][1] * CELL_SIZE + CELL_SIZE // 2
            y2 = puntos_ruta[i + 1][0] * CELL_SIZE + CELL_SIZE // 2
            
            self.canvas.create_line(x1, y1, x2, y2, fill='blue', width=3, tags="ruta")
    
    def _actualizar_informacion(self):
        """Actualiza la informacion mostrada en la interfaz."""
        if self.algoritmo.mejor_individuo:
            self.label_generacion.config(text=f"Generacion: {self.algoritmo.generacion_actual}")
            self.label_fitness.config(text=f"Mejor Fitness: {self.algoritmo.mejor_individuo.fitness:.2f}")
            self.label_longitud.config(text=f"Longitud Ruta: {self.algoritmo.mejor_individuo.longitud_ruta}")
            
            estado = "Ejecutando" if self.ejecutando else "Detenido"
            if self.pausado:
                estado = "Pausado"
            self.label_estado.config(text=f"Estado: {estado}")
    
    def iniciar(self):
        """Inicia la ejecucion del algoritmo."""
        if not self.ejecutando:
            self.ejecutando = True
            self.pausado = False
            self.algoritmo.inicializar_poblacion()
            self._ejecutar_algoritmo()
        else:
            self.pausado = False
    
    def pausar(self):
        """Pausa la ejecucion del algoritmo."""
        self.pausado = True
    
    def reiniciar(self):
        """Reinicia el algoritmo."""
        self.ejecutando = False
        self.pausado = False
        self.algoritmo = AlgoritmoMemetico(self.mapa)
        self._dibujar_mapa()
        self._actualizar_informacion()
    
    def _ejecutar_algoritmo(self):
        """Ejecuta el algoritmo memetico con animacion."""
        if not self.ejecutando:
            return
        
        if self.pausado:
            self.root.after(100, self._ejecutar_algoritmo)
            return
        
        # Ejecutar una generacion
        if self.algoritmo.generacion_actual < MAX_GENERATIONS:
            self.algoritmo.nueva_generacion()
            
            # Actualizar visualizacion
            self._dibujar_ruta(self.algoritmo.mejor_individuo)
            self._actualizar_informacion()
            
            # Continuar con la siguiente generacion
            self.root.after(200, self._ejecutar_algoritmo)
        else:
            # Algoritmo terminado
            self.ejecutando = False
            self._actualizar_informacion()
            messagebox.showinfo("Completado", f"Algoritmo completado!\nMejor fitness: {self.algoritmo.mejor_individuo.fitness:.2f}\nLongitud de ruta: {self.algoritmo.mejor_individuo.longitud_ruta}")
    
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
