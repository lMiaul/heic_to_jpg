import os
from pathlib import Path
from PIL import Image
import pillow_heif
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

# Inicializamos la consola de Rich
console = Console()

def limpiar_pantalla():
    # Comando para limpiar la terminal en Windows ('cls') o Mac/Linux ('clear')
    os.system('cls' if os.name == 'nt' else 'clear')

def convertir_heic_a_jpg():
    limpiar_pantalla()
    
    # Panel de Bienvenida
    titulo = "[bold cyan]Convertidor de HEIC a JPG[/bold cyan]\n[green]Interfaz Visual de Terminal[/green]"
    console.print(Panel(titulo, border_style="cyan", expand=False))
    
    # Solicitamos las rutas (en Windows puedes arrastrar la carpeta a la terminal)
    print() # Espacio
    ruta_origen_raw = Prompt.ask("[bold yellow]📁 Arrastra o escribe la carpeta de origen (.heic)[/bold yellow]")
    ruta_destino_raw = Prompt.ask("[bold yellow]💾 Arrastra o escribe la carpeta de destino (.jpg)[/bold yellow]")
    
    # Limpiamos las rutas por si Windows agrega comillas al arrastrar la carpeta
    ruta_origen = ruta_origen_raw.strip(' "\'')
    ruta_destino = ruta_destino_raw.strip(' "\'')
    
    carpeta_origen = Path(ruta_origen)
    carpeta_destino = Path(ruta_destino)
    
    # Validaciones
    if not carpeta_origen.exists() or not carpeta_origen.is_dir():
        console.print("\n[bold red]❌ Error: La carpeta de origen no existe o no es válida.[/bold red]")
        return

    carpeta_destino.mkdir(parents=True, exist_ok=True)
    pillow_heif.register_heif_opener()
    
    # Búsqueda de archivos
    archivos_heic = list(carpeta_origen.glob("*.heic")) + list(carpeta_origen.glob("*.HEIC"))
    
    if not archivos_heic:
        console.print("\n[bold red]⚠️ No se encontraron archivos .heic en la carpeta especificada.[/bold red]")
        return
        
    console.print(f"\n[cyan]Se encontraron {len(archivos_heic)} archivos. Iniciando conversión...[/cyan]\n")
    
    contador_exito = 0
    errores = []

    # Configuramos la barra de progreso
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(style="cyan", complete_style="green"),
        TaskProgressColumn(),
        console=console
    ) as progress:
        
        # Creamos la tarea en la barra de progreso
        tarea_conversion = progress.add_task("[green]Convirtiendo...", total=len(archivos_heic))
        
        for archivo in archivos_heic:
            try:
                imagen = Image.open(archivo)
                imagen = imagen.convert("RGB")
                
                nombre_nuevo = archivo.stem + ".jpg"
                ruta_nuevo_archivo = carpeta_destino / nombre_nuevo
                
                imagen.save(ruta_nuevo_archivo, "JPEG", quality=95)
                contador_exito += 1
                
            except Exception as e:
                # Guardamos el error para no romper visualmente la barra de progreso
                errores.append(f"{archivo.name}: {e}")
                
            finally:
                # Avanzamos la barra de progreso
                progress.advance(tarea_conversion)

    # Resumen final
    print() # Espacio
    if contador_exito == len(archivos_heic):
        console.print(Panel(f"[bold green]¡Proceso completado con éxito![/bold green]\nSe convirtieron {contador_exito} imágenes y se guardaron en:\n[cyan]{carpeta_destino.resolve()}[/cyan]", border_style="green", expand=False))
    else:
        console.print(Panel(f"[bold yellow]Proceso finalizado con advertencias.[/bold yellow]\nSe convirtieron {contador_exito} de {len(archivos_heic)} imágenes.", border_style="yellow", expand=False))
        
        if errores:
            console.print("\n[bold red]Archivos con error:[/bold red]")
            for error in errores:
                console.print(f"[red]- {error}[/red]")

if __name__ == "__main__":
    try:
        convertir_heic_a_jpg()
    except KeyboardInterrupt:
        console.print("\n[bold red]Proceso cancelado por el usuario.[/bold red]")