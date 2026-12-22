# PRISMA
Descubre los colores de la música

## Versión 0.1 para Windows

PRISMA separa canciones en pistas WAV con [Demucs](https://github.com/facebookresearch/demucs). El procesamiento se realiza en la CPU de tu equipo. Esta primera versión todavía muestra el nombre provisional **Pistas** en la ventana y en los informes.

### Primer uso

1. Instala Python 3.12 o 3.11 de 64 bits con pip y Tcl/Tk.
2. En GitHub, elige **Code → Download ZIP** y extrae el contenido en una carpeta con permisos de escritura.
3. Abre **INICIAR.bat** y deja la consola abierta. El primer inicio instala las dependencias en un entorno local.
4. Selecciona un MP3, WAV o FLAC y pulsa **Separar pistas**. La prueba rápida procesa los primeros 30 segundos. Desmarca la casilla para procesar la canción entera.

| Modelo | Pistas | Descarga |
| --- | --- | ---: |
| htdemucs_6s | Voz, batería, bajo, guitarra, piano y otros | 55 MB |
| htdemucs | Voz, batería, bajo y otros | 84 MB |

Cada modelo se descarga al usarlo por primera vez. Reserva unos 3 GB para la instalación y las primeras pruebas. Los resultados se guardan en una carpeta nueva con un informe y archivos WAV estéreo de 24 bits a 44,1 kHz.

Consulta [LEEME.txt](LEEME.txt) para resolver problemas de instalación e importar las pistas en Ableton.
