import psutil
import time
import sys
from rich.live import Live
from rich.table import Table
from rich.console import Console

consola = Console()


modo_orden = "cpu"

# Leer el tipo de ordenamiento deseado
# Valida que sea un ordenamiento permitido, en caso contrario lanza un mensaje y finaliza
if len(sys.argv) > 1:
    argumento = sys.argv[1].lower()
    if argumento in ("cpu", "ram", "cpu-ram"):
        modo_orden = argumento
    else:
        consola.print(f"[red]Argumento inválido.[/red] Usa: cpu | ram | cpu-ram")
        sys.exit(1)


# Consulta el total de memoria RAM instalada, cantidad usada y porcentaje de uso
def obtener_uso_ram():
    memoria = psutil.virtual_memory()
    return {
        "ram_total": memoria.total,
        "ram_usada": memoria.used,
        "ram_porcentaje": memoria.percent
    }


# Recopila metricas de CPU y RAM de todos los procesos del sistema, devuelve los 25 más relevantes
# Realiza 2 pasadas para calcular el uso acumulado entre ambas
def obtener_uso_procesos(limite=25):
    lista_procesos = []
    nucleos_cpu = psutil.cpu_count(logical=True)
    memoria_total = psutil.virtual_memory().total
    cpu_total_cruda = 0

    for proceso in psutil.process_iter(['pid', 'name']):
        try:
            proceso.cpu_percent(interval=None)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    time.sleep(0.1)

    for proceso in psutil.process_iter(['pid', 'name', 'memory_info']):
        try:
            cpu_porcentaje_crudo = proceso.cpu_percent(interval=None)
            cpu_total_cruda += cpu_porcentaje_crudo
            cpu_porcentaje_global = cpu_porcentaje_crudo / nucleos_cpu
            memoria_usada = proceso.memory_info().rss
            memoria_porcentaje = (memoria_usada / memoria_total) * 100

            lista_procesos.append({
                "pid": proceso.pid,
                "nombre": proceso.info['name'],
                "cpu": cpu_porcentaje_global,
                "memoria": memoria_usada,
                "ram_pct": memoria_porcentaje
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    # Se ordenan los procesos según el ordenamiento elegido al inicio
    if modo_orden == "cpu":
        lista_procesos = sorted(lista_procesos, key=lambda p: p["cpu"], reverse=True)
    elif modo_orden == "ram":
        lista_procesos = sorted(lista_procesos, key=lambda p: p["memoria"], reverse=True)
    else:
        lista_procesos = sorted(lista_procesos, key=lambda p: p["cpu"] + p["ram_pct"], reverse=True)

    cpu_sistema_total = min(100.0, cpu_total_cruda / nucleos_cpu)
    return lista_procesos[:limite], cpu_sistema_total


# Recibe un número de bytes y lo convierte a unidades de memoria más grandes según corresponda (B, KB, MB, GB, TB)
def formatear_bytes(valor_bytes):
    for unidad in ['B', 'KB', 'MB', 'GB', 'TB']:
        if valor_bytes < 1024:
            return f"{valor_bytes:.2f} {unidad}"
        valor_bytes /= 1024


# Genera la tabla para mostrar los procesos, coloreando en rojo procesos que hagan uso superior al 10% de CPU o RAM
def construir_tabla():
    procesos, cpu_sistema_total = obtener_uso_procesos()
    info_ram = obtener_uso_ram()

    if modo_orden == "cpu":
        titulo = "TOP 25 PROCESOS (ORDENADOS POR CPU)"
    elif modo_orden == "ram":
        titulo = "TOP 25 PROCESOS (ORDENADOS POR RAM)"
    else:
        titulo = "TOP 25 PROCESOS (ORDENADOS POR CPU+RAM)"

    tabla = Table(title=f"[bold blue]Monitor del Sistema — Modo: {modo_orden.upper()}[/bold blue]")

    tabla.add_column("[bold blue]PID[/bold blue]", justify="right")
    tabla.add_column("[bold blue]Proceso[/bold blue]")
    tabla.add_column("[bold blue]CPU %[/bold blue]", justify="right")
    tabla.add_column("[bold blue]RAM[/bold blue]", justify="right")

    tabla.add_row("", "[bold blue] RESUMEN DEL SISTEMA [/bold blue]", "", "")
    tabla.add_row("", "CPU Total", f"{cpu_sistema_total:.2f} %", "")
    tabla.add_row(
        "",
        "RAM Usada",
        f"{info_ram['ram_porcentaje']} %",
        f"{formatear_bytes(info_ram['ram_usada'])} / {formatear_bytes(info_ram['ram_total'])}"
    )

    tabla.add_row("", "", "", "")
    tabla.add_row("", f"[bold blue] {titulo} [/bold blue]", "", "")

    for proceso in procesos:
        cpu = proceso['cpu']
        ram = proceso['ram_pct']

        alerta = cpu >= 10 or ram >= 10

        color = "red" if alerta else "white"

        tabla.add_row(
            f"[{color}]{proceso['pid']}[/{color}]",
            f"[{color}]{proceso['nombre'] or 'N/A'}[/{color}]",
            f"[{color}]{cpu:.2f}[/{color}]",
            f"[{color}]{formatear_bytes(proceso['memoria'])}[/{color}]"
        )

    return tabla


# Inicia la información en vivo, y refresca la información periodicamente
def ejecutar_monitor():
    try:
        with Live(construir_tabla(), refresh_per_second=1, console=consola) as live:
            while True:
                time.sleep(3)
                live.update(construir_tabla())
    except KeyboardInterrupt:
        consola.print("\n[bold yellow]Monitor detenido por el usuario.[/bold yellow]")



if __name__ == "__main__":
    ejecutar_monitor()
