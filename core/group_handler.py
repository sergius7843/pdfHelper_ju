"""
Manejador para la lógica de agrupamiento de imágenes
"""

class GroupHandler:
    """
    Gestiona la agrupación de elementos.
    Opera sobre índices de una lista plana de imágenes.
    """
    def __init__(self):
        # `items` es una lista de listas. Cada sublista es un grupo.
        # Las sublistas contienen los índices de las imágenes originales.
        # Ejemplo: [[0], [1, 2], [3]]
        self.items = []

    def group_items(self, list_indices):
        """
        Agrupa los elementos de la lista principal en las posiciones dadas.
        `list_indices` son los índices de la lista de la UI (que corresponden a `self.items`).
        """
        if not list_indices or len(list_indices) < 2:
            return

        list_indices.sort(reverse=True)
        
        new_group_indices = []
        for list_index in list_indices:
            # Sacar el grupo de la lista y extender el nuevo grupo con sus índices
            original_indices = self.items.pop(list_index)
            new_group_indices.extend(original_indices)
        
        new_group_indices.sort()
        
        # Insertar el nuevo grupo en la posición del primer elemento del grupo original
        self.items.insert(list_indices[-1], new_group_indices)

    def ungroup_item(self, list_index):
        """
        Desagrupa un elemento en la posición dada.
        El elemento debe ser un grupo (contener más de un índice).
        """
        if not (0 <= list_index < len(self.items)):
            return

        group_to_ungroup = self.items.pop(list_index)
        
        # Cada índice original en el grupo se convierte en un nuevo elemento (grupo de 1)
        new_items = [[original_index] for original_index in group_to_ungroup]
        
        # Insertar los nuevos elementos en la posición del grupo original
        for i, new_item in enumerate(new_items):
            self.items.insert(list_index + i, new_item)

    def is_group(self, list_index):
        """
        Comprueba si el elemento en una posición dada es un grupo.
        """
        if 0 <= list_index < len(self.items):
            return len(self.items[list_index]) > 1
        return False
