import tkinter as tk
from tkinter import messagebox, ttk
from analisis_cookies import listar_paginas_cookies, analizar_reputacion_dominios, cargar_csv_reputacion, DEFAULT_SEGUROS



class CookieCleanerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cookie Cleaner Firefox")
        self.geometry("900x600")
        self.minsize(700, 400)
        self.resizable(True, True)
        self.domains = []
        self.reputacion = {}
        self.filtro = tk.StringVar(value="todos")
        self.check_vars = []
        self.check_all_var = tk.BooleanVar(value=False)
        self.pagina = 0
        self.items_por_pagina = 20
        self.titulo_analisis = tk.StringVar(value="")

        self.main_frame = tk.Frame(self)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        self.show_main_menu()

    def clear_main_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def show_main_menu(self):
        self.clear_main_frame()
        label = tk.Label(self.main_frame, text="Limpieza y análisis de cookies de Firefox", font=("Arial", 18, "bold"))
        label.pack(pady=30)
        btns = tk.Frame(self.main_frame)
        btns.pack(pady=40)
        self.round_button(btns, "Análisis rápido", lambda: self.start_analysis('rapido'), width=20).pack(pady=10)
        self.round_button(btns, "Análisis completo", lambda: self.start_analysis('completo'), width=20).pack(pady=10)
        self.round_button(btns, "No realizar análisis", lambda: self.start_analysis('ninguno'), width=20).pack(pady=10)

    def start_analysis(self, modo):
        self.clear_main_frame()
        if modo == 'ninguno':
            self.titulo_analisis.set("Sin análisis de reputación")
            self.domains = listar_paginas_cookies()
            data = cargar_csv_reputacion()
            self.reputacion = {d: data[d]['reputacion'] if d in data else ('seguro' if any(seguro in d for seguro in DEFAULT_SEGUROS) else 'desconocido') for d in self.domains}
        else:
            self.titulo_analisis.set(f"Análisis {'completo' if modo == 'completo' else 'rápido'} de reputación")
            self.domains = listar_paginas_cookies()
            self.reputacion = analizar_reputacion_dominios(self.domains, modo=modo)
        self.pagina = 0
        self.show_limpieza_menu()

    def show_limpieza_menu(self):
        self.clear_main_frame()
        tk.Label(self.main_frame, text=self.titulo_analisis.get(), font=("Arial", 15, "bold"), anchor="center").pack(pady=10)
        btns = tk.Frame(self.main_frame)
        btns.pack(pady=10)
        self.round_button(btns, "Limpiar todo", lambda: self.eliminar_cookies(self.domains), width=18).pack(side=tk.LEFT, padx=10)
        self.round_button(btns, "Limpiar desconocidas", lambda: self.eliminar_cookies([d for d, rep in self.reputacion.items() if rep != 'seguro']), width=18).pack(side=tk.LEFT, padx=10)
        self.round_button(btns, "Elegir sitios a limpiar", self.seleccion_manual, width=18).pack(side=tk.LEFT, padx=10)

    def round_button(self, parent, text, command, width=15):
        btn = tk.Button(parent, text=text, command=command, font=("Arial", 11), width=width, relief="groove", bd=2, bg="#e0e0e0", activebackground="#b0b0b0")
        btn.configure(highlightbackground="#b0b0b0", highlightthickness=1)
        return btn

    def round_button(self, parent, text, command, width=15):
        btn = tk.Button(parent, text=text, command=command, font=("Arial", 11), width=width, relief="groove", bd=2, bg="#e0e0e0", activebackground="#b0b0b0")
        btn.configure(highlightbackground="#b0b0b0", highlightthickness=1)
        return btn

    def set_filtro(self, valor):
        self.filtro.set(valor)
        self.mostrar_dominios()
        self.response_label.config(text=f"Filtro aplicado: {valor}", fg="blue")

    def analizar_reputacion(self):
        def set_response(msg, color="green"):
            self.response_label.config(text=msg, fg=color)
        win = tk.Toplevel(self)
        win.title("Modo de análisis")
        win.geometry("350x180")
        win.resizable(False, False)
        tk.Label(win, text="¿Qué modo de análisis deseas?", font=("Arial", 12)).pack(pady=10)
        def run(modo):
            win.destroy()
            self.domains = listar_paginas_cookies()
            self.reputacion = analizar_reputacion_dominios(self.domains, modo=modo)
            set_response(f"Análisis de reputación realizado en modo {modo}.")
            self.mostrar_dominios()
        self.round_button(win, "Rápido (actuales)", lambda: run('rapido')).pack(pady=8)
        self.round_button(win, "Completo (histórico)", lambda: run('completo')).pack(pady=8)

    def opciones_limpieza(self):
        def set_response(msg, color="green"):
            self.response_label.config(text=msg, fg=color)
        if not self.domains:
            self.domains = listar_paginas_cookies()
        data = cargar_csv_reputacion()
        self.reputacion = {d: data[d]['reputacion'] if d in data else ('seguro' if any(seguro in d for seguro in DEFAULT_SEGUROS) else 'desconocido') for d in self.domains}
        self.mostrar_dominios()
        win = tk.Toplevel(self)
        win.title("Opciones de limpieza")
        win.geometry("400x220")
        win.resizable(False, False)
        tk.Label(win, text="¿Qué acción deseas realizar?", font=("Arial", 12)).pack(pady=10)
        self.round_button(win, "Eliminar cookies inseguras/desconocidas", lambda: [win.destroy(), self.eliminar_cookies([d for d, rep in self.reputacion.items() if rep != 'seguro'])]).pack(pady=8)
        self.round_button(win, "Borrar todas las cookies", lambda: [win.destroy(), self.eliminar_cookies(self.domains)]).pack(pady=8)
        self.round_button(win, "Seleccionar manualmente", lambda: [win.destroy(), self.seleccion_manual()]).pack(pady=8)


    def mostrar_dominios(self, parent, dominios, paginado=True):
        # parent: frame donde se dibuja
        # dominios: lista de dominios a mostrar
        # paginado: si True, muestra controles de paginado
        for widget in parent.winfo_children():
            widget.destroy()
        self.check_vars = []
        # Filtros
        filtro_frame = tk.Frame(parent)
        filtro_frame.pack(pady=5)
        tk.Label(filtro_frame, text="Filtrar por:", font=("Arial", 11)).pack(side=tk.LEFT)
        self.round_button(filtro_frame, "Todos", lambda: self.set_filtro("todos", parent, dominios), width=10).pack(side=tk.LEFT, padx=3)
        self.round_button(filtro_frame, "Seguros", lambda: self.set_filtro("seguro", parent, dominios), width=10).pack(side=tk.LEFT, padx=3)
        self.round_button(filtro_frame, "Desconocidos", lambda: self.set_filtro("desconocido", parent, dominios), width=13).pack(side=tk.LEFT, padx=3)

        # Scrollable area
        canvas = tk.Canvas(parent)
        scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas)
        scroll_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set, height=350)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Paginado
        filtro = self.filtro.get()
        dominios_filtrados = [d for d in dominios if filtro == "todos" or self.reputacion.get(d, 'desconocido') == filtro]
        total = len(dominios_filtrados)
        start = self.pagina * self.items_por_pagina
        end = start + self.items_por_pagina
        page_items = dominios_filtrados[start:end]

        # Header
        header = tk.Frame(scroll_frame)
        header.pack(fill=tk.X)
        tk.Label(header, text="Check", width=6, font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        tk.Label(header, text="Dominio", width=50, anchor="w", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        tk.Label(header, text="Reputación", width=15, anchor="w", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        check_all = tk.Checkbutton(header, variable=self.check_all_var, command=lambda: self.toggle_check_all(page_items))
        check_all.pack(side=tk.LEFT, padx=5)
        tk.Label(header, text="Check All", font=("Arial", 10)).pack(side=tk.LEFT)

        for d in page_items:
            var = tk.BooleanVar()
            self.check_vars.append((d, var))
            row = tk.Frame(scroll_frame)
            row.pack(fill=tk.X, pady=1)
            tk.Checkbutton(row, variable=var).pack(side=tk.LEFT, padx=5)
            tk.Label(row, text=d, width=50, anchor="w").pack(side=tk.LEFT)
            tk.Label(row, text=self.reputacion.get(d, 'desconocido'), width=15, anchor="w").pack(side=tk.LEFT)

        # Paginado controles
        if paginado:
            pag_frame = tk.Frame(parent)
            pag_frame.pack(pady=5)
            total_pages = max(1, (total + self.items_por_pagina - 1) // self.items_por_pagina)
            tk.Label(pag_frame, text=f"Página {self.pagina+1} de {total_pages}", font=("Arial", 10)).pack(side=tk.LEFT, padx=10)
            if self.pagina > 0:
                self.round_button(pag_frame, "Anterior", lambda: self.cambiar_pagina(-1, parent, dominios), width=10).pack(side=tk.LEFT, padx=5)
            if self.pagina < total_pages - 1:
                self.round_button(pag_frame, "Siguiente", lambda: self.cambiar_pagina(1, parent, dominios), width=10).pack(side=tk.LEFT, padx=5)

    def set_filtro(self, valor, parent=None, dominios=None):
        self.filtro.set(valor)
        if parent and dominios:
            self.mostrar_dominios(parent, dominios)

    def cambiar_pagina(self, delta, parent, dominios):
        self.pagina += delta
        self.mostrar_dominios(parent, dominios)

    def toggle_check_all(self):
        value = self.check_all_var.get()
        for _, var in self.check_vars:
            var.set(value)

    def eliminar_cookies(self, dominios_a_borrar):
        import sqlite3, shutil
        from analisis_cookies import obtener_perfil_firefox
        perfil = obtener_perfil_firefox()
        if not perfil:
            self.response_label.config(text="No se encontró perfil de Firefox con cookies.", fg="red")
            return
        db_path = os.path.join(perfil, 'cookies.sqlite')
        db_tmp = db_path + '.tmp'
        shutil.copy2(db_path, db_tmp)
        conn = sqlite3.connect(db_tmp)
        cursor = conn.cursor()
        try:
            for dom in dominios_a_borrar:
                cursor.execute('DELETE FROM moz_cookies WHERE host = ?', (dom,))
            conn.commit()
            conn.close()
            shutil.copy2(db_tmp, db_path)
            self.response_label.config(text=f"Eliminadas cookies de: {dominios_a_borrar}", fg="green")
            self.mostrar_dominios()
        except Exception as e:
            self.response_label.config(text=f"Error al eliminar cookies: {e}", fg="red")
        finally:
            if os.path.exists(db_tmp):
                os.remove(db_tmp)

    def seleccion_manual(self):
        win = tk.Toplevel(self)
        win.title("Seleccionar dominios a eliminar")
        win.geometry("800x600")
        win.resizable(True, True)
        frame = tk.Frame(win)
        frame.pack(fill=tk.BOTH, expand=True, pady=10)
        self.pagina = 0
        def mostrar():
            self.mostrar_dominios(frame, self.domains, paginado=True)
        mostrar()
        def confirmar():
            seleccionados = [d for d, var in self.check_vars if var.get()]
            win.destroy()
            self.eliminar_cookies(seleccionados)
        self.round_button(win, "Eliminar seleccionados", confirmar, width=20).pack(pady=10)

if __name__ == "__main__":
    app = CookieCleanerApp()
    app.mainloop()
