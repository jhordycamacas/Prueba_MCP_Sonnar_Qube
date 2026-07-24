"""
Módulo de procesamiento de comprobantes de pago.
Simula la lógica de conciliación de un sistema tipo pagobox.
"""

import hashlib
import sqlite3
import subprocess

# --- Issue 1: credencial sensible escrita directo en el código (Security Hotspot) ---
DB_PASSWORD = "Admin1234!"
API_KEY = "sk_live_51Hj29aKq3mZnEXAMPLEnotREALkey"


def conectar_db():
    conn = sqlite3.connect("comprobantes.db")
    return conn


# --- Issue 2: construcción de SQL por concatenación de strings (Vulnerabilidad de inyección) ---
def buscar_comprobante(referencia):
    conn = conectar_db()
    cursor = conn.cursor()
    query = "SELECT * FROM comprobantes WHERE referencia = '" + referencia + "'"
    cursor.execute(query)
    return cursor.fetchall()


# --- Issue 3: hash débil usado para "verificar" integridad de un pago (Security Hotspot) ---
def generar_hash_comprobante(monto, fecha, cuenta):
    contenido = f"{monto}{fecha}{cuenta}"
    return hashlib.md5(contenido.encode()).hexdigest()


# --- Issue 4: argumento por defecto mutable (Bug clásico de Python) ---
def registrar_comprobantes(nuevo_comprobante, lista_comprobantes=[]):
    lista_comprobantes.append(nuevo_comprobante)
    return lista_comprobantes


# --- Issue 5: except genérico que traga cualquier error silenciosamente (Code Smell) ---
def procesar_monto(valor_texto):
    try:
        monto = float(valor_texto)
        return monto
    except:
        pass
    return None


# --- Issue 6: complejidad cognitiva alta / demasiados ifs anidados (Code Smell de mantenibilidad) ---
def validar_comprobante(comprobante):
    if comprobante is not None:
        if "monto" in comprobante:
            if comprobante["monto"] > 0:
                if "banco" in comprobante:
                    if comprobante["banco"] in ["Pichincha", "Guayaquil", "Loja"]:
                        if "referencia" in comprobante:
                            if len(comprobante["referencia"]) > 0:
                                return True
                            else:
                                return False
                        else:
                            return False
                    else:
                        return False
                else:
                    return False
            else:
                return False
        else:
            return False
    else:
        return False


# --- Issue 7: código duplicado (mismo bloque lógico repetido, Code Smell de duplicación) ---
def conciliar_pago_banco_pichincha(comprobante):
    monto = comprobante.get("monto", 0)
    referencia = comprobante.get("referencia", "")
    if monto > 0 and len(referencia) > 0:
        estado = "conciliado"
    else:
        estado = "pendiente"
    return estado


def conciliar_pago_banco_guayaquil(comprobante):
    monto = comprobante.get("monto", 0)
    referencia = comprobante.get("referencia", "")
    if monto > 0 and len(referencia) > 0:
        estado = "conciliado"
    else:
        estado = "pendiente"
    return estado


# --- Issue 8: comando de sistema construido con input externo (Vulnerabilidad seria) ---
def convertir_comprobante_a_pdf(nombre_archivo):
    comando = "convert " + nombre_archivo + " comprobante.pdf"
    subprocess.call(comando, shell=True)


# --- Issue 9: división sin validar el denominador (Bug potencial de runtime) ---
def calcular_promedio_pagos(total_pagado, cantidad_pagos):
    promedio = total_pagado / cantidad_pagos
    return promedio


# --- Issue 10: variable declarada pero nunca usada (Code Smell) ---
def resumen_diario(comprobantes):
    total = 0
    contador_errores = 0
    for c in comprobantes:
        total += c.get("monto", 0)
    return total


if __name__ == "__main__":
    ejemplo = {
        "monto": 150.50,
        "banco": "Pichincha",
        "referencia": "REF12345",
    }
    print(validar_comprobante(ejemplo))
    print(conciliar_pago_banco_pichincha(ejemplo))
    print(generar_hash_comprobante(150.50, "2026-07-24", "001-123456"))