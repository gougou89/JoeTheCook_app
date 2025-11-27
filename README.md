# Cookie Cleaner Firefox

Herramienta gráfica para limpiar cookies de Firefox, analizar reputación de dominios y gestionar cookies de forma avanzada.

## Características
- Limpieza de cookies de Firefox por dominio, reputación o selección manual.
- Análisis de reputación de dominios (rápido, completo o sin análisis).
- Filtros por reputación (seguros, desconocidos, todos).
- Selección múltiple y "Check All" global (todas las páginas).
- Ordenar por dominio o reputación (ascendente/descendente).
- Descarga del análisis en CSV o TXT.
- Mensajes de respuesta claros tras cada acción.

## Requisitos
- Python 3.8+
- Firefox instalado
- Paquetes Python:
  - browser-cookie3
  - tkinter (incluido en la mayoría de instalaciones de Python)

Instala dependencias con:
```
pip install browser-cookie3
```

## Uso
1. Activa tu entorno virtual si lo usas:
   ```
   .venv\Scripts\activate  # Windows
   source .venv/bin/activate  # Linux/Mac
   ```
2. Ejecuta la aplicación:
   ```
   python environments/development/cookie_cleaner_gui.py
   ```
3. Sigue la interfaz gráfica para analizar, filtrar, seleccionar y limpiar cookies.

## Funcionalidades principales
- **Análisis rápido/completo:** Analiza reputación de todos los dominios con cookies.
- **Limpieza:** Elimina cookies por reputación, todas o selección manual.
- **Check All:** Selecciona/deselecciona todos los dominios filtrados, incluso en varias páginas.
- **Ordenar:** Haz clic en los encabezados para ordenar por dominio o reputación.
- **Descargar análisis:** Exporta el listado a CSV o TXT.

## Notas
- El análisis de reputación se basa en fuentes externas y puede requerir conexión a internet.
- El historial de reputación se guarda en un CSV versionado.
- El script solo afecta cookies de Firefox del usuario actual.

## Autor
JoeTheCook

---
¿Dudas o sugerencias? ¡Abre un issue o contacta al autor!
