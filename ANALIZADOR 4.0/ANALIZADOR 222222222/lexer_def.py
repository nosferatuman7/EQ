import ply.lex as lex
import re

# ---------------------- LISTAS ---------------------- #

# Conjunto de símbolos químicos válidos (de la tabla periódica)
elementos_quimicos = {
    "H","He","Li","Be","B","C","N","O","F","Ne",
    "Na","Mg","Al","Si","P","S","Cl","Ar",
    "K","Ca","Sc","Ti","V","Cr","Mn","Fe","Co","Ni","Cu","Zn",
    "Ga","Ge","As","Se","Br","Kr",
    "Rb","Sr","Y","Zr","Nb","Mo","Tc","Ru","Rh","Pd","Ag","Cd",
    "In","Sn","Sb","Te","I","Xe",
    "Cs","Ba","Hf","Ta","W","Re","Os","Ir","Pt","Au","Hg",
    "Tl","Pb","Bi"
}

# Diccionario de palabras reservadas del lenguaje, con su tipo de token
palabras_clave = {
    'reaccion': 'REACCION',
    'reactivo': 'REACTIVO',
    'producto': 'PRODUCTO',
    'balancear': 'BALANCEAR',
    'estequiometria': 'ESTEQUIOMETRIA'
}

# Lista de tipos de tokens
tokens = [
    'EQUAL', 'ARROW', 'PLUS',
    'NUM', 'MOLECULA', 'ID',
    'LPAREN', 'RPAREN'
] + list(palabras_clave.values())

# ---------------------- EXPRESIONES REGULARES ---------------------- #

t_EQUAL   = r':'
t_ARROW   = r'='
t_PLUS    = r'\+'
t_LPAREN  = r'\('
t_RPAREN  = r'\)'
t_ignore  = ' \t'

# ---------------------- FUNCIONES DE TOKENS ---------------------- #

def t_NUM(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_MOLECULA(t):
    r'([A-Z][a-z]?\d*)+'
    # Verificar que todos los elementos sean válidos
    componentes = re.findall(r'([A-Z][a-z]?)(\d*)', t.value)
    for elem, _ in componentes:
        if elem.capitalize() not in elementos_quimicos:
            print(f"Error en línea {t.lineno}: elemento '{elem}' no reconocido")
            return None
    return t

def t_ID(t):
    r'[a-zA-Z_][a-zA-Z_0-9]*'
    t.type = palabras_clave.get(t.value.lower(), 'ID')  # Chequear palabras reservadas
    if t.type == 'ID':
        print(f"Error en línea {t.lineno}: identificador no válido '{t.value}'")
        return None
    return t

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

def t_error(t):
    print(f"[LEX] carácter ilegal '{t.value[0]}' (línea {t.lineno})")
    t.lexer.skip(1)

# ---------------------- CONSTRUCCIÓN DEL LEXER ---------------------- #

lexer = lex.lex()
