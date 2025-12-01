

Proyecto Sistemas Operativos

Monitor de procesos del sistema, desarrollado en python para ser ejecutado desde la terminal, que muestra en tiempo real:
	- Uso total de CPU
	- Uso total de memoria RAM
	- Lista de 25 procesos que consumen más recursos

La lista de procesos se puede ordenar según los siguientes 3 criterios:
	- Uso de CPU (modo por defecto)
	- Uso de memoria RAM
	- Uso de CPU + memoria RAM (suma de ambas métricas)

Ejemplos de uso:
	- Para ordenar procesos según uso de CPU: "python3 MonitorSO.py cpu" o simplemente "python3 MonitorSO.py"
	- Para ordenar procesos según uso de RAM: "python3 MonitorSO.py ram"
	- Para ordenar procesos según la suma de ambas metricas anteriores: "python3 MonitorSO.py cpu-ram"

Se mostrará una tabla de los 25 procesos con mayor consumo del recurso/recursos seleccionados, ordenado de mayor a menor,
que incluye PID, nombre del proceso, porcentaje de uso de CPU y cantidad de uso de RAM,
donde se muestran en rojo las filas correspondientes a procesos con un consumo de almenos el 10% de CPU o RAM