import tkinter as tk
from tkinter import scrolledtext
from tkinter import ttk
from lexer_def import lexer
from parser_def import parser, verificar_balanceo, balancear_ecuacion

# ---------------------- FUNCIONES AUXILIARES ---------------------- #

def ejecutar_lexer():
    """
    Toma el código del editor, genera tokens y los 
    muestra en la tabla de símbolos.
    """
    codigo = editor_text.get("1.0", tk.END)
    lexer.lineno = 1
    lexer.input(codigo)

    # Limpiar la tabla de símbolos antes de llenarla
    for fila in symbol_tree.get_children():
        symbol_tree.delete(fila)

    # Recorremos cada token y lo insertamos en la tabla
    while True:
        token = lexer.token()
        if not token:
            break
        symbol_tree.insert("", tk.END, values=(token.type, token.value, token.lineno))

def ejecutar_parser():
    """
    Toma el código del editor y lanza el parser. 
    Muestra el resultado en el área de salida de texto,
    procesando cada instrucción (reaccion, balancear, estequiometria).
    """
    codigo = editor_text.get("1.0", tk.END)
    lexer.lineno = 1
    salida_text.delete("1.0", tk.END)

    try:
        resultado = parser.parse(codigo, lexer=lexer)

        if not resultado:
            salida_text.insert(tk.END, "No se encontraron instrucciones válidas o hubo errores sintácticos.\n")
            return

        # resultado es una lista de listas (cada elemento es [ (tipo, ...) ])
        for elemento in resultado:
            # Aplanamos: si viene como [tuple], tomamos elemento[0]; si ya es tuple, lo usamos directamente.
            if isinstance(elemento, list) and len(elemento) == 1 and isinstance(elemento[0], tuple):
                instr = elemento[0]
            else:
                instr = elemento

            tipo_instr = instr[0]

            # 1) Mostramos el AST (la tupla completa) de la instrucción
            salida_text.insert(tk.END, f"Instrucción detectada: {instr}\n")

            # 2) Según el tipo, aplicamos balanceo o estequiometría
            if tipo_instr == 'balancear':
                reactivos, productos = instr[1], instr[2]
                # Verificamos si ya está balanceada
                if verificar_balanceo(reactivos, productos):
                    salida_text.insert(tk.END, " → La ecuación ya está balanceada.\n\n")
                else:
                    res = balancear_ecuacion(reactivos, productos)
                    if res:
                        coef_reac, coef_prod = res
                        # Formateamos la ecuación balanceada sugerida
                        def formatear(lado, coeficientes):
                            partes = []
                            for c, (coef_ant, comp) in zip(coeficientes, lado):
                                molecula_str = ''.join(f"{elem}{n}" for elem, n in comp.items())
                                partes.append(f"{c}{molecula_str}")
                            return ' + '.join(partes)

                        eq_balanceada = (
                            formatear(reactivos, coef_reac)
                            + " = "
                            + formatear(productos, coef_prod)
                        )
                        salida_text.insert(tk.END, " → Ecuación no balanceada.\n")
                        salida_text.insert(tk.END, f"   Sugerencia balanceada: {eq_balanceada}\n\n")
                    else:
                        salida_text.insert(tk.END, " → No se pudo balancear la ecuación.\n\n")

            elif tipo_instr == 'estequiometria':
                # instr[1] es la tupla interna ('reaccion', reactivos, productos)
                inner = instr[1]
                if isinstance(inner, tuple) and inner[0] == 'reaccion':
                    reactivos, productos = inner[1], inner[2]
                    salida_text.insert(tk.END, " → Dentro de ESTEQUIOMETRIA se encontró una REACCION:\n")
                    salida_text.insert(tk.END, f"   Reacción interna: {inner}\n")
                    # Aplicamos balance (igual que en 'balancear')
                    if verificar_balanceo(reactivos, productos):
                        salida_text.insert(tk.END, "   La ecuación interna ya está balanceada.\n\n")
                    else:
                        res = balancear_ecuacion(reactivos, productos)
                        if res:
                            coef_reac, coef_prod = res
                            def formatear(lado, coeficientes):
                                partes = []
                                for c, (coef_ant, comp) in zip(coeficientes, lado):
                                    molecula_str = ''.join(f"{elem}{n}" for elem, n in comp.items())
                                    partes.append(f"{c}{molecula_str}")
                                return ' + '.join(partes)

                            eq_balanceada = (
                                formatear(reactivos, coef_reac)
                                + " = "
                                + formatear(productos, coef_prod)
                            )
                            salida_text.insert(tk.END, "   Ecuación interna no balanceada.\n")
                            salida_text.insert(tk.END, f"   Sugerencia balanceada: {eq_balanceada}\n\n")
                        else:
                            salida_text.insert(tk.END, "   No se pudo balancear la reacción interna.\n\n")
                else:
                    salida_text.insert(tk.END, " → Error: instrucción de ESTEQUIOMETRIA mal formada.\n\n")

            elif tipo_instr == 'reaccion':
                reactivos, productos = instr[1], instr[2]
                # Solo imprimimos la reacción; no forzamos a balancear
                salida_text.insert(tk.END, f" → (Reacción pura) Reactivos: {reactivos}, Productos: {productos}\n\n")

            else:
                salida_text.insert(tk.END, " → Tipo de instrucción desconocido; no se realiza ninguna operación adicional.\n\n")

    except Exception as e:
        salida_text.insert(tk.END, f"Error durante el análisis sintáctico/executivo: {e}\n")

def actualizar_lineas(event=None):
    """
    Actualiza los números de línea en la columna izquierda.
    """
    lineas_text.config(state='normal')
    lineas_text.delete('1.0', tk.END)
    total_lineas = int(editor_text.index('end-1c').split('.')[0])
    lineas = '\n'.join(str(i) for i in range(1, total_lineas + 1))
    lineas_text.insert('1.0', lineas)
    lineas_text.config(state='disabled')

def actualizar_en_tiempo_real(event=None):
    """
    Llamado cuando se escribe o se mueve el cursor para 
    refrescar la numeración de líneas.
    """
    actualizar_lineas()

# -------------------- INTERFAZ DE USUARIO -------------------- #

ventana = tk.Tk()
ventana.title("Editor – Lenguaje Químico (Reacciones, Balance, Estequiometría)")
ventana.geometry("1200x800")

# FRAME PRINCIPAL
frame_editor = tk.Frame(ventana)
frame_editor.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

# ------------------ Columna de números de línea ------------------ #

lineas_text = tk.Text(frame_editor, width=4, padx=4, takefocus=0, border=0,
                      background='#eee', state='disabled', wrap='none')
lineas_text.pack(side=tk.LEFT, fill=tk.Y)

# ------------------ Área de edición de código -------------------- #

editor_text = scrolledtext.ScrolledText(frame_editor, width=100, height=20,
                                        font=("Consolas", 10), wrap='none')
editor_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# Botones de acción
btn_frame = tk.Frame(ventana)
btn_frame.pack(pady=5)

btn_lexer = tk.Button(btn_frame, text="Ver tokens", command=ejecutar_lexer, bg="lightblue")
btn_lexer.pack(side=tk.LEFT, padx=5)

btn_parser = tk.Button(btn_frame, text="Procesar todas las instrucciones", command=ejecutar_parser, bg="lightgreen")
btn_parser.pack(side=tk.LEFT, padx=5)

# ------------------ Área de resultados y tabla de símbolos ------------------ #

contenedor_resultados = ttk.PanedWindow(ventana, orient=tk.HORIZONTAL)
contenedor_resultados.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

# ----------- Panel de salida de texto (parser) ----------- #
salida_frame = tk.Frame(contenedor_resultados)
contenedor_resultados.add(salida_frame, weight=3)

label_salida = tk.Label(salida_frame, text="Salida (AST + Operaciones):")
label_salida.pack(anchor='w')

salida_text = scrolledtext.ScrolledText(salida_frame, width=60, height=20,
                                        font=("Consolas", 10), fg="white", bg="black")
salida_text.pack(fill=tk.BOTH, expand=True)

# ----------- Panel de tabla de símbolos (lexer) ----------- #
symbol_frame = tk.Frame(contenedor_resultados)
contenedor_resultados.add(symbol_frame, weight=2)

label_symbol = tk.Label(symbol_frame, text="Tabla de Símbolos (tokens):")
label_symbol.pack(anchor='w')

symbol_tree = ttk.Treeview(symbol_frame, columns=("Tipo", "Valor", "Línea"), show="headings")
symbol_tree.heading("Tipo", text="Tipo")
symbol_tree.heading("Valor", text="Valor")
symbol_tree.heading("Línea", text="Línea")
symbol_tree.column("Tipo", width=100, anchor='center')
symbol_tree.column("Valor", width=200, anchor='center')
symbol_tree.column("Línea", width=60, anchor='center')
symbol_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

symbol_scroll = ttk.Scrollbar(symbol_frame, orient=tk.VERTICAL, command=symbol_tree.yview)
symbol_tree.configure(yscrollcommand=symbol_scroll.set)
symbol_scroll.pack(side=tk.LEFT, fill=tk.Y)

# ------------------ Bindings para numeración de líneas ------------------ #
editor_text.bind('<Any-KeyPress>', actualizar_lineas)
editor_text.bind('<KeyRelease>', actualizar_en_tiempo_real)
editor_text.bind('<MouseWheel>', actualizar_lineas)

# Inicializar numeración
actualizar_lineas()

# ------------------ Iniciar ventana principal ------------------ #
ventana.mainloop()
