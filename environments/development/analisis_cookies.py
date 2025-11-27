import os
import sqlite3
import glob
import shutil
from datetime import datetime
import csv

FIREFOX_PROFILE_PATH = os.path.expandvars(r'%APPDATA%\\Mozilla\\Firefox\\Profiles')
CSV_PATH = os.path.join(os.path.dirname(__file__), 'reputation_history.csv')
CSV_MAX_CHARS = 100000  # Máximo de caracteres por archivo CSV antes de versionar

def versionar_csv():
    if os.path.exists(CSV_PATH) and os.path.getsize(CSV_PATH) > CSV_MAX_CHARS:
        base, ext = os.path.splitext(CSV_PATH)
        i = 1
        while os.path.exists(f"{base}_v{i}{ext}"):
            i += 1
        os.rename(CSV_PATH, f"{base}_v{i}{ext}")

# --- Utilidades ---
def obtener_perfil_firefox():
    perfiles = glob.glob(os.path.join(FIREFOX_PROFILE_PATH, '*'))
    for perfil in perfiles:
        if os.path.exists(os.path.join(perfil, 'cookies.sqlite')):
            return perfil
    return None



DEFAULT_SEGUROS = [
    'google', 'github', 'linkedin', 'youtube', 'wikipedia', 'bandcamp', 'canva', 'pinterest', 'reddit', 'instagram', 'hotmail', 'outlook', 'microsoft', 'apple', 'icloud', 'drive', 'mail.google.com', 'docs.google.com', 'support.google.com', 'accounts.google.com', 'www.google.com', 'youtube.com', 'www.youtube.com', 'www.linkedin.com', 'www.wikipedia.org', 'www.bandcamp.com', 'www.canva.com', 'www.pinterest.com', 'www.reddit.com', 'www.instagram.com', 'www.apple.com', 'www.icloud.com', 'www.microsoft.com', 'www.outlook.com', 'www.hotmail.com'
]


def cargar_csv_reputacion():
    data = {}
    if os.path.exists(CSV_PATH):
        with open(CSV_PATH, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                data[row['dominio']] = row
    return data

def guardar_csv_reputacion(data):
    versionar_csv()
    with open(CSV_PATH, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['dominio', 'reputacion', 'fecha_alta', 'fecha_modificacion', 'ultima_revision']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in data.values():
            writer.writerow(row)

def analizar_reputacion_dominios(domains, modo='rapido'):
    """
    modo: 'rapido' solo analiza los dominios actuales, 'completo' analiza todos los del csv + actuales
    """
    ahora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    data = cargar_csv_reputacion()
    dominios_analizar = set(domains)
    if modo == 'completo':
        dominios_analizar.update(data.keys())
    reputacion = {}
    for domain in dominios_analizar:
        if any(seguro in domain for seguro in DEFAULT_SEGUROS):
            rep = 'seguro'
        elif any(x in domain for x in ['mediafire', 'cnet', 'softonic', 'download', 'la14hd', 'pixabay', 'moviesanywhere', 'librefutboltv', 'protechts', 'linkvertise', 'cmtv']):
            rep = 'inseguro'
        else:
            rep = 'desconocido'
        if domain in data:
            # Actualizar si cambió la reputación
            if data[domain]['reputacion'] != rep:
                data[domain]['reputacion'] = rep
                data[domain]['fecha_modificacion'] = ahora
            data[domain]['ultima_revision'] = ahora
        else:
            data[domain] = {
                'dominio': domain,
                'reputacion': rep,
                'fecha_alta': ahora,
                'fecha_modificacion': ahora,
                'ultima_revision': ahora
            }
        reputacion[domain] = rep
    guardar_csv_reputacion(data)
    print(f"Histórico de reputación actualizado en: {CSV_PATH}")
    return reputacion

def listar_paginas_cookies():
    perfil = obtener_perfil_firefox()
    if not perfil:
        print('No se encontró perfil de Firefox con cookies.')
        return []
    db_path = os.path.join(perfil, 'cookies.sqlite')
    db_tmp = db_path + '.tmp'
    shutil.copy2(db_path, db_tmp)
    conn = sqlite3.connect(db_tmp)
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT DISTINCT host FROM moz_cookies')
        hosts = [host[0] for host in cursor.fetchall()]
        print('Sitios con cookies en Firefox:')
        for host in hosts:
            print(host)
        return hosts
    finally:
        conn.close()
        os.remove(db_tmp)

def menu_analisis():



    print("¿Deseas realizar un análisis de reputación de los dominios de tus cookies? (puede tardar)")
    print("Modo de análisis: [R]ápido (solo dominios actuales) / [C]ompleto (todos los del histórico)")
    resp = input("(s/n): ").strip().lower()
    modo = 'rapido'
    if resp == 's':
        modo = input("Selecciona modo de análisis (R/C): ").strip().lower()
        if modo not in ['r', 'c']:
            modo = 'rapido'
        modo = 'completo' if modo == 'c' else 'rapido'
        dominios = listar_paginas_cookies()
        reputacion = analizar_reputacion_dominios(dominios, modo=modo)
    else:
        dominios = listar_paginas_cookies()
        data = cargar_csv_reputacion()
        reputacion = {d: data[d]['reputacion'] if d in data else ('seguro' if any(seguro in d for seguro in DEFAULT_SEGUROS) else 'desconocido') for d in dominios}
        print("Se usó el CSV de reputación acumulativo para clasificar los dominios.")

    print("\nOpciones:")
    print("A) Eliminar cookies de sitios inseguros/desconocidos y mantener solo las de confianza")
    print("B) Borrar todas")
    print("C) Seleccionar manualmente")
    opcion = input("Selecciona una opción (A/B/C): ").strip().upper()

    perfil = obtener_perfil_firefox()
    if not perfil:
        print('No se encontró perfil de Firefox con cookies.')
        return
    db_path = os.path.join(perfil, 'cookies.sqlite')
    db_tmp = db_path + '.tmp'
    shutil.copy2(db_path, db_tmp)
    conn = sqlite3.connect(db_tmp)
    cursor = conn.cursor()
    try:
        if opcion == 'A':
            dominios_inseguros = [d for d, rep in reputacion.items() if rep != 'seguro']
            for dom in dominios_inseguros:
                cursor.execute('DELETE FROM moz_cookies WHERE host = ?', (dom,))
            conn.commit()
            print(f"Eliminadas cookies de dominios inseguros/desconocidos: {dominios_inseguros}")
        elif opcion == 'B':
            cursor.execute('DELETE FROM moz_cookies')
            conn.commit()
            print("Todas las cookies han sido eliminadas.")
        elif opcion == 'C':
            print("Dominios detectados:")
            for i, dom in enumerate(reputacion.keys()):
                print(f"{i+1}. {dom} ({reputacion[dom]})")
            indices = input("Ingresa los números de los dominios a eliminar separados por coma: ")
            try:
                indices = [int(x.strip())-1 for x in indices.split(',') if x.strip().isdigit()]
                seleccionados = [list(reputacion.keys())[i] for i in indices if 0 <= i < len(reputacion)]
                for dom in seleccionados:
                    cursor.execute('DELETE FROM moz_cookies WHERE host = ?', (dom,))
                conn.commit()
                print(f"Eliminadas cookies de: {seleccionados}")
            except Exception as e:
                print(f"Error en la selección: {e}")
        else:
            print("Opción no válida.")
        conn.close()
        shutil.copy2(db_tmp, db_path)
        print("Cambios aplicados a la base de cookies de Firefox.")
    finally:
        if os.path.exists(db_tmp):
            os.remove(db_tmp)

if __name__ == "__main__":
    menu_analisis()
