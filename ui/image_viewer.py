"""
Widget para visualizar imágenes con zoom y scroll
"""

from PyQt5.QtWidgets import (QWidget, QScrollArea, QLabel, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QSlider, QSizePolicy)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QPixmap, QPainter, QFont

class ImageViewer(QWidget):
    """Widget para mostrar imágenes con capacidad de zoom y scroll"""
    
    def __init__(self):
        super().__init__()
        self.current_pixmap = None
        self.scale_factor = 1.0
        self.min_scale = 0.1
        self.max_scale = 5.0
        
        self.init_ui()
        
    def init_ui(self):
        """Inicializar la interfaz del visor"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        
        # Controles de zoom
        self.create_zoom_controls(layout)
        
        # Área de scroll para la imagen
        self.scroll_area = QScrollArea()
        self.scroll_area.setAlignment(Qt.AlignCenter)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: 2px solid #cccccc;
                border-radius: 5px;
                background-color: #f8f8f8;
            }
        """)
        
        # Label para mostrar la imagen
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("""
            QLabel {
                background-color: white;
                border: 1px solid #dddddd;
            }
        """)
        self.image_label.setMinimumSize(100, 100)
        
        self.scroll_area.setWidget(self.image_label)
        self.scroll_area.setWidgetResizable(True)
        
        layout.addWidget(self.scroll_area)
        
        # Mostrar mensaje inicial
        self.show_empty_message()
        
    def create_zoom_controls(self, parent_layout):
        """Crear controles de zoom"""
        zoom_layout = QHBoxLayout()
        
        # Botones de zoom
        self.zoom_out_btn = QPushButton("🔍-")
        self.zoom_out_btn.setMaximumWidth(40)
        self.zoom_out_btn.clicked.connect(self.zoom_out)
        self.zoom_out_btn.setEnabled(False)
        zoom_layout.addWidget(self.zoom_out_btn)
        
        # Slider de zoom
        self.zoom_slider = QSlider(Qt.Horizontal)
        self.zoom_slider.setMinimum(int(self.min_scale * 100))
        self.zoom_slider.setMaximum(int(self.max_scale * 100))
        self.zoom_slider.setValue(100)  # 100% por defecto
        self.zoom_slider.valueChanged.connect(self.on_zoom_slider_changed)
        self.zoom_slider.setEnabled(False)
        zoom_layout.addWidget(self.zoom_slider)
        
        self.zoom_in_btn = QPushButton("🔍+")
        self.zoom_in_btn.setMaximumWidth(40)
        self.zoom_in_btn.clicked.connect(self.zoom_in)
        self.zoom_in_btn.setEnabled(False)
        zoom_layout.addWidget(self.zoom_in_btn)
        
        # Botón de ajustar a ventana
        self.fit_btn = QPushButton("Ajustar")
        self.fit_btn.clicked.connect(self.fit_to_window)
        self.fit_btn.setEnabled(False)
        zoom_layout.addWidget(self.fit_btn)
        
        # Botón de tamaño real
        self.actual_size_btn = QPushButton("100%")
        self.actual_size_btn.clicked.connect(self.actual_size)
        self.actual_size_btn.setEnabled(False)
        zoom_layout.addWidget(self.actual_size_btn)
        
        # Label de porcentaje de zoom
        self.zoom_label = QLabel("100%")
        self.zoom_label.setMinimumWidth(50)
        self.zoom_label.setAlignment(Qt.AlignCenter)
        zoom_layout.addWidget(self.zoom_label)
        
        parent_layout.addLayout(zoom_layout)
        
    def set_image(self, pixmap):
        """Establecer la imagen a mostrar"""
        if pixmap and not pixmap.isNull():
            self.current_pixmap = pixmap
            self.fit_to_window()  # Ajustar automáticamente al cargar
            self.enable_controls(True)
        else:
            self.clear()
            
    def clear(self):
        """Limpiar el visor"""
        self.current_pixmap = None
        self.scale_factor = 1.0
        self.show_empty_message()
        self.enable_controls(False)
        
    def show_empty_message(self):
        """Mostrar mensaje cuando no hay imagen"""
        self.image_label.clear()
        self.image_label.setText("Arrastre imágenes aquí o use 'Cargar Imágenes'")
        self.image_label.setStyleSheet("""
            QLabel {
                background-color: #f8f8f8;
                border: 2px dashed #cccccc;
                color: #888888;
                font-size: 14px;
                padding: 20px;
            }
        """)
        
    def enable_controls(self, enabled):
        """Habilitar/deshabilitar controles de zoom"""
        self.zoom_out_btn.setEnabled(enabled)
        self.zoom_in_btn.setEnabled(enabled)
        self.zoom_slider.setEnabled(enabled)
        self.fit_btn.setEnabled(enabled)
        self.actual_size_btn.setEnabled(enabled)
        
        if not enabled:
            self.zoom_label.setText("100%")
            self.zoom_slider.setValue(100)
            
    def update_image_display(self):
        """Actualizar la visualización de la imagen con el zoom actual"""
        if not self.current_pixmap:
            return
            
        # Escalar imagen
        scaled_pixmap = self.current_pixmap.scaled(
            self.current_pixmap.size() * self.scale_factor,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        
        self.image_label.setPixmap(scaled_pixmap)
        self.image_label.resize(scaled_pixmap.size())
        
        # Actualizar controles
        zoom_percent = int(self.scale_factor * 100)
        self.zoom_label.setText(f"{zoom_percent}%")
        self.zoom_slider.blockSignals(True)  # Evitar recursión
        self.zoom_slider.setValue(zoom_percent)
        self.zoom_slider.blockSignals(False)
        
        # Restaurar fondo normal
        self.image_label.setStyleSheet("""
            QLabel {
                background-color: white;
                border: 1px solid #dddddd;
            }
        """)
        
    def fit_to_window(self):
        """Ajustar imagen al tamaño de la ventana"""
        if not self.current_pixmap:
            return
            
        # Obtener tamaño disponible del scroll area
        available_size = self.scroll_area.viewport().size()
        available_size.setWidth(available_size.width() - 10)  # Margen
        available_size.setHeight(available_size.height() - 10)  # Margen
        
        # Calcular factor de escala para ajustar
        image_size = self.current_pixmap.size()
        scale_w = available_size.width() / image_size.width()
        scale_h = available_size.height() / image_size.height()
        
        # Usar el menor factor para que quepa completa
        self.scale_factor = min(scale_w, scale_h)
        self.scale_factor = max(self.min_scale, min(self.max_scale, self.scale_factor))
        
        self.update_image_display()
        
    def actual_size(self):
        """Mostrar imagen a tamaño real (100%)"""
        if not self.current_pixmap:
            return
            
        self.scale_factor = 1.0
        self.update_image_display()
        
    def zoom_in(self):
        """Aumentar zoom"""
        if not self.current_pixmap:
            return
            
        self.scale_factor = min(self.max_scale, self.scale_factor * 1.25)
        self.update_image_display()
        
    def zoom_out(self):
        """Reducir zoom"""
        if not self.current_pixmap:
            return
            
        self.scale_factor = max(self.min_scale, self.scale_factor * 0.8)
        self.update_image_display()
        
    def on_zoom_slider_changed(self, value):
        """Manejar cambio en el slider de zoom"""
        if not self.current_pixmap:
            return
            
        self.scale_factor = value / 100.0
        self.scale_factor = max(self.min_scale, min(self.max_scale, self.scale_factor))
        self.update_image_display()
        
    def wheelEvent(self, event):
        """Manejar zoom con rueda del mouse"""
        if not self.current_pixmap:
            return
            
        # Solo hacer zoom si se mantiene Ctrl presionado
        if event.modifiers() == Qt.ControlModifier:
            # Calcular factor de zoom basado en el scroll
            zoom_delta = event.angleDelta().y() / 120.0  # Normalizar
            zoom_factor = 1.1 if zoom_delta > 0 else 0.9
            
            new_scale = self.scale_factor * zoom_factor
            new_scale = max(self.min_scale, min(self.max_scale, new_scale))
            
            if new_scale != self.scale_factor:
                self.scale_factor = new_scale
                self.update_image_display()
            
            event.accept()
        else:
            # Pasar evento al scroll area para scroll normal
            super().wheelEvent(event)
            
    def resizeEvent(self, event):
        """Manejar redimensionamiento de la ventana"""
        super().resizeEvent(event)
        
        # Si hay una imagen y el zoom está en modo ajustar, reajustar
        if self.current_pixmap and hasattr(self, '_auto_fit_mode'):
            if self._auto_fit_mode:
                self.fit_to_window()
    
    def set_auto_fit_mode(self, enabled):
        """Establecer si el modo auto-ajuste está activo"""
        self._auto_fit_mode = enabled