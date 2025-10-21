import tkinter as tk
from tkinter import filedialog, messagebox
import os
import re
import math

class ValidadorBatchApp:
    """
    Mini aplicación de escritorio para validar archivos batch de balances contables
    según las especificaciones del Taller No. 5.
    """
    def __init__(self, root):
        self.root = root
        self.root.title("Validador de Balances Batch - Taller 5")
        self.root.geometry("600x450")

        self.filepath = None

        # --- Interfaz Gráfica ---
        
        # Frame principal
        main_frame = tk.Frame(root, padx=15, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Sección de selección de archivo
        file_frame = tk.Frame(main_frame)
        file_frame.pack(fill=tk.X)

        self.btn_select = tk.Button(file_frame, text="Seleccionar Archivo (.txt)", command=self.select_file)
        self.btn_select.pack(side=tk.LEFT, padx=(0, 10))

        self.lbl_filepath = tk.Label(file_frame, text="No se ha seleccionado archivo", fg="gray", anchor="w")
        self.lbl_filepath.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Botón de validación
        self.btn_validate = tk.Button(main_frame, text="Validar Archivo", command=self.run_validation, state="disabled", font=('Helvetica', 10, 'bold'))
        self.btn_validate.pack(pady=10, fill=tk.X)

        # --- Resultados ---
        result_frame = tk.Frame(main_frame)
        result_frame.pack(fill=tk.BOTH, expand=True)
        
        lbl_result = tk.Label(result_frame, text="Resultados de la Validación:", anchor="w")
        lbl_result.pack(fill=tk.X)

        self.txt_results = tk.Text(result_frame, height=18, width=70, wrap=tk.WORD, state="disabled", bg="#f0f0f0")
        self.txt_results.pack(fill=tk.BOTH, expand=True, pady=(5,0))

        # Tags para colores de éxito y error
        self.txt_results.tag_configure("success", foreground="#006400") # Verde oscuro
        self.txt_results.tag_configure("error", foreground="#B22222") # Rojo ladrillo
        self.txt_results.tag_configure("info", foreground="#555555")

    def select_file(self):
        """Abre el diálogo para seleccionar un archivo .txt"""
        filepath = filedialog.askopenfilename(
            title="Seleccionar archivo de balance",
            filetypes=[("Archivos de texto", "*.txt")]
        )
        if filepath:
            self.filepath = filepath
            filename = os.path.basename(filepath)
            self.lbl_filepath.config(text=filename, fg="black")
            self.btn_validate.config(state="normal")
            self.clear_results()

    def run_validation(self):
        """Ejecuta la lógica de validación al presionar el botón"""
        if not self.filepath:
            messagebox.showerror("Error", "Por favor, selecciona un archivo primero.")
            return

        self.clear_results()
        
        try:
            is_valid, message = self.validate_batch_file(self.filepath)
            
            if is_valid:
                self.show_result(message, "success")
            else:
                self.show_result(message, "error")
        except Exception as e:
            self.show_result(f"Error inesperado durante la validación: {str(e)}", "error")

    def clear_results(self):
        """Limpia el cuadro de texto de resultados"""
        self.txt_results.config(state="normal")
        self.txt_results.delete("1.0", tk.END)
        self.txt_results.config(state="disabled")

    def show_result(self, message, tag):
        """Muestra un mensaje en el cuadro de texto con un tag (color)"""
        self.txt_results.config(state="normal")
        self.txt_results.insert(tk.END, message, tag)
        self.txt_results.config(state="disabled")

    def validate_batch_file(self, filepath):
        """
        Lógica central de validación según los requisitos del Taller 5.
        
        """
        filename = os.path.basename(filepath)

        # 1. Validación del Nombre del Archivo [cite: 401-405]
        # Formato: TVWXYBZDDMMAAAA.txt
        # T y B son fijas. Z debe ser 1, 2, 3 o 4.
        # Asumimos VWXY son 4 caracteres alfanuméricos y DDMM... 8 dígitos.
        name_regex = re.compile(r'^T[A-Z0-9]{4}B[1-4][0-9]{8}\.txt$')
        if not name_regex.match(filename):
            return False, f"RECHAZADO: Nombre de archivo incorrecto.\nFormato esperado: 'TVWXYBZDDMMAAAA.txt'\n(Donde Z debe ser 1, 2, 3 o 4) [cite: 402, 404]"

        # Prefijo TVWXY para la cabecera
        file_prefix = filename[0:5] # [cite: 408]

        # Leer el contenido del archivo
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            return False, f"Error al leer el archivo: {str(e)}"

        if not lines:
            return False, "RECHAZADO: El archivo está vacío."

        # 2. Validación de Líneas Vacías al Final [cite: 417-418]
        if not lines[-1].strip():
            return False, "RECHAZADO: La última línea del archivo está vacía. El número de filas útiles no es correcto. [cite: 418]"

        # 3. Validación de la Primera Línea (Cabecera) [cite: 406-412]
        header_line = lines[0].strip()
        header_parts = header_line.split('\t')

        if len(header_parts) != 4:
            return False, f"RECHAZADO: La primera línea no contiene 4 valores separados por tabulador. Se encontraron {len(header_parts)}. [cite: 407]"

        # 3.1. Coincidencia de prefijo
        if header_parts[0] != file_prefix:
            return False, f"RECHAZADO: El primer valor de la cabecera ('{header_parts[0]}') no coincide con el prefijo del archivo ('{file_prefix}'). [cite: 408]"

        # 3.2. Formato de fecha
        if not re.match(r'^\d{2}/\d{2}/\d{4}$', header_parts[1]):
            return False, f"RECHAZADO: La fecha de corte en la cabecera ('{header_parts[1]}') no cumple el formato DD/MM/YYYY. [cite: 409]"

        # 3.3. Número de filas y total (guardar para después)
        try:
            declared_row_count = int(header_parts[2]) # [cite: 410]
        except ValueError:
            return False, f"RECHAZADO: El número de filas declarado en la cabecera ('{header_parts[2]}') no es un número entero. [cite: 410]"
        
        try:
            declared_total_amount = float(header_parts[3]) # [cite: 411]
        except ValueError:
            return False, f"RECHAZADO: El total monetario declarado en la cabecera ('{header_parts[3]}') no es un número. [cite: 411]"

        # 4. Validación de Filas Útiles (Conteo) [cite: 413-416]
        # Filas útiles no vacías, sin contar la primera línea
        useful_lines = [line for line in lines[1:] if line.strip()]
        actual_row_count = len(useful_lines)

        if actual_row_count != declared_row_count:
            return False, f"RECHAZADO: El número de filas declarado en cabecera ({declared_row_count}) no coincide con las filas útiles encontradas ({actual_row_count}). [cite: 415]"

        # 5 y 6. Validación de Separador y Suma de Subtotales [cite: 419-424]
        subtotals = {"1": 0.0, "2": 0.0, "3": 0.0, "4": 0.0, "5": 0.0}
        
        for i, line in enumerate(useful_lines):
            line_num = i + 2 # +1 por índice 0, +1 por cabecera
            line_strip = line.strip()

            # 5. Validación de Separador (Tabulador)
            if '\t' not in line_strip:
                return False, f"RECHAZADO: La línea {line_num} no utiliza tabulador como separador. [cite: 420]"

            parts = line_strip.split('\t')
            
            # Asumimos que la línea debe tener al menos 2 campos (grupo y subtotal)
            if len(parts) < 2:
                return False, f"RECHAZADO: La línea {line_num} tiene menos valores de los esperados. [cite: 421]"

            # 6. Suma de Subtotales
            try:
                group_code = parts[0]
                # Asumimos que el subtotal es el último campo
                subtotal_val = float(parts[-1])
            except ValueError:
                return False, f"RECHAZADO: La línea {line_num} tiene un subtotal que no es numérico ('{parts[-1]}')."
            
            # Acumular solo los 5 grupos principales [cite: 423]
            if group_code in subtotals:
                subtotals[group_code] += subtotal_val

        # 6.1. Comparación final de la suma
        main_groups_sum = sum(subtotals.values())

        # Usar math.isclose para comparar floats de forma segura
        if not math.isclose(main_groups_sum, declared_total_amount):
            msg = f"RECHAZADO: La suma de subtotales ({main_groups_sum:,.2f}) no coincide con el total monetario de la cabecera ({declared_total_amount:,.2f}). [cite: 423]\n\n"
            msg += "--- Detalle de Grupos (1-5) --- [cite: 427]\n"
            for group, total in subtotals.items():
                msg += f"  Grupo {group}: {total:,.2f}\n"
            return False, msg

        # Si todo pasa, el archivo es APROBADO
        msg = f"APROBADO: El archivo '{filename}' se validó correctamente. \n\n"
        msg += f"Total Declarado:   {declared_total_amount:,.2f}\n"
        msg += f"Total Calculado: {main_groups_sum:,.2f}\n"
        msg += f"Filas Declaradas:  {declared_row_count}\n"
        msg += f"Filas Útiles:    {actual_row_count}\n\n"
        msg += "--- Detalle de Grupos (1-5) --- [cite: 427]\n"
        for group, total in subtotals.items():
            msg += f"  Grupo {group}: {total:,.2f}\n"

        return True, msg


# --- Ejecución de la App ---
if __name__ == "__main__":
    root = tk.Tk()
    app = ValidadorBatchApp(root)
    root.mainloop()