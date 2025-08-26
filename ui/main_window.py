"""
Ventana principal de la aplicación Document Scanner
"""

import os
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QSplitter, QListWidget, QListWidgetItem, QPushButton,
                             QFileDialog, QMessageBox, QLabel, QLineEdit, 
                             QFrame, QScrollArea, QSizePolicy, QProgressBar, QApplication,
                             QGroupBox, QSlider)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QBuffer
import io
import numpy as np
from PyQt5.QtGui import QPixmap, QKeySequence, QFont, QIcon, QDragEnterEvent, QDropEvent, QImage

from .image_viewer import ImageViewer
from utils.keyboard_handler import KeyboardHandler
from core.file_manager import FileManager
from core.group_handler import GroupHandler
from core.pdf_generator import PDFGenerator
from core.image_processor import ImageProcessor
import cv2

class MainWindow(QMainWindow):
    """Ventana principal de la aplicación"""
    
    def __init__(self):
        super().__init__()
        self.file_manager = FileManager()
        self.group_handler = GroupHandler()
        self.image_processor = ImageProcessor()
        self.current_index = -1
        
        # Lista plana de todas las rutas de imágenes originales
        self.images = []
        # Lista de nombres para los items de la lista (grupos o individuales)
        self.image_names = []
        # Dict para almacenar imágenes modificadas (rotadas, etc.)
        # La clave es el índice de la imagen en la lista `self.images`
        self.modified_images = {}
        
        self.init_ui()
        self.setup_keyboard_shortcuts()
        
    def init_ui(self):
        """Inicializar la interfaz de usuario"""
        self.setWindowTitle("Document Scanner v1.0")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        self.create_left_panel(splitter)
        self.create_right_panel(splitter)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        splitter.setSizes([350, 1050])
        
        self.setAcceptDrops(True)
        
    def create_left_panel(self, parent):
        """Crear panel izquierdo con lista de imágenes y controles"""
        left_widget = QFrame()
        left_widget.setFrameStyle(QFrame.StyledPanel)
        left_layout = QVBoxLayout(left_widget)
        
        title_label = QLabel("Imágenes Cargadas")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(12)
        title_label.setFont(title_font)
        left_layout.addWidget(title_label)
        
        buttons_layout = QHBoxLayout()
        self.load_btn = QPushButton("Cargar Imágenes")
        self.load_btn.clicked.connect(self.load_images)
        buttons_layout.addWidget(self.load_btn)
        
        self.clear_btn = QPushButton("Limpiar Todo")
        self.clear_btn.clicked.connect(self.clear_all_images)
        self.clear_btn.setEnabled(False)
        buttons_layout.addWidget(self.clear_btn)
        left_layout.addLayout(buttons_layout)
        
        self.image_list = QListWidget()
        self.image_list.setSelectionMode(QListWidget.ExtendedSelection)
        self.image_list.currentRowChanged.connect(self.on_image_selected)
        self.image_list.itemSelectionChanged.connect(self.update_group_buttons_state)
        left_layout.addWidget(self.image_list)
        
        group_layout = QHBoxLayout()
        self.group_btn = QPushButton("Agrupar Selección")
        self.group_btn.clicked.connect(self.group_selected_images)
        self.group_btn.setEnabled(False)
        group_layout.addWidget(self.group_btn)
        
        self.ungroup_btn = QPushButton("Desagrupar")
        self.ungroup_btn.clicked.connect(self.ungroup_selected_image)
        self.ungroup_btn.setEnabled(False)
        group_layout.addWidget(self.ungroup_btn)
        left_layout.addLayout(group_layout)
        
        # Separador y botón de exportación total
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        left_layout.addWidget(separator)
        
        self.export_all_btn = QPushButton("Exportar Todo a PDF")
        self.export_all_btn.clicked.connect(self.export_all_to_pdf)
        self.export_all_btn.setEnabled(False)
        left_layout.addWidget(self.export_all_btn)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        left_layout.addWidget(self.progress_bar)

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
        
        controls_layout = QHBoxLayout()
        rename_layout = QHBoxLayout()
        rename_layout.addWidget(QLabel("Nombre:"))
        self.rename_input = QLineEdit()
        self.rename_input.setPlaceholderText("Ingrese el nombre del archivo...")
        self.rename_input.returnPressed.connect(self.rename_and_next)
        self.rename_input.textChanged.connect(self.on_name_changed)
        rename_layout.addWidget(self.rename_input)
        controls_layout.addLayout(rename_layout)
        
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
        
        self.pdf_btn = QPushButton("Exportar a PDF")
        self.pdf_btn.clicked.connect(self.export_selected_to_pdf)
        self.pdf_btn.setEnabled(False)
        controls_layout.addWidget(self.pdf_btn)
        
        right_layout.addLayout(controls_layout)
        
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
        
        self.image_viewer = ImageViewer()
        right_layout.addWidget(self.image_viewer)

        # Panel de herramientas de edición
        edit_tools_group = QGroupBox("Herramientas de Edición")
        edit_tools_layout = QVBoxLayout()
        
        # Layout para recorte
        crop_layout = QHBoxLayout()
        self.auto_crop_btn = QPushButton("Auto-Recorte")
        self.auto_crop_btn.clicked.connect(self.auto_crop)
        crop_layout.addWidget(self.auto_crop_btn)

        self.manual_crop_btn = QPushButton("Recorte Manual")
        self.manual_crop_btn.clicked.connect(self.enter_manual_crop_mode)
        crop_layout.addWidget(self.manual_crop_btn)

        self.apply_crop_btn = QPushButton("Aplicar Recorte")
        self.apply_crop_btn.clicked.connect(self.apply_crop)
        self.apply_crop_btn.setVisible(False)
        crop_layout.addWidget(self.apply_crop_btn)

        self.cancel_crop_btn = QPushButton("Cancelar Recorte")
        self.cancel_crop_btn.clicked.connect(self.cancel_crop)
        self.cancel_crop_btn.setVisible(False)
        crop_layout.addWidget(self.cancel_crop_btn)
        
        edit_tools_layout.addLayout(crop_layout)
        
        # Layout para filtros/ajustes
        enhancement_layout = QHBoxLayout()
        
        # Slider de brillo
        brightness_layout = QVBoxLayout()
        brightness_layout.addWidget(QLabel("Brillo"))
        self.brightness_slider = QSlider(Qt.Horizontal)
        self.brightness_slider.setRange(-127, 127)
        self.brightness_slider.setValue(0)
        self.brightness_slider.sliderReleased.connect(self.apply_enhancements)
        brightness_layout.addWidget(self.brightness_slider)
        enhancement_layout.addLayout(brightness_layout)

        # Slider de contraste
        contrast_layout = QVBoxLayout()
        contrast_layout.addWidget(QLabel("Contraste"))
        self.contrast_slider = QSlider(Qt.Horizontal)
        self.contrast_slider.setRange(-127, 127)
        self.contrast_slider.setValue(0)
        self.contrast_slider.sliderReleased.connect(self.apply_enhancements)
        contrast_layout.addWidget(self.contrast_slider)
        enhancement_layout.addLayout(contrast_layout)

        # Botón de reseteo
        self.reset_enh_btn = QPushButton("Resetear Ajustes")
        self.reset_enh_btn.clicked.connect(self.reset_enhancements)
        enhancement_layout.addWidget(self.reset_enh_btn)
        
        edit_tools_layout.addLayout(enhancement_layout)
        
        edit_tools_group.setLayout(edit_tools_layout)
        right_layout.addWidget(edit_tools_group)
        
        parent.addWidget(right_widget)
        
    def setup_keyboard_shortcuts(self):
        """Configurar atajos de teclado"""
        self.keyboard_handler = KeyboardHandler(self)
        self.keyboard_handler.add_shortcut(QKeySequence("Ctrl+Left"), lambda: self.rotate_if_not_editing(-90))
        self.keyboard_handler.add_shortcut(QKeySequence("Ctrl+Right"), lambda: self.rotate_if_not_editing(90))
        self.keyboard_handler.add_shortcut(QKeySequence("Ctrl+N"), self.next_image)
        self.keyboard_handler.add_shortcut(QKeySequence("Ctrl+P"), self.previous_image)
        self.keyboard_handler.add_shortcut(QKeySequence("Ctrl+O"), self.load_images)
    
    def rotate_if_not_editing(self, angle):
        """Rotar imagen solo si no estamos editando el nombre"""
        if not self.rename_input.hasFocus():
            self.rotate_image(angle)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """Manejar evento de arrastrar archivos sobre la ventana"""
        if event.mimeData().hasUrls():
            if any(self.file_manager.is_image_file(url.toLocalFile()) for url in event.mimeData().urls()):
                event.acceptProposedAction()
        
    def dropEvent(self, event: QDropEvent):
        """Manejar evento de soltar archivos"""
        files = [url.toLocalFile() for url in event.mimeData().urls() if self.file_manager.is_image_file(url.toLocalFile())]
        if files:
            self.load_images_from_paths(files)
        
    def load_images(self):
        """Cargar imágenes desde el diálogo de archivos"""
        files, _ = QFileDialog.getOpenFileNames(self, "Seleccionar Imágenes", "", "Imágenes (*.png *.jpg *.jpeg *.bmp *.tiff *.tif);;Todos los archivos (*)")
        if files:
            self.load_images_from_paths(files)
    
    def load_images_from_paths(self, file_paths):
        """Cargar imágenes desde una lista de rutas"""
        for file_path in file_paths:
            self.images.append(file_path)
            original_index = len(self.images) - 1
            self.group_handler.items.append([original_index])
            base_name = os.path.splitext(os.path.basename(file_path))[0]
            self.image_names.append(base_name)
        
        self.update_image_list()
        self.clear_btn.setEnabled(True)
        
        if self.current_index == -1 and self.images:
            self.current_index = 0
            self.image_list.setCurrentRow(0)
            self.display_current_image()
    
    def update_image_list(self):
        """Actualizar la lista visual de imágenes"""
        self.image_list.clear()
        
        for i, item_group in enumerate(self.group_handler.items):
            custom_name = self.image_names[i]
            item_text = f"{i+1:02d}. {custom_name}"
            
            is_group = len(item_group) > 1
            if is_group:
                item_text += f" ({len(item_group)} imágenes)"
            
            is_modified = any(original_index in self.modified_images for original_index in item_group)
            if is_modified:
                item_text += " ✓"
            
            item = QListWidgetItem(item_text)
            
            if is_group:
                font = item.font()
                font.setBold(True)
                item.setFont(font)
            
            original_files = [os.path.basename(self.images[idx]) for idx in item_group]
            item.setToolTip("\n".join(original_files))
            
            self.image_list.addItem(item)
        
        self.update_counter()
        self.export_all_btn.setEnabled(len(self.group_handler.items) > 0)
    
    def update_counter(self):
        """Actualizar contador de imágenes"""
        total = len(self.group_handler.items)
        current = self.current_index + 1 if self.current_index >= 0 else 0
        self.counter_label.setText(f"{current} / {total}")
    
    def on_image_selected(self, row):
        """Manejar selección de imagen en la lista"""
        if row >= 0 and row < len(self.group_handler.items):
            self.current_index = row
            self.display_current_image()
    
    def display_current_image(self):
        """Mostrar la imagen actual en el visor"""
        if self.current_index < 0 or self.current_index >= len(self.group_handler.items):
            return
        
        item_group = self.group_handler.items[self.current_index]
        first_original_index = item_group[0]

        if first_original_index in self.modified_images:
            image = self.modified_images[first_original_index]
        else:
            image_path = self.images[first_original_index]
            image = self.file_manager.load_image(image_path)
        
        if image is not None:
            # Resetear sliders de ajuste al cambiar de imagen
            self.brightness_slider.setValue(0)
            self.contrast_slider.setValue(0)

            self.image_viewer.set_image(image)
            self.rename_input.setText(self.image_names[self.current_index])
            self.rename_input.selectAll()
            
            image_path = self.images[first_original_index]
            file_size = os.path.getsize(image_path)
            size_mb = file_size / (1024 * 1024)
            self.info_label.setText(
                f"Archivo: {os.path.basename(image_path)}\n"
                f"Tamaño: {size_mb:.2f} MB\n"
                f"Dimensiones: {image.width()} x {image.height()}"
            )
            self.enable_image_controls(True)
        
        self.update_counter()
        self.update_navigation_buttons()
    
    def enable_image_controls(self, enabled):
        """Habilitar/deshabilitar controles de imagen"""
        self.rotate_left_btn.setEnabled(enabled)
        self.rotate_right_btn.setEnabled(enabled)
        self.rename_input.setEnabled(enabled)
        self.pdf_btn.setEnabled(enabled)
        self.auto_crop_btn.setEnabled(enabled)
        self.manual_crop_btn.setEnabled(enabled)
        self.brightness_slider.setEnabled(enabled)
        self.contrast_slider.setEnabled(enabled)
        self.reset_enh_btn.setEnabled(enabled)

    def cv2_image_to_qpixmap(self, cv_img):
        """Convierte una imagen de OpenCV (BGR) a QPixmap."""
        # Asegurarse de que la imagen no esté vacía
        if cv_img is None or cv_img.size == 0:
            return QPixmap()
        
        # Convertir a RGB si es necesario
        if len(cv_img.shape) < 3: # Grayscale
            cv_img = cv2.cvtColor(cv_img, cv2.COLOR_GRAY2BGR)
        
        rgb_image = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        q_img = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        return QPixmap.fromImage(q_img)

    def qpixmap_to_cv2_image(self, pixmap):
        """Convierte un QPixmap a una imagen de OpenCV (BGR) de forma segura."""
        buffer = QBuffer()
        buffer.open(QBuffer.ReadWrite)
        pixmap.save(buffer, "PNG")
        byte_array = buffer.data()
        
        image_np = np.frombuffer(byte_array, dtype=np.uint8)
        cv_image = cv2.imdecode(image_np, cv2.IMREAD_COLOR)
        return cv_image

    def apply_enhancements(self):
        if self.current_index < 0: return

        brightness = self.brightness_slider.value()
        contrast = self.contrast_slider.value()

        # Obtener la imagen base (original o ya recortada/rotada)
        # Esto es complejo. Por ahora, aplicaremos sobre la imagen mostrada.
        # Una mejor implementación guardaría el estado de la imagen.
        base_pixmap = self.modified_images.get(self.group_handler.items[self.current_index][0])
        if not base_pixmap:
            base_pixmap = self.file_manager.load_image(self.images[self.group_handler.items[self.current_index][0]])

        if not base_pixmap: return

        cv_image = self.qpixmap_to_cv2_image(base_pixmap)
        enhanced_image = self.image_processor.adjust_brightness_contrast(cv_image, brightness, contrast)
        
        final_pixmap = self.cv2_image_to_qpixmap(enhanced_image)
        self.image_viewer.set_image(final_pixmap)
        # No guardar en modified_images hasta que el usuario confirme (p.ej. al cambiar de imagen)
        # Por ahora, para simplicidad, lo guardamos directamente.
        self.modified_images[self.group_handler.items[self.current_index][0]] = final_pixmap
        self.update_image_list()


    def reset_enhancements(self):
        self.brightness_slider.setValue(0)
        self.contrast_slider.setValue(0)
        self.display_current_image() # Recarga la imagen original/modificada

    def auto_crop(self):
        if self.current_index < 0: return
        item_group = self.group_handler.items[self.current_index]
        original_index = item_group[0]
        image_path = self.images[original_index]
        
        corners = self.image_processor.find_document_corners(image_path)
        if corners is not None:
            self.image_viewer.enter_cropping_mode(corners)
            self.toggle_crop_buttons(True)
        else:
            QMessageBox.information(self, "Auto-Recorte", "No se pudo detectar un documento automáticamente.")

    def enter_manual_crop_mode(self):
        if self.current_index < 0: return
        self.image_viewer.enter_cropping_mode()
        self.toggle_crop_buttons(True)

    def apply_crop(self):
        if self.current_index < 0: return
        
        item_group = self.group_handler.items[self.current_index]
        original_index = item_group[0]
        image_path = self.images[original_index]
        
        corners = self.image_viewer.get_crop_corners()
        
        warped_cv_image = self.image_processor.perspective_transform(image_path, np.array(corners))
        
        if warped_cv_image is not None:
            pixmap = self.cv2_image_to_qpixmap(warped_cv_image)
            self.modified_images[original_index] = pixmap
            self.image_viewer.set_image(pixmap)
            self.update_image_list()
            self.image_list.setCurrentRow(self.current_index)
        
        self.image_viewer.exit_cropping_mode()
        self.toggle_crop_buttons(False)

    def cancel_crop(self):
        self.image_viewer.exit_cropping_mode()
        self.toggle_crop_buttons(False)
        # Restaurar la imagen original si fue modificada previamente
        self.display_current_image()

    def toggle_crop_buttons(self, show_apply_cancel):
        self.apply_crop_btn.setVisible(show_apply_cancel)
        self.cancel_crop_btn.setVisible(show_apply_cancel)
        self.auto_crop_btn.setVisible(not show_apply_cancel)
        self.manual_crop_btn.setVisible(not show_apply_cancel)

    def update_navigation_buttons(self):
        """Actualizar estado de botones de navegación"""
        has_images = len(self.group_handler.items) > 0
        self.prev_btn.setEnabled(has_images and self.current_index > 0)
        self.next_btn.setEnabled(has_images and self.current_index < len(self.group_handler.items) - 1)
    
    def previous_image(self):
        """Ir a la imagen anterior"""
        if self.current_index > 0:
            self.current_index -= 1
            self.image_list.setCurrentRow(self.current_index)
    
    def next_image(self):
        """Ir a la siguiente imagen"""
        if self.current_index < len(self.group_handler.items) - 1:
            self.current_index += 1
            self.image_list.setCurrentRow(self.current_index)
    
    def on_name_changed(self, text):
        """Manejar cambio en el nombre del item"""
        if self.current_index >= 0 and self.current_index < len(self.group_handler.items):
            self.image_names[self.current_index] = text.strip()
            current_item = self.image_list.item(self.current_index)
            if current_item:
                item_group = self.group_handler.items[self.current_index]
                custom_name = self.image_names[self.current_index]
                item_text = f"{self.current_index + 1:02d}. {custom_name}"
                
                if len(item_group) > 1:
                    item_text += f" ({len(item_group)} imágenes)"

                is_modified = any(original_index in self.modified_images for original_index in item_group)
                if is_modified:
                    item_text += " ✓"
                
                current_item.setText(item_text)

    def rename_and_next(self):
        """Renombrar item actual y pasar al siguiente"""
        if self.current_index >= 0:
            if self.current_index < len(self.group_handler.items) - 1:
                self.next_image()
            else:
                self.rename_input.selectAll()
    
    def rotate_image(self, angle):
        """Rotar la imagen previsualizada (la primera del grupo)"""
        if self.current_index < 0 or self.current_index >= len(self.group_handler.items):
            return
        
        item_group = self.group_handler.items[self.current_index]
        first_original_index = item_group[0]
        
        current_image = self.modified_images.get(first_original_index)
        if not current_image:
            current_image = self.file_manager.load_image(self.images[first_original_index])
        
        if current_image:
            rotated_image = self.file_manager.rotate_image(current_image, angle)
            self.modified_images[first_original_index] = rotated_image
            self.image_viewer.set_image(rotated_image)
            self.update_image_list()
            self.image_list.setCurrentRow(self.current_index)

    def export_selected_to_pdf(self):
        """Exporta el item seleccionado (imagen o grupo) a un archivo PDF."""
        if self.current_index < 0:
            QMessageBox.warning(self, "Advertencia", "No hay ningún item seleccionado para exportar.")
            return

        item_group = self.group_handler.items[self.current_index]
        suggested_name = self.image_names[self.current_index]
        
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Guardar PDF", f"{suggested_name}.pdf", "Archivos PDF (*.pdf);;Todos los archivos (*)"
        )

        if not output_path:
            return

        temp_files = []
        final_image_paths = []
        try:
            for original_index in item_group:
                if original_index in self.modified_images:
                    temp_path = self.file_manager.save_temp_image(self.modified_images[original_index])
                    if temp_path:
                        temp_files.append(temp_path)
                        final_image_paths.append(temp_path)
                    else:
                        final_image_paths.append(self.images[original_index])
                else:
                    final_image_paths.append(self.images[original_index])

            success = PDFGenerator.create_pdf_from_images(final_image_paths, output_path)

            if success:
                QMessageBox.information(self, "Éxito", f"El archivo PDF ha sido guardado en:\n{output_path}")
            else:
                QMessageBox.critical(self, "Error", "Ocurrió un error al generar el archivo PDF.")

        finally:
            for temp_path in temp_files:
                self.file_manager.delete_temp_image(temp_path)
    
    def group_selected_images(self):
        """Agrupar items seleccionados en la lista"""
        selected_rows = sorted([self.image_list.row(item) for item in self.image_list.selectedItems()])
        if len(selected_rows) < 2:
            return

        first_item_name = self.image_names[selected_rows[0]]
        self.group_handler.group_items(selected_rows)
        
        for row in reversed(selected_rows):
            self.image_names.pop(row)
            
        self.image_names.insert(selected_rows[0], first_item_name)

        self.update_image_list()
        self.image_list.setCurrentRow(selected_rows[0])

    def ungroup_selected_image(self):
        """Desagrupar el item seleccionado"""
        if not self.image_list.selectedItems():
            return
        
        selected_row = self.image_list.row(self.image_list.selectedItems()[0])
        
        if not self.group_handler.is_group(selected_row):
            return

        item_to_ungroup = self.group_handler.items[selected_row]
        num_images_in_group = len(item_to_ungroup)
        group_name = self.image_names[selected_row]
        new_names = [f"{group_name}_{i+1}" for i in range(num_images_in_group)]
        
        self.group_handler.ungroup_item(selected_row)
        
        self.image_names.pop(selected_row)
        for i, name in enumerate(new_names):
            self.image_names.insert(selected_row + i, name)

        self.update_image_list()
        # Seleccionar el primer item del grupo desagrupado
        self.image_list.setCurrentRow(selected_row)

    def update_group_buttons_state(self):
        """Actualizar estado de los botones de grupo"""
        selected_items = self.image_list.selectedItems()
        num_selected = len(selected_items)

        self.group_btn.setEnabled(num_selected > 1)

        is_group_selected = False
        if num_selected == 1:
            current_item_index = self.image_list.row(selected_items[0])
            if current_item_index != -1:
                is_group_selected = self.group_handler.is_group(current_item_index)
        self.ungroup_btn.setEnabled(is_group_selected)

    def set_ui_enabled(self, enabled):
        """Habilita o deshabilita los principales widgets de la UI."""
        self.image_list.setEnabled(enabled)
        self.load_btn.setEnabled(enabled)
        self.clear_btn.setEnabled(enabled)
        self.group_btn.setEnabled(enabled)
        self.ungroup_btn.setEnabled(enabled)
        self.export_all_btn.setEnabled(enabled)
        self.enable_image_controls(enabled and self.current_index != -1)

    def export_all_to_pdf(self):
        """Exporta todos los items de la lista a archivos PDF individuales."""
        if not self.group_handler.items:
            QMessageBox.warning(self, "Advertencia", "No hay imágenes para exportar.")
            return

        output_dir = QFileDialog.getExistingDirectory(self, "Seleccionar Carpeta de Destino")
        if not output_dir:
            return

        total_items = len(self.group_handler.items)
        self.progress_bar.setMaximum(total_items)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(True)
        
        self.set_ui_enabled(False)

        for i, item_group in enumerate(self.group_handler.items):
            QApplication.processEvents()

            item_name = self.image_names[i]
            safe_filename = self.file_manager.get_safe_filename(item_name)
            output_path = os.path.join(output_dir, f"{safe_filename}.pdf")

            temp_files = []
            final_image_paths = []
            try:
                for original_index in item_group:
                    if original_index in self.modified_images:
                        temp_path = self.file_manager.save_temp_image(self.modified_images[original_index])
                        if temp_path:
                            temp_files.append(temp_path)
                            final_image_paths.append(temp_path)
                        else:
                            final_image_paths.append(self.images[original_index])
                    else:
                        final_image_paths.append(self.images[original_index])
                
                PDFGenerator.create_pdf_from_images(final_image_paths, output_path)

            finally:
                for temp_path in temp_files:
                    self.file_manager.delete_temp_image(temp_path)
            
            self.progress_bar.setValue(i + 1)

        self.progress_bar.setVisible(False)
        self.set_ui_enabled(True)
        QMessageBox.information(self, "Éxito", f"Se han exportado {total_items} archivos PDF a:\n{output_dir}")

    def clear_all_images(self):
        """Limpiar todas las imágenes cargadas"""
        reply = QMessageBox.question(self, 'Confirmar', '¿Está seguro que desea limpiar todas las imágenes cargadas?', QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.images.clear()
            self.image_names.clear()
            self.modified_images.clear()
            self.group_handler.items.clear()
            self.current_index = -1
            
            self.image_list.clear()
            self.image_viewer.clear()
            self.rename_input.clear()
            self.info_label.setText("No hay imágenes cargadas")
            
            self.enable_image_controls(False)
            self.clear_btn.setEnabled(False)
            self.update_counter()
            self.update_navigation_buttons()
            self.update_group_buttons_state()
            self.export_all_btn.setEnabled(False)