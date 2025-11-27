import os
import sqlite3
import glob
import shutil

# Ruta por defecto de perfiles de Firefox en Windows
FIREFOX_PROFILE_PATH = os.path.expandvars(r'%APPDATA%\Mozilla\Firefox\Profiles')

def obtener_perfil_firefox():
    perfiles = glob.glob(os.path.join(FIREFOX_PROFILE_PATH, '*'))
    for perfil in perfiles:
        if os.path.exists(os.path.join(perfil, 'cookies.sqlite')):
            return perfil
    return None

def listar_paginas_cookies():
    perfil = obtener_perfil_firefox()
    if not perfil:
        print('No se encontró perfil de Firefox con cookies.')
        return
    db_path = os.path.join(perfil, 'cookies.sqlite')
    # Hacer copia para evitar corrupción si Firefox está abierto
    db_tmp = db_path + '.tmp'
    shutil.copy2(db_path, db_tmp)
    conn = sqlite3.connect(db_tmp)
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT DISTINCT host FROM moz_cookies')
        hosts = cursor.fetchall()
        print('Sitios con cookies en Firefox:')
        for host in hosts:
            print(host[0])
    finally:
        conn.close()
        os.remove(db_tmp)

if __name__ == "__main__":
    listar_paginas_cookies()
