
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
import uuid

ARCHIVO = "libros.json"


class Biblioteca:

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Biblioteca Digital")
        self.ventana.geometry("850x550")
        self.ventana.minsize(700, 450)
        self.ventana.configure(bg="#172033")

        self.libros = self.cargar_libros()

        self.crear_interfaz()
        self.actualizar_lista()

    # Cargar libros guardados
    def cargar_libros(self):
        if os.path.exists(ARCHIVO):
            try:
                with open(ARCHIVO, "r", encoding="utf-8") as archivo:
                    return json.load(archivo)
            except (json.JSONDecodeError, OSError):
                messagebox.showwarning(
                    "Aviso",
                    "No se pudieron cargar los libros guardados."
                )
        return []

    # Guardar libros
    def guardar_libros(self):
        with open(ARCHIVO, "w", encoding="utf-8") as archivo:
            json.dump(
                self.libros,
                archivo,
                indent=4,
                ensure_ascii=False
            )

    # Crear interfaz
    def crear_interfaz(self):

        titulo = tk.Label(
            self.ventana,
            text="📚 BIBLIOTECA DIGITAL",
            font=("Arial", 22, "bold"),
            bg="#172033",
            fg="#4cc9f0"
        )
        titulo.pack(pady=20)

        subtitulo = tk.Label(
            self.ventana,
            text="Administra tus libros de manera sencilla",
            font=("Arial", 11),
            bg="#172033",
            fg="white"
        )
        subtitulo.pack(pady=5)

        # Buscador
        marco_busqueda = tk.Frame(
            self.ventana,
            bg="#172033"
        )
        marco_busqueda.pack(fill="x", padx=30, pady=15)

        tk.Label(
            marco_busqueda,
            text="Buscar libro:",
            bg="#172033",
            fg="white",
            font=("Arial", 11)
        ).pack(side="left")

        self.busqueda = tk.Entry(
            marco_busqueda,
            font=("Arial", 11),
            width=35
        )
        self.busqueda.pack(side="left", padx=10)
        self.busqueda.bind(
            "<KeyRelease>",
            lambda evento: self.actualizar_lista()
        )

        # Tabla de libros
        marco_tabla = tk.Frame(self.ventana)
        marco_tabla.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        columnas = ("titulo", "autor", "estado")

        self.tabla = ttk.Treeview(
            marco_tabla,
            columns=columnas,
            show="headings"
        )

        self.tabla.heading("titulo", text="Título")
        self.tabla.heading("autor", text="Autor")
        self.tabla.heading("estado", text="Estado")

        self.tabla.column("titulo", width=250)
        self.tabla.column("autor", width=250)
        self.tabla.column("estado", width=150)

        self.tabla.pack(fill="both", expand=True)

        # Botones
        marco_botones = tk.Frame(
            self.ventana,
            bg="#172033"
        )
        marco_botones.pack(pady=20)

        self.crear_boton(
            marco_botones,
            "➕ Agregar libro",
            self.agregar_libro,
            "#2ec4b6"
        )

        self.crear_boton(
            marco_botones,
            "📖 Prestar",
            self.prestar_libro,
            "#4361ee"
        )

        self.crear_boton(
            marco_botones,
            "↩ Devolver",
            self.devolver_libro,
            "#ff9f1c"
        )

        self.crear_boton(
            marco_botones,
            "🗑 Eliminar",
            self.eliminar_libro,
            "#e63946"
        )

        # Contador
        self.contador = tk.Label(
            self.ventana,
            text="",
            bg="#172033",
            fg="#a0a3bd",
            font=("Arial", 10)
        )
        self.contador.pack(pady=5)

    # Crear botones reutilizables
    def crear_boton(self, padre, texto, comando, color):
        boton = tk.Button(
            padre,
            text=texto,
            command=comando,
            bg=color,
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=12,
            pady=10,
            cursor="hand2"
        )
        boton.pack(side="left", padx=6)

    # Actualizar tabla
    def actualizar_lista(self):

        for elemento in self.tabla.get_children():
            self.tabla.delete(elemento)

        filtro = self.busqueda.get().lower()

        disponibles = 0
        prestados = 0

        for libro in self.libros:

            if (
                filtro not in libro["titulo"].lower()
                and filtro not in libro["autor"].lower()
            ):
                continue

            estado = (
                "Disponible"
                if libro["disponible"]
                else "Prestado"
            )

            self.tabla.insert(
                "",
                "end",
                iid=libro["id"],
                values=(
                    libro["titulo"],
                    libro["autor"],
                    estado
                )
            )

        for libro in self.libros:
            if libro["disponible"]:
                disponibles += 1
            else:
                prestados += 1

        self.contador.config(
            text=f"Total: {len(self.libros)} libros | "
                 f"Disponibles: {disponibles} | "
                 f"Prestados: {prestados}"
        )

    # Obtener libro seleccionado
    def obtener_seleccionado(self):

        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Atención",
                "Primero selecciona un libro."
            )
            return None

        identificador = seleccion[0]

        for libro in self.libros:
            if libro["id"] == identificador:
                return libro

        return None

    # Agregar libro
    def agregar_libro(self):

        titulo = simpledialog.askstring(
            "Nuevo libro",
            "Nombre del libro:"
        )

        if not titulo or not titulo.strip():
            return

        autor = simpledialog.askstring(
            "Nuevo libro",
            "Nombre del autor:"
        )

        if not autor or not autor.strip():
            return

        nuevo_libro = {
            "id": str(uuid.uuid4()),
            "titulo": titulo.strip(),
            "autor": autor.strip(),
            "disponible": True
        }

        self.libros.append(nuevo_libro)

        self.guardar_libros()
        self.actualizar_lista()

        messagebox.showinfo(
            "Éxito",
            "El libro se agregó correctamente."
        )

    # Prestar libro
    def prestar_libro(self):

        libro = self.obtener_seleccionado()

        if libro is None:
            return

        if not libro["disponible"]:
            messagebox.showwarning(
                "Atención",
                "Este libro ya está prestado."
            )
            return

        libro["disponible"] = False

        self.guardar_libros()
        self.actualizar_lista()

        messagebox.showinfo(
            "Préstamo",
            "El libro se prestó correctamente."
        )

    # Devolver libro
    def devolver_libro(self):

        libro = self.obtener_seleccionado()

        if libro is None:
            return

        if libro["disponible"]:
            messagebox.showwarning(
                "Atención",
                "Este libro ya está disponible."
            )
            return

        libro["disponible"] = True

        self.guardar_libros()
        self.actualizar_lista()

        messagebox.showinfo(
            "Devolución",
            "El libro se devolvió correctamente."
        )

    # Eliminar libro
    def eliminar_libro(self):

        libro = self.obtener_seleccionado()

        if libro is None:
            return

        confirmar = messagebox.askyesno(
            "Confirmar",
            f"¿Quieres eliminar '{libro['titulo']}'?"
        )

        if confirmar:
            self.libros.remove(libro)

            self.guardar_libros()
            self.actualizar_lista()

            messagebox.showinfo(
                "Eliminado",
                "El libro se eliminó correctamente."
            )


# Iniciar aplicación
if __name__ == "__main__":
    ventana = tk.Tk()
    aplicacion = Biblioteca(ventana)
    ventana.mainloop()
