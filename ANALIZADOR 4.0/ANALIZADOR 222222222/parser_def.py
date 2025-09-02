import ply.yacc as yacc
from lexer_def import tokens
import re  # Para descomponer fórmulas químicas
from sympy import Matrix, lcm

# ---------------------- FUNCIONES AUXILIARES ---------------------- #

# Convierte una molécula tipo 'H2O' o 'C6H12O6' en {'H': 2, 'O': 1}
def descomponer_molecula(formula):
    componentes = re.findall(r'([A-Z][a-z]?)(\d*)', formula)
    resultado = {}
    for simbolo, sub in componentes:
        cantidad = int(sub) if sub else 1
        resultado[simbolo] = resultado.get(simbolo, 0) + cantidad
    return resultado

# Verifica si ambos lados de la ecuación están balanceados
def verificar_balanceo(reactivos, productos):
    def contar(lado):
        total = {}
        for coef, comp in lado:
            for elem, cant in comp.items():
                total[elem] = total.get(elem, 0) + coef * cant
        return total
    return contar(reactivos) == contar(productos)

# Usa álgebra lineal para encontrar coeficientes correctos
def balancear_ecuacion(reactivos, productos):
    from sympy import symbols

    elementos = sorted({elem for lado in (reactivos, productos) for _, comp in lado for elem in comp})
    num_vars = len(reactivos) + len(productos)
    variables = symbols(f'x0:{num_vars}')

    matriz = []
    for elem in elementos:
        fila = []
        for _, comp in reactivos:
            fila.append(comp.get(elem, 0))
        for _, comp in productos:
            fila.append(-comp.get(elem, 0))
        matriz.append(fila)

    M = Matrix(matriz)
    sol = M.nullspace()

    if not sol:
        return None

    coeffs = sol[0]
    mcm = lcm([term.q for term in coeffs])
    enteros = [int(term * mcm) for term in coeffs]

    return enteros[:len(reactivos)], enteros[len(reactivos):]

# ---------------------- GRAMÁTICA ---------------------- #

def p_programa(p):
    "programa : reacciones"
    p[0] = p[1]

def p_reacciones_unica(p):
    "reacciones : instruccion"
    p[0] = [p[1]]

def p_reacciones_multiples(p):
    "reacciones : reacciones instruccion"
    p[0] = p[1] + [p[2]]

def p_instruccion(p):
    "instruccion : reaccion \
                   | balanceo \
                   | estequiometria "
    p[0] = [p[1]]

def p_reaccion(p):
    "reaccion : REACCION EQUAL reactivo ARROW producto"
    p[0] = ('reaccion', p[3], p[5])

def p_balanceo(p):
    "balanceo : BALANCEAR EQUAL reactivo ARROW producto"
    p[0] = ('balancear', p[3], p[5])

def p_reactivo(p):
    'reactivo : REACTIVO'
    p[0] = p[1]

def p_reactivo_bloque(p):
    "reactivo : bloque"
    p[0] = [p[1]]

def p_reactivo_plus(p):
    "reactivo : reactivo PLUS bloque"
    p[0] = p[1] + [p[3]]

def p_producto(p):
    'producto : PRODUCTO'
    p[0] = p[1]

def p_producto_bloque(p):
    "producto : bloque"
    p[0] = [p[1]]

def p_producto_plus(p):
    "producto : producto PLUS bloque"
    p[0] = p[1] + [p[3]]

def p_estequiometria(p):
    "estequiometria : ESTEQUIOMETRIA EQUAL LPAREN reaccion RPAREN"
    p[0] = ('estequiometria', p[4])

# Bloque con coeficiente explícito, ej: 2H2O
def p_bloque_con_coef(p):
    "bloque : NUM MOLECULA"
    p[0] = (p[1], descomponer_molecula(p[2]))

# Bloque sin coeficiente, ej: H2O
def p_bloque_sin_coef(p):
    "bloque : MOLECULA"
    p[0] = (1, descomponer_molecula(p[1]))

def p_error(p):
    if p:
        print(f"[YACC] error sintáctico en '{p.value}' (línea {p.lineno})")
    else:
        print("[YACC] error: fin de entrada inesperado")

# ---------------------- CONSTRUCCIÓN DEL PARSER ---------------------- #

parser = yacc.yacc(start='programa')
