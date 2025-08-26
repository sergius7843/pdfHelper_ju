import cv2
import numpy as np

class ImageProcessor:
    """
    Clase para realizar operaciones avanzadas de procesamiento de imágenes.
    """

    @staticmethod
    def find_document_corners(image_path):
        """
        Encuentra las 4 esquinas de un documento en una imagen.

        Args:
            image_path (str): Ruta de la imagen a procesar.

        Returns:
            np.array: Un array con las 4 esquinas detectadas, o None si no se encuentra.
        """
        try:
            image = cv2.imread(image_path)
            if image is None:
                return None

            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            edged = cv2.Canny(blurred, 75, 200)

            contours, _ = cv2.findContours(edged.copy(), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
            contours = sorted(contours, key=cv2.contourArea, reverse=True)[:5]

            for c in contours:
                peri = cv2.arcLength(c, True)
                approx = cv2.approxPolyDP(c, 0.02 * peri, True)

                if len(approx) == 4:
                    return approx.reshape(4, 2)
            
            return None # No se encontró un contorno de 4 puntos
        except Exception as e:
            print(f"Error en la detección de esquinas: {e}")
            return None

    @staticmethod
    def perspective_transform(image_path, corners):
        """
        Aplica una transformación de perspectiva a una imagen.

        Args:
            image_path (str): Ruta de la imagen original.
            corners (np.array): Las 4 esquinas del documento.

        Returns:
            np.array: La imagen transformada, o None si hay error.
        """
        try:
            image = cv2.imread(image_path)
            if image is None or corners is None or len(corners) != 4:
                return None

            # Ordenar las esquinas: tl, tr, br, bl
            rect = np.zeros((4, 2), dtype="float32")
            s = corners.sum(axis=1)
            rect[0] = corners[np.argmin(s)]
            rect[2] = corners[np.argmax(s)]
            diff = np.diff(corners, axis=1)
            rect[1] = corners[np.argmin(diff)]
            rect[3] = corners[np.argmax(diff)]

            (tl, tr, br, bl) = rect

            # Calcular el ancho y alto de la nueva imagen
            widthA = np.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
            widthB = np.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
            maxWidth = max(int(widthA), int(widthB))

            heightA = np.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
            heightB = np.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
            maxHeight = max(int(heightA), int(heightB))

            # Definir los puntos de destino
            dst = np.array([
                [0, 0],
                [maxWidth - 1, 0],
                [maxWidth - 1, maxHeight - 1],
                [0, maxHeight - 1]], dtype="float32")

            # Calcular la matriz de transformación y aplicarla
            M = cv2.getPerspectiveTransform(rect, dst)
            warped = cv2.warpPerspective(image, M, (maxWidth, maxHeight))

            return warped
        except Exception as e:
            print(f"Error en la transformación de perspectiva: {e}")
            return None

    @staticmethod
    def adjust_brightness_contrast(image, brightness=0, contrast=0):
        """
        Ajusta el brillo y el contraste de una imagen.
        
        Args:
            image (np.array): La imagen a ajustar (en formato BGR de OpenCV).
            brightness (int): Ajuste de brillo (-127 a 127).
            contrast (int): Ajuste de contraste (-127 a 127).

        Returns:
            np.array: La imagen ajustada.
        """
        if brightness != 0:
            if brightness > 0:
                shadow = brightness
                highlight = 255
            else:
                shadow = 0
                highlight = 255 + brightness
            alpha_b = (highlight - shadow) / 255
            gamma_b = shadow
            buf = cv2.addWeighted(image, alpha_b, image, 0, gamma_b)
        else:
            buf = image.copy()

        if contrast != 0:
            f = 131 * (contrast + 127) / (127 * (131 - contrast))
            alpha_c = f
            gamma_c = 127 * (1 - f)
            buf = cv2.addWeighted(buf, alpha_c, buf, 0, gamma_c)

        return buf
