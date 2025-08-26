"""
Ventana principal de la aplicación Document Scanner
"""

import os
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QSplitter, QListWidget, QListWidgetItem, QPushButton,
                             QFileDialog, QMessageBox, QLabel, QLineEdit, 
                             QFrame, QScrollArea, QSizePolicy)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QPixmap, QKeySequence, QFont, QIcon, QDragEnterEvent, QDropEvent

from .image_viewer import ImageViewer
from utils.keyboard_handler import KeyboardHandler
from core.file_manager import FileManager

class MainWindow(QMainWindow):
    """Ventana principal de la aplicación"""
    
    def __init__(self):
        super().__init__()
        self.file_manager = FileManager()
        self.current_index = -1
        self.images = []  # Lista de rutas de imágenes cargadas
        self.image_names = []  # Lista de nombres personalizados
        self.modified_images = {}  # Dict para almacenar imágenes modificadas
        
        self.init_ui()
        self.setup_keyboard_shortcuts()
        
    def init_ui(self):
        """Inicializar la interfaz de usuario"""
        self.setWindowTitle("Document Scanner v1.0")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal horizontal
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # Crear splitter para dividir la ventana
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        # Panel izquierdo - Lista de imágenes
        self.create_left_panel(splitter)
        
        # Panel derecho - Visor y controles
        self.create_right_panel(splitter)
        
        # Configurar proporciones del splitter
        splitter.setStretchFactor(0, 1)  # Panel izquierdo
        splitter.setStretchFactor(1, 3)  # Panel derecho
        splitter.setSizes([350, 1050])
        
        # Habilitar drag and drop
        self.setAcceptDrops(True)
        
    def create_left_panel(self, parent):
        """Crear panel izquierdo con lista de imágenes y controles"""
        left_widget = QFrame()
        left_widget.setFrameStyle(QFrame.StyledPanel)
        left_layout = QVBoxLayout(left_widget)
        
        # Título
        title_label = QLabel("Imágenes Cargadas")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(12)
        title_label.setFont(title_font)
        left_layout.addWidget(title_label)
        
        # Botones de carga
        buttons_layout = QHBoxLayout()
        
        self.load_btn = QPushButton("Cargar Imágenes")
        self.load_btn.clicked.connect(self.load_images)
        buttons_layout.addWidget(self.load_btn)
        
        self.clear_btn = QPushButton("Limpiar Todo")
        self.clear_btn.clicked.connect(self.clear_all_images)
        self.clear_btn.setEnabled(False)
        buttons_layout.addWidget(self.clear_btn)
        
        left_layout.addLayout(buttons_layout)
        
        # Lista de imágenes
        self.image_list = QListWidget()
        self.image_list.currentRowChanged.connect(self.on_image_selected)
        left_layout.addWidget(self.image_list)
        
        # Información de la imagen actual
        self.info_label = QLabel("No hay imágenes cargadas")
        self.info_label.setWordWrap(True)
        self.info_label.setStyleSheet("QLabel { background-color: #f0f0f0; padding: 8px; border-radius: 4px; }")
        left_layout.addWidget(self.info_label)
        
        parent.addWidget(left_widget)
        
    def create_right_panel(self, parent):
        """Crear panel derecho con visor de imagen y controles"""
        right_widget = QFrame()
        right_widget.setFrameStyle(QFrame.StyledPanel)
        right_layout = QVBoxLayout(right_widget)
        
        # Controles superiores
        controls_layout = QHBoxLayout()
        
        # Campo de renombrado
        rename_layout = QHBoxLayout()
        rename_layout.addWidget(QLabel("Nombre:"))
        
        self.rename_input = QLineEdit()
        self.rename_input.setPlaceholderText("Ingrese el nombre del archivo...")
        self.rename_input.returnPressed.connect(self.rename_and_next)
        self.rename_input.textChanged.connect(self.on_name_changed)
        rename_layout.addWidget(self.rename_input)
        
        controls_layout.addLayout(rename_layout)
        
        # Botones de rotación
        rotation_layout = QHBoxLayout()
        
        self.rotate_left_btn = QPushButton("↺ Rotar Izq.")
        self.rotate_left_btn.clicked.connect(lambda: self.rotate_image(-90))
        self.rotate_left_btn.setEnabled(False)
        rotation_layout.addWidget(self.rotate_left_btn)
        
        self.rotate_right_btn = QPushButton("↻ Rotar Der.")
        self.rotate_right_btn.clicked.connect(lambda: self.rotate_image(90))
        self.rotate_right_btn.setEnabled(False)
        rotation_layout.addWidget(self.rotate_right_btn)
        
        controls_layout.addLayout(rotation_layout)
        
        right_layout.addLayout(controls_layout)
        
        # Navegación
        nav_layout = QHBoxLayout()
        
        self.prev_btn = QPushButton("← Anterior")
        self.prev_btn.clicked.connect(self.previous_image)
        self.prev_btn.setEnabled(False)
        nav_layout.addWidget(self.prev_btn)
        
        self.next_btn = QPushButton("Siguiente →")
        self.next_btn.clicked.connect(self.next_image)
        self.next_btn.setEnabled(False)
        nav_layout.addWidget(self.next_btn)
        
        nav_layout.addStretch()
        
        self.counter_label = QLabel("0 / 0")
        nav_layout.addWidget(self.counter_label)
        
        right_layout.addLayout(nav_layout)
        
        # Visor de imagen
        self.image_viewer = ImageViewer()
        right_layout.addWidget(self.image_viewer)
        
        parent.addWidget(right_widget)
        
    def setup_keyboard_shortcuts(self):
        """Configurar atajos de teclado"""
        self.keyboard_handler = KeyboardHandler(self)
        
        # Atajos para rotación (solo cuando no estamos editando texto)
        self.keyboard_handler.add_shortcut(
            QKeySequence("Ctrl+Left"), 
            lambda: self.rotate_if_not_editing(-90)
        )
        self.keyboard_handler.add_shortcut(
            QKeySequence("Ctrl+Right"), 
            lambda: self.rotate_if_not_editing(90)
        )
        
        # Atajos para navegación
        self.keyboard_handler.add_shortcut(
            QKeySequence("Ctrl+N"), 
            self.next_image
        )
        self.keyboard_handler.add_shortcut(
            QKeySequence("Ctrl+P"), 
            self.previous_image
        )
        
        # Atajo para cargar imágenes
        self.keyboard_handler.add_shortcut(
            QKeySequence("Ctrl+O"), 
            self.load_images
        )
    
    def rotate_if_not_editing(self, angle):
        """Rotar imagen solo si no estamos editando el nombre"""
        if not self.rename_input.hasFocus():
            self.rotate_image(angle)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """Manejar evento de arrastrar archivos sobre la ventana"""
        if event.mimeData().hasUrls():
            # Verificar si hay archivos de imagen
            urls = event.mimeData().urls()
            if any(self.file_manager.is_image_file(url.toLocalFile()) for url in urls):
                event.acceptProposedAction()
        
    def dropEvent(self, event: QDropEvent):
        """Manejar evento de soltar archivos"""
        files = []
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if self.file_manager.is_image_file(file_path):
                files.append(file_path)
        
        if files:
            self.load_images_from_paths(files)
        
    def load_images(self):
        """Cargar imágenes desde el diálogo de archivos"""
        file_dialog = QFileDialog()
        files, _ = file_dialog.getOpenFileNames(
            self,
            "Seleccionar Imágenes",
            "",
            "Imágenes (*.png *.jpg *.jpeg *.bmp *.tiff *.tif);;Todos los archivos (*)"
        )
        
        if files:
            self.load_images_from_paths(files)
    
    def load_images_from_paths(self, file_paths):
        """Cargar imágenes desde una lista de rutas"""
        self.images.extend(file_paths)
        
        # Inicializar nombres con los nombres base de archivos
        for file_path in file_paths:
            base_name = os.path.splitext(os.path.basename(file_path))[0]
            self.image_names.append(base_name)
        
        self.update_image_list()
        self.clear_btn.setEnabled(True)
        
        # Seleccionar la primera imagen si no hay ninguna seleccionada
        if self.current_index == -1 and self.images:
            self.current_index = 0
            self.image_list.setCurrentRow(0)
            self.display_current_image()
    
    def update_image_list(self):
        """Actualizar la lista visual de imágenes"""
        self.image_list.clear()
        
        for i, (image_path, custom_name) in enumerate(zip(self.images, self.image_names)):
            item_text = f"{i+1:02d}. {custom_name}"
            
            # Añadir indicador si la imagen fue modificada
            if i in self.modified_images:
                item_text += " ✓"
            
            item = QListWidgetItem(item_text)
            item.setToolTip(f"Archivo original: {os.path.basename(image_path)}")
            self.image_list.addItem(item)
        
        self.update_counter()
    
    def update_counter(self):
        """Actualizar contador de imágenes"""
        total = len(self.images)
        current = self.current_index + 1 if self.current_index >= 0 else 0
        self.counter_label.setText(f"{current} / {total}")
    
    def on_image_selected(self, row):
        """Manejar selección de imagen en la lista"""
        if row >= 0 and row < len(self.images):
            self.current_index = row
            self.display_current_image()
    
    def display_current_image(self):
        """Mostrar la imagen actual en el visor"""
        if self.current_index < 0 or self.current_index >= len(self.images):
            return
        
        # Cargar imagen (modificada o original)
        if self.current_index in self.modified_images:
            image = self.modified_images[self.current_index]
        else:
            image_path = self.images[self.current_index]
            image = self.file_manager.load_image(image_path)
        
        if image is not None:
            self.image_viewer.set_image(image)
            
            # Actualizar campo de renombrado
            self.rename_input.setText(self.image_names[self.current_index])
            self.rename_input.selectAll()
            
            # Actualizar información
            image_path = self.images[self.current_index]
            file_size = os.path.getsize(image_path)
            size_mb = file_size / (1024 * 1024)
            
            self.info_label.setText(
                f"Archivo: {os.path.basename(image_path)}\n"
                f"Tamaño: {size_mb:.2f} MB\n"
                f"Dimensiones: {image.width()} x {image.height()}"
            )
            
            # Habilitar controles
            self.enable_image_controls(True)
        
        self.update_counter()
        self.update_navigation_buttons()
    
    def enable_image_controls(self, enabled):
        """Habilitar/deshabilitar controles de imagen"""
        self.rotate_left_btn.setEnabled(enabled)
        self.rotate_right_btn.setEnabled(enabled)
        self.rename_input.setEnabled(enabled)
    
    def update_navigation_buttons(self):
        """Actualizar estado de botones de navegación"""
        has_images = len(self.images) > 0
        self.prev_btn.setEnabled(has_images and self.current_index > 0)
        self.next_btn.setEnabled(has_images and self.current_index < len(self.images) - 1)
    
    def previous_image(self):
        """Ir a la imagen anterior"""
        if self.current_index > 0:
            self.current_index -= 1
            self.image_list.setCurrentRow(self.current_index)
    
    def next_image(self):
        """Ir a la siguiente imagen"""
        if self.current_index < len(self.images) - 1:
            self.current_index += 1
            self.image_list.setCurrentRow(self.current_index)
    
    def on_name_changed(self, text):
        """Manejar cambio en el nombre de la imagen"""
        if self.current_index >= 0 and self.current_index < len(self.image_names):
            self.image_names[self.current_index] = text.strip()
            self.update_image_list()
            # Mantener la selección actual
            self.image_list.setCurrentRow(self.current_index)
    
    def rename_and_next(self):
        """Renombrar imagen actual y pasar a la siguiente"""
        if self.current_index >= 0:
            # El renombrado ya se maneja en on_name_changed
            
            # Ir a la siguiente imagen si existe
            if self.current_index < len(self.images) - 1:
                self.next_image()
            else:
                # Si es la última imagen, enfocar el campo para seguir editando
                self.rename_input.selectAll()
    
    def rotate_image(self, angle):
        """Rotar la imagen actual"""
        if self.current_index < 0 or self.current_index >= len(self.images):
            return
        
        current_image = None
        
        # Obtener la imagen actual (modificada o original)
        if self.current_index in self.modified_images:
            current_image = self.modified_images[self.current_index]
        else:
            image_path = self.images[self.current_index]
            current_image = self.file_manager.load_image(image_path)
        
        if current_image:
            # Rotar imagen
            rotated_image = self.file_manager.rotate_image(current_image, angle)
            
            # Guardar imagen modificada
            self.modified_images[self.current_index] = rotated_image
            
            # Actualizar visor
            self.image_viewer.set_image(rotated_image)
            
            # Actualizar lista para mostrar indicador de modificación
            self.update_image_list()
            self.image_list.setCurrentRow(self.current_index)
    
    def clear_all_images(self):
        """Limpiar todas las imágenes cargadas"""
        reply = QMessageBox.question(
            self, 
            'Confirmar', 
            '¿Está seguro que desea limpiar todas las imágenes cargadas?',
            QMessageBox.Yes | QMessageBox.No, 
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.images.clear()
            self.image_names.clear()
            self.modified_images.clear()
            self.current_index = -1
            
            self.image_list.clear()
            self.image_viewer.clear()
            self.rename_input.clear()
            self.info_label.setText("No hay imágenes cargadas")
            
            self.enable_image_controls(False)
            self.clear_btn.setEnabled(False)
            self.update_counter()
            self.update_navigation_buttons()