"""
Módulo para la generación de archivos PDF a partir de imágenes.
"""

import os
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import letter

class PDFGenerator:
    """
    Clase para generar PDFs a partir de imágenes.
    """
    @staticmethod
    def create_pdf_from_images(image_paths, output_pdf_path):
        """
        Crea un archivo PDF a partir de una lista de rutas de imágenes.

        Args:
            image_paths (list): Lista de rutas a las imágenes.
            output_pdf_path (str): Ruta donde se guardará el PDF de salida.
        
        Returns:
            bool: True si el PDF se creó con éxito, False en caso contrario.
        """
        if not image_paths:
            return False

        try:
            # Usar las dimensiones de la primera imagen para el tamaño del PDF
            with Image.open(image_paths[0]) as img:
                width, height = img.size
            
            c = canvas.Canvas(output_pdf_path, pagesize=(width, height))
            
            for image_path in image_paths:
                # Para cada imagen, si sus dimensiones son diferentes,
                # se ajusta el tamaño de la página actual.
                with Image.open(image_path) as img:
                    img_width, img_height = img.size
                
                c.setPageSize((img_width, img_height))
                
                # Dibujar la imagen ajustada a la página
                c.drawImage(image_path, 0, 0, width=img_width, height=img_height)
                
                # Añadir una nueva página para la siguiente imagen (si hay más)
                c.showPage()
            
            c.save()
            return True
            
        except Exception as e:
            print(f"Error al generar el PDF: {e}")
            return False
