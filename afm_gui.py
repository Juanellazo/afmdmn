# -*- coding: utf-8 -*-
"""
AFM Diagram GUI — Diagrama AFM ternario (A = Na2O+K2O, F = Fe total como
FeO, M = MgO) con interfaz gráfica.

Basado en: Diagrama AFM.py (JMHC_, abr 2025) + curva límite de la Tabla 3
de "Boundary lines within petrologic diagrams..." (Kuno 1968; Irvine &
Baragar 1971).
Diseño UI: misma plantilla que spider_gui.py / tas_gui.py (repo arachnotron).

Estructura:
- Barra de menú gris: Archivo | Edicion | Opciones | Ayuda
- Panel izquierdo "Base de Datos": tabla EDITABLE
- Panel derecho "Visualización de datos": canvas matplotlib ternario
- Opciones > Curva límite: activar/desactivar la curva de límite

Uso:
  conda activate docto_env
  python afm_gui.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import mpltern
from scipy.interpolate import make_interp_spline
import matplotlib
matplotlib.use("QtAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QSplitter, QLabel, QToolBar, QTableWidget, QTableWidgetItem,
    QHeaderView, QFileDialog, QMessageBox, QAbstractItemView, QSizePolicy,
    QInputDialog, QDialog, QComboBox, QDoubleSpinBox, QSpinBox, QFormLayout,
    QGroupBox, QDialogButtonBox,
)

# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------
APP_NAME = "AFMDmn"

# Directorio de la aplicación: carpeta del .exe (congelado) o del script (fuente)
if getattr(sys, "frozen", False):  # PyInstaller
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parent

NOMBRE_DATOS = "muestras_mayores.xlsx"


def datos_iniciales():
    """Datos de ejemplo: data/ junto al programa, la carpeta padre (scripts/)
    o embebidos dentro del .exe."""
    rutas = [
        APP_DIR / "data" / NOMBRE_DATOS,
        APP_DIR.parent / NOMBRE_DATOS,  # .../scripts/muestras_mayores.xlsx
    ]
    meipass = getattr(sys, "_MEIPASS", None)  # carpeta temporal de PyInstaller
    if meipass:
        rutas += [
            Path(meipass) / "data" / NOMBRE_DATOS,
            Path(meipass).parent / NOMBRE_DATOS,
        ]
    return next((r for r in rutas if r.exists()), None)


GRUPO_COL = "Grupo"


def _grupos(data_base):
    """(serie de grupos, grupos en orden de primera aparición)."""
    if GRUPO_COL in data_base.columns:
        grupo_ser = data_base[GRUPO_COL].astype(str)
    else:
        grupo_ser = pd.Series(data_base.index.astype(str),
                              index=data_base.index)
    return grupo_ser, list(dict.fromkeys(grupo_ser))

OXIDOS = ['SiO2', 'Al2O3', 'Fe2O3T', 'CaO', 'MgO', 'Na2O', 'K2O',
          'TiO2', 'MnO', 'P2O5']
COLUMNAS_REQUERIDAS = OXIDOS + ['LOI']

OPCIONES_MENU = [
    ("limite", "Curva límite (Kuno 1968 / Irvine & Baragar)"),
]

# Recálculo de Fe2O3T a FeO (peso de FeO / peso de Fe2O3)
FACTOR_FEOT = 0.899811011

# ---------------------------------------------------------------------------
# Curva límite del AFM — coordenadas (A, F, M) en wt% de la Tabla 3 de
# "Boundary lines within petrologic diagrams..." (Kuno 1968; Irvine &
# Baragar 1971). Vértices del ternario: F arriba, A a la izquierda, M a la
# derecha; el orden de llamada a plot/scatter es (F, A, M).
# ---------------------------------------------------------------------------
LINEA_AFM_A = [11, 14, 18, 28, 40, 70]   # A = Na2O + K2O
LINEA_AFM_F = [39, 50, 56, 52, 45, 26]   # F = Fe total como FeO
LINEA_AFM_M = [50, 36, 26, 20, 15, 4]    # M = MgO

_t = np.linspace(0, 1, len(LINEA_AFM_A))
_t_smooth = np.linspace(0, 1, 100)
_A_smooth = make_interp_spline(_t, LINEA_AFM_A, k=2)(_t_smooth)
_F_smooth = make_interp_spline(_t, LINEA_AFM_F, k=2)(_t_smooth)
_M_smooth = make_interp_spline(_t, LINEA_AFM_M, k=2)(_t_smooth)

# ---------------------------------------------------------------------------
# Etiquetas de serie y campos del diagrama AFM (referencia: diagrama clásico
# de serie tholeiítica vs calcalcáina, como el de Alex Strekeisen / Wikimedia
# Commons). Coordenadas (F, A, M) en % ternario, abreviadas para no ocupar
# mucho espacio. rotation: grados de inclinación del texto.
# ---------------------------------------------------------------------------
"""
ETIQUETAS_AFM = [
    # (F, A, M, texto, rotation, fontsize, color, weight)
    (28, 12, 60, "Tholeíitica",   25, 8.5, "black", "bold"),  # campo sup-izq
    (58, 18, 24, "Calc-alk.", 20, 8.5, "black", "bold"),  # campo inf-centro
    (63, 10, 27, "FB",    0, 7,   "black", "normal"),# curva tholeiítica
    (48, 30, 22, "Bs",     0, 7,   "black", "normal"),# curva tholeiítica
    (44, 55,  1, "BA.",   25, 7,   "black", "normal"),# curva calc-alkalina
    (37, 47, 16, "And.",    25, 7,   "black", "normal"),
    (30, 40, 30, "Dr.",    25, 7,   "black", "normal"),
    (25, 30, 45, "Rhy.",    25, 7,   "black", "normal"),
]
"""
COLGRES = [
    'salmon', 'teal', 'purple', 'black', 'orange', 'deepskyblue',
    'limegreen', 'magenta', 'brown', 'gray'
]
MARCADORES = ['X', 'P', 'D', 'p', 's', '^', 'v', '<', '>', 'h']

ESTILO_DEF = {
    'line_style': '--',
    'line_color': 'black',
    'line_width': 1.4,
    'marker': 'auto',
    'marker_color': 'auto',
    'marker_size': 6,
}


# ---------------------------------------------------------------------------
# Lectura de archivos (xlsx, xls, csv, txt/tsv, json)
# ---------------------------------------------------------------------------
def leer_archivo(path):
    path = Path(path)
    ext = path.suffix.lower()

    if ext in (".xlsx", ".xls"):
        df = pd.read_excel(path)
    elif ext in (".csv",):
        df = pd.read_csv(path)
    elif ext in (".txt", ".tsv", ".dat", ".tab"):
        contenido = path.read_text(encoding="utf-8", errors="replace")
        sep = "\t" if "\t" in contenido else ("," if "," in contenido else r"\s+")
        df = pd.read_csv(path, sep=sep, engine="python")
    elif ext in (".json",):
        df = pd.read_json(path)
    else:
        raise ValueError(f"Extensión no soportada: {ext}")

    df.columns = [str(c).strip() for c in df.columns]
    lower = {c.lower(): c for c in df.columns}

    grupo_col = lower.get(GRUPO_COL.lower())

    muestra_col = None
    for nombre in ("muestra", "sample", "id", "nombre", "rock"):
        if nombre in lower and lower[nombre] != grupo_col:
            muestra_col = lower[nombre]
            break

    if grupo_col is None:
        first = df.columns[0]
        df = df.rename(columns={first: GRUPO_COL})
        grupo_col = GRUPO_COL
        if muestra_col == first:
            muestra_col = None

    if muestra_col is not None:
        df = df.set_index(muestra_col)
        df.index.name = muestra_col
    else:
        df = df.set_index(grupo_col)
        df.index.name = GRUPO_COL

    return df


# ---------------------------------------------------------------------------
# Lógica del diagrama
# ---------------------------------------------------------------------------
def _configurar_afm(ax):
    """Ticks, rotaciones y etiquetas de vértice del ternario AFM."""
    ticks = [0.2, 0.4, 0.6, 0.8]
    labels = [" ", " ", " ", " "]
    ax.taxis.set_ticks(ticks, labels=labels)
    ax.laxis.set_ticks(ticks, labels=labels)
    ax.raxis.set_ticks(ticks, labels=labels)
    ax.taxis.set_ticks_position('both')
    ax.laxis.set_ticks_position('both')
    ax.raxis.set_ticks_position('both')
    ax.tick_params(labelrotation='horizontal')
    ax.taxis.set_label_rotation_mode('horizontal')
    ax.laxis.set_label_rotation_mode('horizontal')
    ax.raxis.set_label_rotation_mode('horizontal')
    ax.tick_params(direction='in')
    ax.grid(color="gray", linestyle="--", linewidth=0.5, alpha=0.6)
    ax.set_tlabel("F", fontsize=15)
    ax.set_llabel("A", fontsize=15)
    ax.set_rlabel("M", fontsize=15)


def plot_afm(ax, data_base, lineas=None, estilo=None):
    ax.cla()
    estilo = {**ESTILO_DEF, **(estilo or {})}
    lineas = lineas or {clave: True for clave, _ in OPCIONES_MENU}
    _configurar_afm(ax)

    if data_base is None or data_base.empty:
        ax.text(0.5, 0.5, "Sin datos para graficar",
                ha="center", va="center", transform=ax.transAxes)
        return

    lower = {str(c).lower(): c for c in data_base.columns}
    req = [c.lower() for c in COLUMNAS_REQUERIDAS]
    faltan = [c for c in req if c not in lower]
    if faltan:
        _configurar_afm(ax)
        ax.text(0.5, 0.5,
                "Sin columnas requeridas para el AFM\n(SiO2, Al2O3, Fe2O3T, "
                "CaO, MgO, Na2O, K2O, TiO2, MnO, P2O5, LOI)",
                ha="center", va="center", transform=ax.transAxes)
        return

    # -- Normalización a base anhidra ---------------------------------------
    dfx = data_base[[lower[c] for c in req]].apply(
        pd.to_numeric, errors="coerce")
    dfx.columns = req
    suma = dfx.sum(axis=1, skipna=True)
    factor = 100.0 / (suma - dfx["loi"]).replace(0, np.nan)
    n = dfx.mul(factor, axis=0)

    # -- FeO total e índices A-F-M -------------------------------------------
    feot = n["fe2o3t"] * FACTOR_FEOT
    indice_f = n["mgo"] + n["na2o"] + n["k2o"] + feot
    A = (n["na2o"] + n["k2o"]) / indice_f * 100.0
    F = feot / indice_f * 100.0
    M = n["mgo"] / indice_f * 100.0

    # -- Grupos (un scatter por grupo, orden de primera aparición) ------------
    grupo_ser, grupos = _grupos(data_base)
    for idx, grupo in enumerate(grupos):
        mask = (grupo_ser == grupo).to_numpy()
        color = (estilo['marker_color'] if estilo['marker_color'] != 'auto'
                 else COLGRES[idx % len(COLGRES)])
        marcador = (estilo['marker'] if estilo['marker'] != 'auto'
                    else MARCADORES[idx % len(MARCADORES)])
        if marcador == 'none':
            marcador = None
        # Coordenadas ternarias: 1º -> vértice superior (F), 2º -> izq (A),
        # 3º -> der (M).
        ax.scatter(F[mask], A[mask], M[mask],
                   marker=marcador, color=color, facecolors=color,
                   edgecolors=color, s=estilo['marker_size'],
                   linewidths=1.0, label=grupo, zorder=10)

    # -- Curva límite ---------------------------------------------------------
    if lineas.get("limite", True):
        color_serie = (estilo['line_color'] if estilo['line_color'] != 'auto'
                       else 'black')
        ax.plot(_F_smooth, _A_smooth, _M_smooth,
                linestyle=estilo['line_style'], color=color_serie,
                linewidth=estilo['line_width'], label='_nolegend_',
                zorder=2)

    # -- Etiquetas de serie y campos (tholeiítica / calcalcáina) -------------
   #for f, a, m, texto, rot, fs, color, weight in ETIQUETAS_AFM:
       #ax.text(f, a, m, s=texto, rotation=rot, fontsize=fs,
               #color=color, fontweight=weight, ha='center', va='center',
               #zorder=11)


    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(handles, labels, loc="best", title="Grupos",
                  title_fontsize=12, fontsize=12)


# ---------------------------------------------------------------------------
# Subventana de estilo (líneas y marcadores)
# ---------------------------------------------------------------------------
class EstiloDialog(QDialog):
    ESTILOS_LINEA = [
        ("Sólida", "-"), ("Discontinua", "--"),
        ("Punteada", ":"), ("Trait punto", "-.")
    ]
    ESTILOS_MARCADOR = [
        ("Automático (por grupo)", "auto"), ("Ninguno", "none"),
        ("Equis (X)", "X"), ("Triángulo inv. (P)", "P"),
        ("Rombo (D)", "D"), ("Rombo min. (p)", "p"),
        ("Cuadrado (s)", "s"), ("Círculo (o)", "o"),
        ("Triángulo (^)", "^"), ("Triángulo inv. (v)", "v"),
        ("Cruz (+)", "+"), ("Asterisco (*)", "*"),
        ("Hexágono (h)", "h"), ("Pentágono (Y)", "Y"),
        ("Estrella (8)", "8")
    ]
    COLORES = [
        ("Automático (por grupo)", "auto"), ("Negro", "black"),
        ("Salmón", "salmon"), ("Verde azulado", "teal"),
        ("Morado", "purple"), ("Naranja", "orange"),
        ("Azul cielo", "deepskyblue"), ("Verde limón", "limegreen"),
        ("Magenta", "magenta"), ("Café", "brown"), ("Gris", "gray"),
        ("Rojo", "red"), ("Azul", "blue"), ("Verde", "green"),
        ("Dorado", "gold")
    ]

    def __init__(self, parent, estilo=None):
        super().__init__(parent)
        estilo = {**ESTILO_DEF, **(estilo or {})}
        self.setWindowTitle("Estilo de líneas y marcadores")
        self.setMinimumWidth(400)
        lay = QVBoxLayout(self)

        gb_lineas = QGroupBox("Líneas (curva límite)")
        f1 = QFormLayout(gb_lineas)
        self.cb_line_style = QComboBox()
        for nombre, _ in self.ESTILOS_LINEA:
            self.cb_line_style.addItem(nombre)
        self.cb_line_color = QComboBox()
        for nombre, _ in self.COLORES:
            self.cb_line_color.addItem(nombre)
        self.sp_width = QDoubleSpinBox()
        self.sp_width.setRange(0.1, 8.0)
        self.sp_width.setSingleStep(0.1)
        self.sp_width.setDecimals(1)
        self.sp_width.setValue(estilo['line_width'])
        f1.addRow("Estilo:", self.cb_line_style)
        f1.addRow("Color:", self.cb_line_color)
        f1.addRow("Grosor:", self.sp_width)
        lay.addWidget(gb_lineas)

        gb_marc = QGroupBox("Marcadores (puntos de datos)")
        f2 = QFormLayout(gb_marc)
        self.cb_marker = QComboBox()
        for nombre, _ in self.ESTILOS_MARCADOR:
            self.cb_marker.addItem(nombre)
        self.cb_marker_color = QComboBox()
        for nombre, _ in self.COLORES:
            self.cb_marker_color.addItem(nombre)
        self.sp_msize = QSpinBox()
        self.sp_msize.setRange(2, 24)
        self.sp_msize.setValue(estilo['marker_size'])
        f2.addRow("Estilo:", self.cb_marker)
        f2.addRow("Color:", self.cb_marker_color)
        f2.addRow("Tamaño:", self.sp_msize)
        lay.addWidget(gb_marc)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.button(QDialogButtonBox.Ok).setText("Aplicar")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)

        self.cb_line_style.setCurrentIndex(
            self._indice(self.ESTILOS_LINEA, estilo['line_style'])
        )
        self.cb_line_color.setCurrentIndex(
            self._indice(self.COLORES, estilo['line_color'])
        )
        self.cb_marker.setCurrentIndex(
            self._indice(self.ESTILOS_MARCADOR, estilo['marker'])
        )
        self.cb_marker_color.setCurrentIndex(
            self._indice(self.COLORES, estilo['marker_color'])
        )

    @staticmethod
    def _indice(lista, valor):
        for i, (_, v) in enumerate(lista):
            if v == valor:
                return i
        return 0

    def valores(self):
        return {
            'line_style': self.ESTILOS_LINEA[self.cb_line_style.currentIndex()][1],
            'line_color': self.COLORES[self.cb_line_color.currentIndex()][1],
            'line_width': self.sp_width.value(),
            'marker': self.ESTILOS_MARCADOR[self.cb_marker.currentIndex()][1],
            'marker_color': self.COLORES[self.cb_marker_color.currentIndex()][1],
            'marker_size': self.sp_msize.value(),
        }


# ---------------------------------------------------------------------------
# Ventana principal
# ---------------------------------------------------------------------------
class MainWindow(QMainWindow):
    MAX_UNDO = 50

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1200, 680)
        self.data_base = None
        self.archivo_path = None
        self.lineas = {clave: True for clave, _ in OPCIONES_MENU}
        self.estilo = dict(ESTILO_DEF)
        self._cargando = False
        self._undo_stack = []
        self._redo_stack = []
        self._pre_agrupar = None
        self._build_menu()
        self._build_toolbar()
        self._build_central()
        self._apply_styles()

        inicial = datos_iniciales()
        if inicial is not None:
            self.cargar_archivo(inicial)
        else:
            self.nueva_base()

    def _build_menu(self):
        mb = self.menuBar()

        m_archivo = mb.addMenu("Archivo")
        act_nuevo = QAction("Nueva base de datos (vacía)", self)
        act_nuevo.setShortcut("Ctrl+N")
        act_nuevo.triggered.connect(self.nueva_base)

        act_abrir = QAction("Abrir datos...", self)
        act_abrir.setShortcut("Ctrl+O")
        act_abrir.triggered.connect(self.abrir_archivo)

        act_guardar = QAction("Guardar tabla como...", self)
        act_guardar.setShortcut("Ctrl+S")
        act_guardar.triggered.connect(self.guardar_tabla)

        act_recalcular = QAction("Recalcular diagrama", self)
        act_recalcular.setShortcut("Ctrl+R")
        act_recalcular.triggered.connect(self.recalcular)

        act_salir = QAction("Salir", self)
        act_salir.setShortcut("Ctrl+Q")
        act_salir.triggered.connect(self.close)

        m_archivo.addActions([act_nuevo, act_abrir, act_guardar])
        m_archivo.addSeparator()
        m_archivo.addAction(act_recalcular)
        m_archivo.addSeparator()
        m_archivo.addAction(act_salir)

        m_edicion = mb.addMenu("Edicion")
        act_deshacer = QAction("Deshacer", self)
        act_deshacer.setShortcut("Ctrl+Z")
        act_deshacer.triggered.connect(self.deshacer)

        act_rehacer = QAction("Rehacer", self)
        act_rehacer.setShortcut("Ctrl+Y")
        act_rehacer.triggered.connect(self.rehacer)

        m_edicion.addActions([act_deshacer, act_rehacer])
        m_edicion.addSeparator()

        act_agrupar = QAction("Agrupar datos", self)
        act_agrupar.triggered.connect(self.agrupar_datos)

        act_desagrupar = QAction("Desagrupar", self)
        act_desagrupar.triggered.connect(self.desagrupar)

        m_edicion.addActions([act_agrupar, act_desagrupar])
        m_edicion.addSeparator()

        act_fila = QAction("Agregar fila", self)
        act_fila.triggered.connect(self.agregar_fila)

        act_col = QAction("Agregar columna", self)
        act_col.triggered.connect(self.agregar_columna)

        m_edicion.addActions([act_fila, act_col])
        m_edicion.addSeparator()

        act_estilo = QAction("Estilo...", self)
        act_estilo.setShortcut("Ctrl+E")
        act_estilo.triggered.connect(self.abrir_estilo)
        m_edicion.addAction(act_estilo)

        m_opciones = mb.addMenu("Opciones")
        self._act_lineas = {}
        for clave, etiqueta_menu in OPCIONES_MENU:
            act = QAction(etiqueta_menu, self)
            act.setCheckable(True)
            act.setChecked(self.lineas[clave])
            act.triggered.connect(
                lambda checked, c=clave: self._cambiar_linea(c, checked)
            )
            m_opciones.addAction(act)

        m_opciones.addSeparator()
        act_export = QAction("Exportar figura (PNG)...", self)
        act_export.triggered.connect(self.export_png)
        m_opciones.addAction(act_export)

        m_ayuda = mb.addMenu("Ayuda")
        act_acerca = QAction("Acerca de...", self)
        act_acerca.triggered.connect(self.acerca_de)
        m_ayuda.addAction(act_acerca)

    def _build_toolbar(self):
        tb = QToolBar("Herramientas")
        tb.setMovable(False)
        self.addToolBar(tb)
        self.lbl_archivo = QLabel("  sin archivo  ")
        tb.addWidget(self.lbl_archivo)

    def _build_central(self):
        splitter = QSplitter(Qt.Horizontal)

        left = QWidget()
        lv = QVBoxLayout(left)
        lv.setContentsMargins(6, 6, 6, 6)
        lbl_db = QLabel("Base de Datos")
        lbl_db.setAlignment(Qt.AlignCenter)
        lbl_db.setObjectName("PanelTitle")
        lv.addWidget(lbl_db)

        self.tabla = QTableWidget()
        self.tabla.setEditTriggers(
            QAbstractItemView.DoubleClicked |
            QAbstractItemView.EditKeyPressed |
            QAbstractItemView.SelectedClicked
        )
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectItems)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.itemChanged.connect(self._on_celda_editada)
        lv.addWidget(self.tabla)
        splitter.addWidget(left)

        right = QWidget()
        right.setObjectName("VizPanel")
        rv = QVBoxLayout(right)
        rv.setContentsMargins(6, 6, 6, 6)
        lbl_viz = QLabel("Visualización de datos")
        lbl_viz.setAlignment(Qt.AlignCenter)
        lbl_viz.setObjectName("PanelTitle")
        rv.addWidget(lbl_viz)

        # Figure() directo, NO plt.subplots(): pyplot registra la figura en su
        # Gcf y el manager Qt crea un canvas huérfano titulado "Figure 1"
        # que Spyder muestra como ventana extra.
        self.fig = Figure(figsize=(7.5, 6.5), constrained_layout=True)
        self.ax = self.fig.add_subplot(111, projection="ternary")
        self.fig.patch.set_facecolor("#ffffff")
        self.canvas = FigureCanvas(self.fig)
        self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        rv.addWidget(self.canvas, stretch=1)
        splitter.addWidget(right)

        splitter.setSizes([460, 740])
        self.setCentralWidget(splitter)

    def _apply_styles(self):
        self.setStyleSheet("""
            QMainWindow { background: #1e1e24; color: #e2e8f0; }
            QMenuBar { background: #16161a; color: #e2e8f0; }
            QMenuBar::item:selected { background: #2d2d39; }
            QMenu { background: #25252d; color: #e2e8f0; border: 1px solid #383846; }
            QMenu::item:selected { background: #3b82f6; color: #ffffff; }
            QToolBar { background: #25252d; border-bottom: 1px solid #32323e; padding: 3px; }
            QLabel { color: #e2e8f0; }
            QLabel#PanelTitle { font-weight: bold; font-size: 13px; padding: 4px; color: #f8fafc; }
            QWidget#VizPanel { background: #16161a; border: 1px solid #2d2d39; }
            QTableWidget {
                background: #25252d;
                color: #e2e8f0;
                gridline-color: #32323e;
                border: 1px solid #32323e;
            }
            QHeaderView::section {
                background: #1b1b20;
                color: #94a3b8;
                padding: 4px;
                border: 1px solid #32323e;
            }
        """)

    # -- Carga y guardado ----------------------------------------------------
    def abrir_archivo(self):
        start = str(self.archivo_path.parent) if self.archivo_path else str(APP_DIR)
        path, _ = QFileDialog.getOpenFileName(
            self, "Abrir datos", start,
            "Datos (*.xlsx *.xls *.csv *.txt *.tsv *.json);;Todos (*)"
        )
        if path:
            self.cargar_archivo(Path(path))

    def _nuevo_documento(self):
        self._undo_stack.clear()
        self._redo_stack.clear()
        self._pre_agrupar = None

    def cargar_archivo(self, path):
        path = Path(path)
        try:
            df = leer_archivo(path)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo leer el archivo:\n{e}")
            return
        self.data_base = df
        self.archivo_path = path
        self.lbl_archivo.setText(f"  {path.name}  ")
        self._nuevo_documento()
        self._llenar_tabla()
        self.recalcular()

    def nueva_base(self):
        idx = pd.Index(["Grupo I"], name=GRUPO_COL)
        df = pd.DataFrame(index=idx, columns=OXIDOS + ["LOI"])
        df.iloc[0] = ""
        self.data_base = df
        self.archivo_path = None
        self.lbl_archivo.setText("  (nueva, sin guardar)  ")
        self._nuevo_documento()
        self._llenar_tabla()
        self.recalcular()

    def guardar_tabla(self):
        df = self._tabla_a_dataframe()
        if df is None:
            return
        start = str(self.archivo_path.parent) if self.archivo_path else str(APP_DIR)
        path, _ = QFileDialog.getSaveFileName(
            self, "Guardar base de datos", start,
            "Excel (*.xlsx);;CSV (*.csv);;JSON (*.json);;Texto (*.txt)"
        )
        if not path:
            return
        path = Path(path)
        ext = path.suffix.lower()
        try:
            if ext == ".xlsx":
                df.to_excel(path)
            elif ext == ".csv":
                df.to_csv(path, index=True)
            elif ext == ".json":
                df.reset_index().to_json(
                    path, orient="records", indent=2, force_ascii=False
                )
            else:
                df.to_csv(path, sep="\t", index=True)
            self.archivo_path = path
            self.lbl_archivo.setText(f"  {path.name}  ")
            QMessageBox.information(self, "Guardar", f"Base de datos guardada en:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo guardar:\n{e}")

    # -- Tabla <-> DataFrame -------------------------------------------------
    @staticmethod
    def _texto_celda(val):
        if val is None:
            return ""
        if isinstance(val, (int, float, np.floating)) and not isinstance(val, bool):
            if pd.isna(val):
                return ""
            return f"{val:g}"
        s = str(val)
        if s.strip().lower() in ("nan", "nat", "none"):
            return ""
        return s

    def _columnas_tabla(self):
        df = self.data_base
        idx_name = df.index.name
        tiene_muestra = idx_name != GRUPO_COL
        if tiene_muestra:
            data_cols = [c for c in df.columns if str(c) != GRUPO_COL]
            return tiene_muestra, data_cols
        return False, list(df.columns)

    def _llenar_tabla(self):
        if self.data_base is None:
            return
        df = self.data_base
        self._cargando = True
        try:
            self.tabla.clearContents()
            tiene_muestra, data_cols = self._columnas_tabla()
            idx_name = df.index.name
            headers = (
                [GRUPO_COL]
                + ([str(idx_name)] if tiene_muestra else [])
                + [str(c) for c in data_cols]
            )
            self.tabla.setColumnCount(len(headers))
            self.tabla.setHorizontalHeaderLabels(headers)
            self.tabla.setRowCount(len(df))

            fuente_negrita = QFont()
            fuente_negrita.setBold(True)

            for r in range(len(df)):
                fila_vals = df.iloc[r]
                if tiene_muestra:
                    grupo_val = (
                        fila_vals[GRUPO_COL]
                        if GRUPO_COL in df.columns
                        else df.index[r]
                    )
                    valores = [grupo_val, df.index[r]] + [fila_vals[c] for c in data_cols]
                else:
                    valores = [df.index[r]] + [fila_vals[c] for c in data_cols]

                for ci, val in enumerate(valores):
                    it = QTableWidgetItem(self._texto_celda(val))
                    if ci == 0:
                        it.setFont(fuente_negrita)
                    else:
                        it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                    self.tabla.setItem(r, ci, it)

            self.tabla.horizontalHeader().setSectionResizeMode(
                QHeaderView.ResizeToContents
            )
        finally:
            self._cargando = False

    def _tabla_a_dataframe(self):
        if self.tabla.rowCount() == 0:
            return None
        headers = [
            self.tabla.horizontalHeaderItem(c).text()
            for c in range(self.tabla.columnCount())
        ]
        filas, grupo_vals = [], []
        for r in range(self.tabla.rowCount()):
            fila = []
            for c in range(self.tabla.columnCount()):
                it = self.tabla.item(r, c)
                fila.append(it.text().strip() if it is not None else "")
            filas.append(fila)
            grupo_vals.append(fila[0])

        tiene_muestra = len(headers) > 1 and headers[1].lower() in (
            "muestra", "sample", "id", "nombre", "rock"
        )
        if tiene_muestra:
            muestra_vals = [f[1] for f in filas]
            cols = headers[2:]
            data_rows = [f[2:] for f in filas]
            df = pd.DataFrame(data_rows, columns=cols, index=muestra_vals)
            df.index.name = headers[1]
            if GRUPO_COL not in df.columns:
                df.insert(0, GRUPO_COL, grupo_vals)
        else:
            cols = headers[1:]
            data_rows = [f[1:] for f in filas]
            df = pd.DataFrame(data_rows, columns=cols, index=grupo_vals)
            df.index.name = GRUPO_COL

        for col in df.columns:
            num = pd.to_numeric(df[col], errors="coerce")
            if num.notna().sum() > 0:
                df[col] = num
        return df

    def _on_celda_editada(self, item):
        if self._cargando:
            return
        self._push_undo()
        df = self._tabla_a_dataframe()
        if df is not None:
            self.data_base = df
            self.recalcular()

    # -- Deshacer / Rehacer ------------------------------------------------
    def _push_undo(self):
        if self.data_base is None:
            return
        self._undo_stack.append(self.data_base.copy(deep=True))
        if len(self._undo_stack) > self.MAX_UNDO:
            self._undo_stack.pop(0)
        self._redo_stack.clear()

    def _restore(self, df):
        self.data_base = df
        self._llenar_tabla()
        self.recalcular()

    def deshacer(self):
        if not self._undo_stack:
            return
        self._redo_stack.append(self.data_base.copy(deep=True))
        self._restore(self._undo_stack.pop())

    def rehacer(self):
        if not self._redo_stack:
            return
        self._undo_stack.append(self.data_base.copy(deep=True))
        self._restore(self._redo_stack.pop())

    # -- Agrupar / Desagrupar ----------------------------------------------
    def agrupar_datos(self):
        if self.data_base is None:
            return
        df = self.data_base
        if GRUPO_COL in df.columns:
            grupo = df[GRUPO_COL].astype(str)
        else:
            grupo = pd.Series(df.index.astype(str), index=df.index)
        self._push_undo()
        if self._pre_agrupar is None:
            self._pre_agrupar = df.copy()
        apar = {g: i for i, g in enumerate(dict.fromkeys(grupo))}
        claves = grupo.map(apar).to_numpy()
        orden = np.argsort(claves, kind="stable")
        self.data_base = df.iloc[orden].copy()
        self._llenar_tabla()
        self.recalcular()

    def desagrupar(self):
        if self._pre_agrupar is None:
            QMessageBox.information(
                self, "Desagrupar",
                "Los datos ya están en su orden original\n(no hay un agrupamiento que deshacer)."
            )
            return
        self._push_undo()
        self.data_base = self._pre_agrupar
        self._pre_agrupar = None
        self._llenar_tabla()
        self.recalcular()

    # -- Edición manual ----------------------------------------------------
    def agregar_fila(self):
        self._push_undo()
        self._cargando = True
        try:
            r = self.tabla.rowCount()
            self.tabla.insertRow(r)
            fuente_negrita = QFont()
            fuente_negrita.setBold(True)
            for c in range(self.tabla.columnCount()):
                it = QTableWidgetItem("" if c > 0 else f"Grupo {r + 1}")
                if c == 0:
                    it.setFont(fuente_negrita)
                else:
                    it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.tabla.setItem(r, c, it)
        finally:
            self._cargando = False
        self.data_base = self._tabla_a_dataframe()
        self.recalcular()

    def agregar_columna(self):
        nombre, ok = QInputDialog.getText(
            self, "Agregar columna", "Nombre de la columna (óxido):"
        )
        if not ok or not nombre.strip():
            return
        self._push_undo()
        self._cargando = True
        try:
            c = self.tabla.columnCount()
            self.tabla.insertColumn(c)
            self.tabla.setHorizontalHeaderItem(c, QTableWidgetItem(nombre.strip()))
            for r in range(self.tabla.rowCount()):
                it = QTableWidgetItem("")
                it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.tabla.setItem(r, c, it)
        finally:
            self._cargando = False
        self.data_base = self._tabla_a_dataframe()
        self.recalcular()

    def abrir_estilo(self):
        dlg = EstiloDialog(self, self.estilo)
        if dlg.exec() == QDialog.Accepted:
            self.estilo = dlg.valores()
            self.recalcular()

    # -- Opciones y diagrama -----------------------------------------------
    def _cambiar_linea(self, clave, checked):
        self.lineas[clave] = bool(checked)
        self.recalcular()

    def export_png(self):
        start = str(self.archivo_path.parent) if self.archivo_path else str(APP_DIR)
        path, _ = QFileDialog.getSaveFileName(
            self, "Exportar figura", start, "PNG (*.png)"
        )
        if path:
            if not path.lower().endswith(".png"):
                path += ".png"
            self.fig.savefig(path, dpi=300, facecolor=self.fig.get_facecolor())
            QMessageBox.information(self, "Exportar", f"Figura guardada en:\n{path}")

    def recalcular(self):
        plot_afm(self.ax, self.data_base, lineas=self.lineas, estilo=self.estilo)
        self.canvas.draw_idle()

    def acerca_de(self):
        QMessageBox.about(
            self, f"Acerca de {APP_NAME}",
            f"<b>{APP_NAME}</b><br>Diagrama AFM (A = Na₂O+K₂O, F = Fe total "
            f"como FeO, M = MgO) de rocas ígneas máficas, con la curva "
            f"límite de serie (Kuno 1968; Irvine & Baragar 1971), realizado "
            f"con PySide6 y Matplotlib (ternario mpltern).<br>Este aún es un "
            f"programa de prueba y puede contener errores.<br>Cualquier "
            f"reporte o sugerencia para mejorar el programa, favor de "
            f"contactar a juan.hernandez@unison.mx"
        )


def main():
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()