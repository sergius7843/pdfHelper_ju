#!/usr/bin/env python3
"""
Document Scanner - Aplicación para digitalizar documentos
Punto de entrada principal
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt

# Añadir el directorio actual al path para imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ui.main_window import MainWindow

def main():
    """Función principal de la aplicación"""
    app = QApplication(sys.argv)
    
    # Configuraciones globales de la aplicación
    app.setApplicationName("Document Scanner")
    app.setApplicationVersion("1.0")
    app.setOrganizationName("DocumentScanner")
    
    # Configurar atributos de alta DPI
    app.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    app.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    # Crear y mostrar ventana principal
    window = MainWindow()
    window.show()
    
    # Ejecutar aplicación
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()