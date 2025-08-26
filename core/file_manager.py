"""
Gestor de archivos e imágenes
"""

import os
import tempfile
from PyQt5.QtGui import QPixmap, QTransform
from PyQt5.QtCore import Qt

class FileManager:
    """Clase para manejar operaciones con archivos de imagen"""
    
    # Extensiones de imagen soportadas
    SUPPORTED_EXTENSIONS = {
        '.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tif', '.gif'
    }
    
    def __init__(self):
        pass
    
    def is_image_file(self, file_path):
        """
        Verificar si un archivo es una imagen soportada
        
        Args:
            file_path (str): Ruta del archivo
            
        Returns:
            bool: True si es una imagen soportada
        """
        if not os.path.isfile(file_path):
            return False
            
        _, ext = os.path.splitext(file_path)
        return ext.lower() in self.SUPPORTED_EXTENSIONS
    
    def load_image(self, file_path):
        """
        Cargar una imagen desde archivo
        
        Args:
            file_path (str): Ruta del archivo de imagen
            
        Returns:
            QPixmap: Imagen cargada o None si hay error
        """
        try:
            if not self.is_image_file(file_path):
                return None
                
            pixmap = QPixmap(file_path)
            
            if pixmap.isNull():
                print(f"Error: No se pudo cargar la imagen {file_path}")
                return None
                
            return pixmap
            
        except Exception as e:
            print(f"Error cargando imagen {file_path}: {str(e)}")
            return None
    
    def rotate_image(self, pixmap, angle):
        """
        Rotar una imagen
        
        Args:
            pixmap (QPixmap): Imagen a rotar
            angle (int): Ángulo de rotación en grados (90, -90, 180, etc.)
            
        Returns:
            QPixmap: Imagen rotada
        """
        if pixmap.isNull():
            return pixmap
            
        try:
            # Crear transformación de rotación
            transform = QTransform()
            transform.rotate(angle)
            
            # Aplicar transformación
            rotated_pixmap = pixmap.transformed(
                transform, 
                Qt.SmoothTransformation
            )
            
            return rotated_pixmap
            
        except Exception as e:
            print(f"Error rotando imagen: {str(e)}")
            return pixmap
    
    def get_image_info(self, file_path):
        """
        Obtener información de una imagen
        
        Args:
            file_path (str): Ruta del archivo
            
        Returns:
            dict: Información de la imagen
        """
        try:
            if not self.is_image_file(file_path):
                return None
                
            # Información del archivo
            file_stats = os.stat(file_path)
            file_size = file_stats.st_size
            
            # Cargar imagen para obtener dimensiones
            pixmap = QPixmap(file_path)
            if pixmap.isNull():
                return None
                
            info = {
                'file_path': file_path,
                'file_name': os.path.basename(file_path),
                'file_size': file_size,
                'file_size_mb': file_size / (1024 * 1024),
                'width': pixmap.width(),
                'height': pixmap.height(),
                'format': os.path.splitext(file_path)[1].lower()
            }
            
            return info
            
        except Exception as e:
            print(f"Error obteniendo información de imagen {file_path}: {str(e)}")
            return None
    
    def save_image(self, pixmap, file_path, quality=95):
        """
        Guardar una imagen
        
        Args:
            pixmap (QPixmap): Imagen a guardar
            file_path (str): Ruta donde guardar
            quality (int): Calidad de compresión (0-100)
            
        Returns:
            bool: True si se guardó exitosamente
        """
        try:
            if pixmap.isNull():
                return False
                
            # Crear directorio si no existe
            directory = os.path.dirname(file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
                
            # Obtener formato del archivo
            _, ext = os.path.splitext(file_path)
            format_name = ext.lower().replace('.', '').upper()
            
            # Mapeo de formatos especiales
            format_mapping = {
                'JPG': 'JPEG',
                'TIF': 'TIFF'
            }
            
            if format_name in format_mapping:
                format_name = format_mapping[format_name]
                
            # Guardar imagen
            success = pixmap.save(file_path, format_name, quality)
            
            if success:
                print(f"Imagen guardada: {file_path}")
            else:
                print(f"Error guardando imagen: {file_path}")
                
            return success
            
        except Exception as e:
            print(f"Error guardando imagen {file_path}: {str(e)}")
            return False
    
    def get_safe_filename(self, filename):
        """
        Obtener un nombre de archivo seguro (sin caracteres problemáticos)
        
        Args:
            filename (str): Nombre original del archivo
            
        Returns:
            str: Nombre de archivo seguro
        """
        # Caracteres no permitidos en nombres de archivo
        invalid_chars = '<>:"/\\|?*'
        
        safe_name = filename
        for char in invalid_chars:
            safe_name = safe_name.replace(char, '_')
            
        # Remover espacios múltiples y al inicio/final
        safe_name = ' '.join(safe_name.split())
        safe_name = safe_name.strip()
        
        # Evitar nombres vacíos
        if not safe_name:
            safe_name = "imagen"
            
        return safe_name
    
    def validate_images_batch(self, file_paths):
        """
        Validar un lote de archivos de imagen
        
        Args:
            file_paths (list): Lista de rutas de archivos
            
        Returns:
            dict: Resultado de la validación
        """
        valid_images = []
        invalid_files = []
        
        for file_path in file_paths:
            if self.is_image_file(file_path):
                # Intentar cargar para verificar que no esté corrupta
                pixmap = self.load_image(file_path)
                if pixmap and not pixmap.isNull():
                    valid_images.append(file_path)
                else:
                    invalid_files.append({
                        'file': file_path, 
                        'error': 'Archivo corrupto o formato no soportado'
                    })
            else:
                invalid_files.append({
                    'file': file_path, 
                    'error': 'Formato de archivo no soportado'
                })
        
        return {
            'valid_images': valid_images,
            'invalid_files': invalid_files,
            'total_valid': len(valid_images),
            'total_invalid': len(invalid_files)
        }

    def save_temp_image(self, pixmap):
        """Guarda un QPixmap en un archivo temporal y devuelve la ruta."""
        try:
            # Crear un archivo temporal con extensión .png
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as temp_file:
                temp_path = temp_file.name
            
            # Guardar el pixmap en la ruta temporal
            if self.save_image(pixmap, temp_path):
                return temp_path
            else:
                # Si falla el guardado, intentar limpiar
                os.remove(temp_path)
                return None
        except Exception as e:
            print(f"Error al crear archivo temporal: {e}")
            return None

    def delete_temp_image(self, file_path):
        """Elimina un archivo temporal."""
        try:
            if file_path and os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Error al eliminar archivo temporal {file_path}: {e}")