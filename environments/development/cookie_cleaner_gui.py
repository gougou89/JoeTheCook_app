
import os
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
        self.checked_domains = {}  # dominio: bool
        self.sort_column = 'dominio'  # 'dominio' o 'reputacion'
        self.sort_asc = True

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

        # Botón de descarga con ícono de flecha hacia abajo
        download_btn = tk.Button(self.main_frame, text="  Descargar análisis", command=self.descargar_analisis_opcion, font=("Arial", 12), width=22, relief="groove", bd=2, bg="#e0e0e0", activebackground="#b0b0b0")
        # Unicode: ⬇️ (flecha hacia abajo)
        download_btn.config(compound=tk.LEFT)
        try:
            download_btn.config(text="53D  Descargar análisis")
        except:
            download_btn.config(text="↓  Descargar análisis")
        download_btn.pack(pady=10)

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
        self.checked_domains = {d: False for d in self.domains}  # reset selección
        self.response_label_text = f"Se analizaron {len(self.domains)} sitios."
        self.show_limpieza_menu()

    def show_limpieza_menu(self):
        self.clear_main_frame()
        tk.Label(self.main_frame, text=self.titulo_analisis.get(), font=("Arial", 15, "bold"), anchor="center").pack(pady=10)
        # Mensaje de respuesta tras análisis
        if hasattr(self, 'response_label') and self.response_label:
            self.response_label.destroy()
        self.response_label = tk.Label(self.main_frame, text=getattr(self, 'response_label_text', ''), fg="blue", font=("Arial", 11))
        self.response_label.pack(pady=5)
        btns = tk.Frame(self.main_frame)
        btns.pack(pady=10)
        self.round_button(btns, "Limpiar todo", lambda: self.eliminar_cookies(self.domains), width=18).pack(side=tk.LEFT, padx=10)
        self.round_button(btns, "Limpiar desconocidas", lambda: self.eliminar_cookies([d for d, rep in self.reputacion.items() if rep != 'seguro']), width=18).pack(side=tk.LEFT, padx=10)
        self.round_button(btns, "Elegir sitios a limpiar", self.seleccion_manual, width=18).pack(side=tk.LEFT, padx=10)
        self.round_button(btns, "Descargar análisis", self.descargar_analisis_opcion, width=18).pack(side=tk.LEFT, padx=10)
    def descargar_analisis_opcion(self):
        # Elimina cualquier frame de diálogo anterior
        if hasattr(self, 'dialog_frame') and self.dialog_frame:
            self.dialog_frame.destroy()
        self.dialog_frame = tk.Frame(self.main_frame, bd=2, relief=tk.RIDGE, bg="#f8f8f8")
        self.dialog_frame.pack(pady=15)
        tk.Label(self.dialog_frame, text="¿En qué formato deseas descargar?", font=("Arial", 12), bg="#f8f8f8").pack(pady=10, padx=10)
        self.round_button(self.dialog_frame, "CSV", lambda: [self.dialog_frame.destroy(), self.descargar_analisis_csv()]).pack(pady=8)
        self.round_button(self.dialog_frame, "TXT", lambda: [self.dialog_frame.destroy(), self.descargar_analisis_txt()]).pack(pady=8)

    def descargar_analisis_csv(self):
        import csv
        from tkinter import filedialog
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")], title="Guardar análisis como...")
        if not file_path:
            return
        with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["Dominio", "Reputación"])
            for d in self.domains:
                writer.writerow([d, self.reputacion.get(d, 'desconocido')])
        self.response_label.config(text=f"Análisis guardado en: {file_path}", fg="blue")

    def descargar_analisis_txt(self):
        from tkinter import filedialog
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")], title="Guardar análisis como...")
        if not file_path:
            return
        with open(file_path, 'w', encoding='utf-8') as txtfile:
            txtfile.write("Dominio\tReputación\n")
            for d in self.domains:
                txtfile.write(f"{d}\t{self.reputacion.get(d, 'desconocido')}\n")
        self.response_label.config(text=f"Análisis guardado en: {file_path}", fg="blue")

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
        if hasattr(self, 'dialog_frame') and self.dialog_frame:
            self.dialog_frame.destroy()
        self.dialog_frame = tk.Frame(self.main_frame, bd=2, relief=tk.RIDGE, bg="#f8f8f8")
        self.dialog_frame.pack(pady=15)
        tk.Label(self.dialog_frame, text="¿Qué modo de análisis deseas?", font=("Arial", 12), bg="#f8f8f8").pack(pady=10, padx=10)
        def run(modo):
            self.dialog_frame.destroy()
            self.domains = listar_paginas_cookies()
            self.reputacion = analizar_reputacion_dominios(self.domains, modo=modo)
            set_response(f"Análisis de reputación realizado en modo {modo}.")
            self.mostrar_dominios()
        self.round_button(self.dialog_frame, "Rápido (actuales)", lambda: run('rapido')).pack(pady=8)
        self.round_button(self.dialog_frame, "Completo (histórico)", lambda: run('completo')).pack(pady=8)

    def opciones_limpieza(self):
        def set_response(msg, color="green"):
            self.response_label.config(text=msg, fg=color)
        if not self.domains:
            self.domains = listar_paginas_cookies()
        data = cargar_csv_reputacion()
        self.reputacion = {d: data[d]['reputacion'] if d in data else ('seguro' if any(seguro in d for seguro in DEFAULT_SEGUROS) else 'desconocido') for d in self.domains}
        self.mostrar_dominios()
        if hasattr(self, 'dialog_frame') and self.dialog_frame:
            self.dialog_frame.destroy()
        self.dialog_frame = tk.Frame(self.main_frame, bd=2, relief=tk.RIDGE, bg="#f8f8f8")
        self.dialog_frame.pack(pady=15)
        tk.Label(self.dialog_frame, text="¿Qué acción deseas realizar?", font=("Arial", 12), bg="#f8f8f8").pack(pady=10, padx=10)
        self.round_button(self.dialog_frame, "Eliminar cookies inseguras/desconocidas", lambda: [self.dialog_frame.destroy(), self.eliminar_cookies([d for d, rep in self.reputacion.items() if rep != 'seguro'])]).pack(pady=8)
        self.round_button(self.dialog_frame, "Borrar todas las cookies", lambda: [self.dialog_frame.destroy(), self.eliminar_cookies(self.domains)]).pack(pady=8)
        self.round_button(self.dialog_frame, "Seleccionar manualmente", lambda: [self.dialog_frame.destroy(), self.seleccion_manual()]).pack(pady=8)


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

        # Ordenar
        if self.sort_column == 'dominio':
            dominios_filtrados.sort(reverse=not self.sort_asc)
        else:
            dominios_filtrados.sort(key=lambda d: self.reputacion.get(d, 'desconocido'), reverse=not self.sort_asc)

        total = len(dominios_filtrados)
        start = self.pagina * self.items_por_pagina
        end = start + self.items_por_pagina
        page_items = dominios_filtrados[start:end]


        # Check All arriba de la lista
        checkall_frame = tk.Frame(scroll_frame)
        checkall_frame.pack(fill=tk.X, pady=(0, 2))
        check_all = tk.Checkbutton(checkall_frame, variable=self.check_all_var, command=self.toggle_check_all)
        check_all.pack(side=tk.LEFT, padx=5)
        tk.Label(checkall_frame, text="Seleccionar todos", font=("Arial", 10, "bold")).pack(side=tk.LEFT)

        # Header
        header = tk.Frame(scroll_frame)
        header.pack(fill=tk.X)
        tk.Label(header, text="Check", width=6, font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        dominio_lbl = tk.Label(header, text="Dominio", width=50, anchor="w", font=("Arial", 10, "bold"), cursor="hand2")
        dominio_lbl.pack(side=tk.LEFT)
        dominio_lbl.bind("<Button-1>", lambda e: self.ordenar_por('dominio', parent, dominios))
        rep_lbl = tk.Label(header, text="Reputación", width=15, anchor="w", font=("Arial", 10, "bold"), cursor="hand2")
        rep_lbl.pack(side=tk.LEFT)
        rep_lbl.bind("<Button-1>", lambda e: self.ordenar_por('reputacion', parent, dominios))

        for d in page_items:
            # Si el dominio no está en checked_domains, inicialízalo como False
            if d not in self.checked_domains:
                self.checked_domains[d] = False
            var = tk.BooleanVar(value=self.checked_domains[d])
            def update_checked(domain=d, v=var):
                self.checked_domains[domain] = v.get()
                # Actualizar check_all_var si corresponde
                filtro = self.filtro.get()
                if self.sort_column == 'dominio':
                    dominios_filtrados = [dom for dom in self.domains if filtro == "todos" or self.reputacion.get(dom, 'desconocido') == filtro]
                    dominios_filtrados.sort(reverse=not self.sort_asc)
                else:
                    dominios_filtrados = [dom for dom in self.domains if filtro == "todos" or self.reputacion.get(dom, 'desconocido') == filtro]
                    dominios_filtrados.sort(key=lambda dom: self.reputacion.get(dom, 'desconocido'), reverse=not self.sort_asc)
                all_checked = all(self.checked_domains.get(dom, False) for dom in dominios_filtrados)
                self.check_all_var.set(all_checked)
            var.trace_add('write', lambda *a, domain=d, v=var: update_checked(domain, v))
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
        # Selecciona/deselecciona todos los dominios filtrados (no solo los de la página)
        filtro = self.filtro.get()
        if self.sort_column == 'dominio':
            dominios_filtrados = [d for d in self.domains if filtro == "todos" or self.reputacion.get(d, 'desconocido') == filtro]
            dominios_filtrados.sort(reverse=not self.sort_asc)
        else:
            dominios_filtrados = [d for d in self.domains if filtro == "todos" or self.reputacion.get(d, 'desconocido') == filtro]
            dominios_filtrados.sort(key=lambda d: self.reputacion.get(d, 'desconocido'), reverse=not self.sort_asc)
        for d in dominios_filtrados:
            self.checked_domains[d] = value
        # Refresca la página actual para reflejar el cambio
        self.mostrar_dominios(self.main_frame, self.domains)
    def ordenar_por(self, columna, parent, dominios):
        if self.sort_column == columna:
            self.sort_asc = not self.sort_asc
        else:
            self.sort_column = columna
            self.sort_asc = True
        self.mostrar_dominios(parent, dominios)

    def eliminar_cookies(self, dominios_a_borrar):
        # Limpiar checks seleccionados tras eliminar
        for d in dominios_a_borrar:
            self.checked_domains[d] = False
        import sqlite3, shutil
        from analisis_cookies import obtener_perfil_firefox
        perfil = obtener_perfil_firefox()
        if not perfil:
            self.response_label_text = "No se encontró perfil de Firefox con cookies."
            self.show_limpieza_menu()
            self.response_label.config(text=self.response_label_text, fg="red")
            messagebox.showerror("Error", "No se encontró perfil de Firefox con cookies.")
            return
        db_path = os.path.join(perfil, 'cookies.sqlite')
        db_tmp = db_path + '.tmp'
        shutil.copy2(db_path, db_tmp)
        conn = sqlite3.connect(db_tmp)
        cursor = conn.cursor()
        try:
            count = 0
            for dom in dominios_a_borrar:
                cursor.execute('DELETE FROM moz_cookies WHERE host = ?', (dom,))
                count += 1
            conn.commit()
            conn.close()
            shutil.copy2(db_tmp, db_path)
            self.response_label_text = f"Se limpiaron {count} sitios."
            self.show_limpieza_menu()
            self.response_label.config(text=self.response_label_text, fg="green")
            messagebox.showinfo("Limpieza completada", f"Se limpiaron {count} sitios.")
        except Exception as e:
            self.response_label_text = f"Error al eliminar cookies: {e}"
            self.show_limpieza_menu()
            self.response_label.config(text=self.response_label_text, fg="red")
            messagebox.showerror("Error", f"Error al eliminar cookies: {e}")
        finally:
            if os.path.exists(db_tmp):
                os.remove(db_tmp)

    def seleccion_manual(self):
        if hasattr(self, 'dialog_frame') and self.dialog_frame:
            self.dialog_frame.destroy()
        self.dialog_frame = tk.Frame(self.main_frame, bd=2, relief=tk.RIDGE, bg="#f8f8f8")
        self.dialog_frame.pack(pady=15, fill=tk.BOTH, expand=True)
        self.dialog_frame.config(width=800, height=600)
        frame = tk.Frame(self.dialog_frame)
        frame.pack(fill=tk.BOTH, expand=True, pady=10)
        self.pagina = 0
        check_all_var = tk.BooleanVar(value=False)

        def toggle_all():
            value = check_all_var.get()
            for _, var in self.check_vars:
                var.set(value)

        def mostrar():
            for widget in frame.winfo_children():
                widget.destroy()
            # Filtros y paginado con checkboxes
            filtro_frame = tk.Frame(frame)
            filtro_frame.pack(pady=5)
            tk.Label(filtro_frame, text="Filtrar por:", font=("Arial", 11)).pack(side=tk.LEFT)
            self.round_button(filtro_frame, "Todos", lambda: [self.set_filtro("todos", frame, self.domains), mostrar()], width=10).pack(side=tk.LEFT, padx=3)
            self.round_button(filtro_frame, "Seguros", lambda: [self.set_filtro("seguro", frame, self.domains), mostrar()], width=10).pack(side=tk.LEFT, padx=3)
            self.round_button(filtro_frame, "Desconocidos", lambda: [self.set_filtro("desconocido", frame, self.domains), mostrar()], width=13).pack(side=tk.LEFT, padx=3)

            # Scrollable area
            canvas = tk.Canvas(frame)
            scrollbar = tk.Scrollbar(frame, orient="vertical", command=canvas.yview)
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
            dominios_filtrados = [d for d in self.domains if filtro == "todos" or self.reputacion.get(d, 'desconocido') == filtro]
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
            check_all = tk.Checkbutton(header, variable=check_all_var, command=toggle_all)
            check_all.pack(side=tk.LEFT, padx=5)
            tk.Label(header, text="Check All", font=("Arial", 10)).pack(side=tk.LEFT)

            self.check_vars = []
            for d in page_items:
                var = tk.BooleanVar()
                self.check_vars.append((d, var))
                row = tk.Frame(scroll_frame)
                row.pack(fill=tk.X, pady=1)
                tk.Checkbutton(row, variable=var).pack(side=tk.LEFT, padx=5)
                tk.Label(row, text=d, width=50, anchor="w").pack(side=tk.LEFT)
                tk.Label(row, text=self.reputacion.get(d, 'desconocido'), width=15, anchor="w").pack(side=tk.LEFT)

            # Paginado controles
            pag_frame = tk.Frame(frame)
            pag_frame.pack(pady=5)
            total_pages = max(1, (total + self.items_por_pagina - 1) // self.items_por_pagina)
            tk.Label(pag_frame, text=f"Página {self.pagina+1} de {total_pages}", font=("Arial", 10)).pack(side=tk.LEFT, padx=10)
            if self.pagina > 0:
                self.round_button(pag_frame, "Anterior", lambda: [self.cambiar_pagina(-1, frame, self.domains), mostrar()], width=10).pack(side=tk.LEFT, padx=5)
            if self.pagina < total_pages - 1:
                self.round_button(pag_frame, "Siguiente", lambda: [self.cambiar_pagina(1, frame, self.domains), mostrar()], width=10).pack(side=tk.LEFT, padx=5)

        mostrar()
        def confirmar():
            seleccionados = [d for d, var in self.check_vars if var.get()]
            self.dialog_frame.destroy()
            self.eliminar_cookies(seleccionados)
        self.round_button(self.dialog_frame, "Eliminar seleccionados", confirmar, width=20).pack(pady=10)

if __name__ == "__main__":
    app = CookieCleanerApp()
    app.mainloop()
