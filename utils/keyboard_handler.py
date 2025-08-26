"""
Manejador de atajos de teclado para la aplicación
"""

from PyQt5.QtWidgets import QShortcut
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QKeySequence

class KeyboardHandler:
    """Clase para manejar atajos de teclado de forma centralizada"""
    
    def __init__(self, parent_widget):
        self.parent = parent_widget
        self.shortcuts = {}
        
    def add_shortcut(self, key_sequence, callback, context=None):
        """
        Agregar un atajo de teclado
        
        Args:
            key_sequence: QKeySequence o string del atajo
            callback: Función a ejecutar
            context: Contexto donde aplicar el atajo (opcional)
        """
        if isinstance(key_sequence, str):
            key_sequence = QKeySequence(key_sequence)
            
        shortcut = QShortcut(key_sequence, self.parent)
        shortcut.activated.connect(callback)
        
        # Configurar contexto si se especifica
        if context:
            shortcut.setContext(context)
        else:
            shortcut.setContext(Qt.ApplicationShortcut)
            
        # Almacenar referencia
        shortcut_key = key_sequence.toString()
        self.shortcuts[shortcut_key] = shortcut
        
        return shortcut
    
    def remove_shortcut(self, key_sequence):
        """Remover un atajo de teclado"""
        if isinstance(key_sequence, str):
            key_sequence = QKeySequence(key_sequence)
            
        shortcut_key = key_sequence.toString()
        
        if shortcut_key in self.shortcuts:
            shortcut = self.shortcuts[shortcut_key]
            shortcut.setEnabled(False)
            del self.shortcuts[shortcut_key]
    
    def enable_shortcut(self, key_sequence, enabled=True):
        """Habilitar/deshabilitar un atajo específico"""
        if isinstance(key_sequence, str):
            key_sequence = QKeySequence(key_sequence)
            
        shortcut_key = key_sequence.toString()
        
        if shortcut_key in self.shortcuts:
            self.shortcuts[shortcut_key].setEnabled(enabled)
    
    def get_shortcuts_info(self):
        """Obtener información de todos los atajos registrados"""
        info = []
        for key, shortcut in self.shortcuts.items():
            info.append({
                'key': key,
                'enabled': shortcut.isEnabled(),
                'context': shortcut.context()
            })
        return info