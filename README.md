# AFMDmn — Diagrama AFM ternario (A–F–M)

Programa con interfaz gráfica en español para el
**diagrama AFM ternario** (A = Na₂O+K₂O, F = Fe total como FeO,
M = MgO) de las series **tholeiítica y calcocalcálina**, con la curva
límite de **Kuno (1968) / Irvine & Baragar (1971)** y etiquetas de
campo/serie del diagrama clásico. Librería ternaria: `mpltern`.

<p align="center">
  <img src="img/vista_previa_gui.png" width="49%" alt="Vista previa de la interfaz">
  <img src="img/vista_previa_mejoras.png" width="49%" alt="Vista previa con etiquetas de serie">
</p>

## ¿Qué hace?

- **Diagrama AFM ternario** con vértices F (arriba), A (izquierda) y
  M (derecha); A = Na₂O+K₂O, F = Fe total como FeO (recalculado a
  partir de Fe₂O₃T), M = MgO.
- **Curva límite tholeiítica/calcocalcálina** (Tabla 3 de *Boundary
  lines within petrologic diagrams…*, Kuno 1968 / Irvine & Baragar
  1971), conmutables desde *Opciones*.
- **Etiquetas de serie y campo** del diagrama clásico: *Tholei.*,
  *Calc-alk.*, *Ferrob.*, *Basalt*, *Basand.*, *Andes.*, *Dacit.*,
  *Rhyol.*.
- **Datos por grupo**: cada grupo se dibuja con su propio color y
  marcador, y va a la leyenda.
- **Base de datos editable** en la propia ventana (tabla tipo hoja de
  cálculo), con **deshacer/rehacer**, **agregar fila/columna** y
  **agrupar/desagrupar**.
- **Diálogo de Estilo**: el grupo *Líneas* dirige la curva límite y el
  grupo *Marcadores* dirige los puntos de datos (marcador, color,
  tamaño), con opción automática por grupo.
- **Exportar figura (PNG)** para el artículo o la práctica.
- Formatos de archivo: `.xlsx`, `.xls`, `.csv`, `.txt`, `.tsv`, `.dat`,
  `.tab` y `.json`.

## Instalación

### Opción A — Ejecutable (sin instalar nada)

- **Windows 10/11 (x64):** descarga `AFMDmn.exe` (artifacts de
  [Actions](../../actions/workflows/build.yml) o releases) y ejecútalo
  con doble clic.
- **Linux (x64):** descarga `AFMDmn`, dale permisos y ejecútalo:

  ```bash
  chmod +x AFMDmn
  ./AFMDmn
  ```

El ejecutable trae embebida la base de datos de ejemplo
(`data/muestras_mayores.xlsx`), así que arranca ya graficando.

### Opción B — Desde el código fuente

Requiere Python 3.10+ (Anaconda/Miniconda o del sistema):

```bash
pip install -r requirements.txt
python afm_gui.py
```


## Compilar tu propio ejecutable

| Plataforma | Cómo |
|---|---|
| **Windows** | Doble clic en `build_exe.bat` (necesita Python en el PATH). Resultado: `dist\AFMDmn.exe` |
| **Linux/macOS** | `./build_exe.sh` (o `python -m PyInstaller AFMDmn.spec --noconfirm`). Resultado: `dist/AFMDmn` |
| **GitHub Actions** | Actions → *Build* → *Run workflow* (o sube un tag `v*`): compila en runners de **Windows y Linux** a la vez y deja los dos binarios como artifacts descargables |

Los tres usan el mismo `AFMDmn.spec` (PyInstaller *onefile*, sin consola,
datos de ejemplo embebidos).


## Formato de los datos

La primera hoja/tabla debe tener:

- Una columna **`Grupo`** (o `Muestra`/`Sample`/`Id`/`Nombre`/`Rock`)
  para identificar las muestras y agruparlas.
- Columnas de óxidos en **wt %**: `SiO2`, `Al2O3`, `Fe2O3T`, `CaO`,
  `MgO`, `Na2O`, `K2O`, `TiO2`, `MnO`, `P2O5` y `LOI` (acepta mayúsculas
  y minúsculas indistintamente).
- **Mínimo indispensable:** `Fe2O3T` (Fe total como FeO), `Na2O`,
  `K2O` y `MgO` (para calcular los vértices A, F y M del ternario).

Ejemplo (incluido en `data/muestras_mayores.xlsx`):

| Grupo | SiO2 | Al2O3 | Fe2O3T | CaO | MgO | Na2O | K2O |
|---|---|---|---|---|---|---|---|
| Grupo I | 49.9 | 13.05 | 16.5 | 6.98 | 4.29 | 3.68 | 0.9 |
| Grupo III | 47.6 | 14.3 | 14.75 | 8.9 | 7.15 | 2.36 | 0.95 |

## Tutorial

Guía completa paso a paso en [TUTORIAL.md](TUTORIAL.md): carga de
datos, edición de la tabla, menús, atajos de teclado, diálogo de
estilo, referencias del diagrama y exportación.

## Referencias

- Kuno, H. (1968). *Origin of prismatic feldspars… / Boundary lines*.
- Irvine, T.N. & Baragar, W.R.A. (1971). *A guide to the chemical
  classification of the common volcanic rocks.* Canadian Journal of
  Earth Sciences.
- *Boundary lines within petrologic diagrams which use oxides of major
  and minor elements* (Tabla 3 — curva límite del AFM).
- Rollinson, H.R. *Using Geochemical Data* (diagramas AFM/Harker).

## Origen y contacto

El script original del diagrama (`Diagrama AFM.py`) fue escrito por el autor
durante sus clases de **Yacimientos Minerales** (Universidad de Sonora),
donde se usaba para el manejo de datos geoquímicos en las prácticas.
La versión con interfaz gráfica amplía ese script original.

**Contacto (profesor):**
Juan Manuel Hernández Cazares — juan.hernandez@unison.mx

## Licencia

[MIT](LICENSE) — Copyright (c) 2026 Juan M. Hernández C.

