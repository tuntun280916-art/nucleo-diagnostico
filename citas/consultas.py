#EQUIPO 3:
#INTEGRANTES:
#-HERNANDEZ HERNANDEZ SANTIAGO LEONEL
#-Hernández Muñoz Diego
#-Lopez Guerrero Diego Alonso
#-Luna Reyes Omar
#CALENDARIO: 2026B
#SECCION:DO2
from datetime import datetime, time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from config.conexion import conectar_bd
from citas.horarios import generar_horarios_para_fecha

from gui.estilos import (
    BG_COLOR,
    CARD_BG,
    PRIMARY_COLOR,
    TEXT_MAIN,
    TEXT_MUTED,
    BORDER_COLOR
)


class ConsultasCita:

    def mostrar_consultas_cita(self):

        # =====================================
        # CONSULTAR CITAS EN POSTGRESQL
        # =====================================

        conexion = conectar_bd()

        if conexion is None:
            return

        try:

            with conexion.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        c.id_cita,
                        p.id_paciente,
                        p.nombre_comp,
                        m.id_medico,
                        m.nombre_comp,
                        c.fecha,
                        c.hora
                    FROM public.cita AS c

                    INNER JOIN public.paciente AS p
                        ON c.id_paciente = p.id_paciente

                    INNER JOIN public.medico AS m
                        ON c.id_medico = m.id_medico

                    ORDER BY c.fecha DESC, c.hora ASC;
                """)

                citas = cursor.fetchall()

        except Exception as error:

            messagebox.showerror(
                "Error",
                f"No se pudieron consultar las citas:\n{error}"
            )

            return

        finally:

            conexion.close()

        # =====================================
        # CONSTRUIR INTERFAZ
        # =====================================

        self.limpiar_contenedor()

        self.crear_barra_superior(
            self.main_container
        )

        content = self.crear_area_desplazable(
            padx=30,
            pady=25
        )

        tk.Button(
            content,
            text="← Volver al menú principal",
            font=("Segoe UI", 11, "bold"),
            bg="#e2e8f0",
            fg=TEXT_MAIN,
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=10,
            command=self.mostrar_dashboard
        ).pack(anchor="w", pady=(0, 20))

        tk.Label(
            content,
            text="Consultar citas registradas",
            font=("Segoe UI", 26, "bold"),
            bg=BG_COLOR,
            fg=TEXT_MAIN
        ).pack(anchor="w", pady=(0, 5))

        tk.Label(
            content,
            text="Consulta, busca o modifica las citas del núcleo de diagnóstico.",
            font=("Segoe UI", 12),
            bg=BG_COLOR,
            fg=TEXT_MUTED
        ).pack(anchor="w", pady=(0, 25))

        # =====================================
        # PANEL PRINCIPAL
        # =====================================

        panel = tk.Frame(
            content,
            bg=CARD_BG,
            padx=22,
            pady=22,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1
        )

        panel.pack(fill="both", expand=True)

        # =====================================
        # BARRA DE BÚSQUEDA
        # =====================================

        tk.Label(
            panel,
            text="Buscar cita",
            font=("Segoe UI", 13, "bold"),
            bg=CARD_BG,
            fg=TEXT_MAIN
        ).pack(anchor="w", pady=(0, 8))

        variable_busqueda = tk.StringVar(master=panel)

        buscador = tk.Entry(
            panel,
            textvariable=variable_busqueda,
            font=("Segoe UI", 12),
            width=45,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER_COLOR,
            highlightcolor=PRIMARY_COLOR
        )

        buscador.pack(
            anchor="w",
            ipady=10,
            pady=(0, 5)
        )

        tk.Label(
            panel,
            text="Busca por paciente, médico, ID, fecha u hora.",
            font=("Segoe UI", 10),
            bg=CARD_BG,
            fg=TEXT_MUTED
        ).pack(anchor="w", pady=(0, 20))

        # =====================================
        # CONTADOR Y ACCIONES
        # =====================================

        encabezado = tk.Frame(panel, bg=CARD_BG)
        encabezado.pack(fill="x", pady=(0, 15))

        contador = tk.Label(
            encabezado,
            text="",
            font=("Segoe UI", 12, "bold"),
            bg=CARD_BG,
            fg=TEXT_MAIN
        )

        contador.pack(side="left")

        botones_accion = tk.Frame(
            encabezado,
            bg=CARD_BG
        )

        botones_accion.pack(side="right")

        tk.Button(
            botones_accion,
            text="✎ Modificar cita",
            font=("Segoe UI", 11, "bold"),
            bg="#f59e0b",
            fg="white",
            relief="flat",
            padx=14,
            pady=8,
            cursor="hand2",
            command=lambda: abrir_modal_modificar()
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            botones_accion,
            text="↻ Actualizar",
            font=("Segoe UI", 11, "bold"),
            bg=PRIMARY_COLOR,
            fg="white",
            relief="flat",
            padx=14,
            pady=8,
            cursor="hand2",
            command=self.mostrar_consultas_cita
        ).pack(side="left")

        # =====================================
        # ESTILO DE LA TABLA
        # =====================================

        estilo = ttk.Style(self)

        estilo.configure(
            "Citas.Treeview",
            font=("Segoe UI", 11),
            rowheight=40,
            background="white",
            fieldbackground="white",
            foreground=TEXT_MAIN
        )

        estilo.configure(
            "Citas.Treeview.Heading",
            font=("Segoe UI", 11, "bold"),
            padding=10
        )

        # =====================================
        # TABLA DE CITAS
        # =====================================

        marco_tabla = tk.Frame(
            panel,
            bg=CARD_BG
        )

        marco_tabla.pack(
            fill="both",
            expand=True
        )

        columnas = (
            "id_cita",
            "paciente",
            "medico",
            "fecha",
            "hora"
        )

        tabla = ttk.Treeview(
            marco_tabla,
            columns=columnas,
            show="headings",
            style="Citas.Treeview",
            height=12
        )

        tabla.heading("id_cita", text="ID de cita")
        tabla.heading("paciente", text="Paciente")
        tabla.heading("medico", text="Médico")
        tabla.heading("fecha", text="Fecha")
        tabla.heading("hora", text="Hora")

        tabla.column(
            "id_cita",
            width=135,
            minwidth=110,
            anchor="center"
        )

        tabla.column(
            "paciente",
            width=320,
            minwidth=220,
            anchor="w"
        )

        tabla.column(
            "medico",
            width=320,
            minwidth=220,
            anchor="w"
        )

        tabla.column(
            "fecha",
            width=130,
            minwidth=110,
            anchor="center"
        )

        tabla.column(
            "hora",
            width=100,
            minwidth=80,
            anchor="center"
        )

        scrollbar_vertical = ttk.Scrollbar(
            marco_tabla,
            orient="vertical",
            command=tabla.yview
        )

        scrollbar_horizontal = ttk.Scrollbar(
            marco_tabla,
            orient="horizontal",
            command=tabla.xview
        )

        tabla.configure(
            yscrollcommand=scrollbar_vertical.set,
            xscrollcommand=scrollbar_horizontal.set
        )

        tabla.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scrollbar_vertical.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        scrollbar_horizontal.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        marco_tabla.grid_columnconfigure(
            0,
            weight=1
        )

        marco_tabla.grid_rowconfigure(
            0,
            weight=1
        )

        tabla.tag_configure(
            "par",
            background="#ffffff"
        )

        tabla.tag_configure(
            "impar",
            background="#f1f5f9"
        )

        # =====================================
        # MAPA DE CITAS
        # =====================================

        mapa_citas = {
            cita[0]: cita for cita in citas
        }

        # =====================================
        # MODAL PARA MODIFICAR CITA
        # =====================================

        def abrir_modal_modificar(event=None):

            seleccion = tabla.selection()

            if not seleccion:

                messagebox.showwarning(
                    "Sin selección",
                    "Selecciona una cita de la tabla para modificarla."
                )

                return

            valores = tabla.item(
                seleccion[0],
                "values"
            )

            id_cita_sel = int(valores[0])

            cita_actual = mapa_citas.get(id_cita_sel)

            if not cita_actual:
                return

            (
                _,
                id_pac_act,
                _,
                id_med_act,
                _,
                fecha_act,
                hora_act
            ) = cita_actual

            # =====================================
            # CONSULTAR PACIENTES Y MÉDICOS
            # =====================================

            conn_cat = conectar_bd()

            if conn_cat is None:
                return

            try:

                with conn_cat.cursor() as cur:

                    cur.execute("""
                        SELECT id_paciente, nombre_comp
                        FROM public.paciente
                        ORDER BY nombre_comp;
                    """)

                    pacientes_db = cur.fetchall()

                    cur.execute("""
                        SELECT id_medico, nombre_comp
                        FROM public.medico
                        ORDER BY nombre_comp;
                    """)

                    medicos_db = cur.fetchall()

            except Exception as error:

                messagebox.showerror(
                    "Error",
                    f"No se pudieron consultar pacientes y médicos:\n{error}"
                )

                return

            finally:

                conn_cat.close()

            if not pacientes_db or not medicos_db:

                messagebox.showwarning(
                    "Datos insuficientes",
                    "No existen pacientes o médicos registrados."
                )

                return

            # =====================================
            # CONSTRUIR VENTANA MODAL
            # =====================================

            modal = tk.Toplevel(self)

            modal.title(
                f"Modificar Cita #{id_cita_sel}"
            )

            modal.geometry("440x360")
            modal.configure(bg=CARD_BG)
            modal.transient(self)
            modal.grab_set()

            tk.Label(
                modal,
                text=f"Modificar Cita #{id_cita_sel}",
                font=("Segoe UI", 16, "bold"),
                bg=CARD_BG,
                fg=TEXT_MAIN
            ).pack(
                anchor="w",
                padx=24,
                pady=(20, 14)
            )

            # =====================================
            # PACIENTE
            # =====================================

            opciones_pac = [
                f"{nom} (ID {pid})"
                for pid, nom in pacientes_db
            ]

            tk.Label(
                modal,
                text="Paciente:",
                font=("Segoe UI", 10, "bold"),
                bg=CARD_BG,
                fg=TEXT_MAIN
            ).pack(
                anchor="w",
                padx=24
            )

            combo_pac = ttk.Combobox(
                modal,
                values=opciones_pac,
                font=("Segoe UI", 10),
                width=42,
                state="readonly"
            )

            for idx, (pid, _) in enumerate(pacientes_db):

                if pid == id_pac_act:

                    combo_pac.current(idx)
                    break

            combo_pac.pack(
                anchor="w",
                padx=24,
                pady=(4, 12)
            )

            # =====================================
            # MÉDICO
            # =====================================

            opciones_med = [
                f"{nom} (ID {mid})"
                for mid, nom in medicos_db
            ]

            tk.Label(
                modal,
                text="Médico:",
                font=("Segoe UI", 10, "bold"),
                bg=CARD_BG,
                fg=TEXT_MAIN
            ).pack(
                anchor="w",
                padx=24
            )

            combo_med = ttk.Combobox(
                modal,
                values=opciones_med,
                font=("Segoe UI", 10),
                width=42,
                state="readonly"
            )

            for idx, (mid, _) in enumerate(medicos_db):

                if mid == id_med_act:

                    combo_med.current(idx)
                    break

            combo_med.pack(
                anchor="w",
                padx=24,
                pady=(4, 12)
            )

            # =====================================
            # FECHA Y HORA
            # =====================================

            fila_fh = tk.Frame(
                modal,
                bg=CARD_BG
            )

            fila_fh.pack(
                anchor="w",
                padx=24,
                pady=(0, 18)
            )

            tk.Label(
                fila_fh,
                text="Fecha (AAAA-MM-DD):",
                font=("Segoe UI", 10, "bold"),
                bg=CARD_BG,
                fg=TEXT_MAIN
            ).grid(
                row=0,
                column=0,
                sticky="w",
                padx=(0, 12)
            )

            entry_fecha = tk.Entry(
                fila_fh,
                font=("Segoe UI", 11),
                width=15
            )

            entry_fecha.insert(
                0,
                fecha_act.strftime("%Y-%m-%d")
            )

            entry_fecha.grid(
                row=1,
                column=0,
                sticky="w",
                padx=(0, 12),
                pady=(4, 0)
            )

            tk.Label(
                fila_fh,
                text="Hora (HH:MM):",
                font=("Segoe UI", 10, "bold"),
                bg=CARD_BG,
                fg=TEXT_MAIN
            ).grid(
                row=0,
                column=1,
                sticky="w"
            )

            hora_actual_str = hora_act.strftime("%H:%M")

            horarios_disp = generar_horarios_para_fecha(
                fecha_act
            )

            if hora_actual_str not in horarios_disp:

                horarios_disp = sorted(
                    set(horarios_disp + [hora_actual_str])
                )

            combo_hora = ttk.Combobox(
                fila_fh,
                values=horarios_disp,
                font=("Segoe UI", 11),
                width=10,
                state="readonly"
            )

            combo_hora.set(hora_actual_str)

            combo_hora.grid(
                row=1,
                column=1,
                sticky="w",
                pady=(4, 0)
            )

            # =====================================
            # GUARDAR CAMBIOS
            # =====================================

            def guardar_cambios():

                # Validar fecha

                try:

                    nueva_fecha = datetime.strptime(
                        entry_fecha.get().strip(),
                        "%Y-%m-%d"
                    ).date()

                except ValueError:

                    messagebox.showerror(
                        "Fecha inválida",
                        "Usa el formato AAAA-MM-DD.",
                        parent=modal
                    )

                    return

                # Validar hora

                nueva_hora_str = combo_hora.get().strip()

                try:

                    nueva_hora = time.fromisoformat(
                        nueva_hora_str
                    )

                except ValueError:

                    messagebox.showerror(
                        "Hora inválida",
                        "Selecciona una hora válida.",
                        parent=modal
                    )

                    return

                # Validar paciente y médico

                if combo_pac.current() < 0 or combo_med.current() < 0:

                    messagebox.showwarning(
                        "Datos incompletos",
                        "Selecciona un paciente y un médico.",
                        parent=modal
                    )

                    return

                nuevo_id_pac = pacientes_db[
                    combo_pac.current()
                ][0]

                nuevo_id_med = medicos_db[
                    combo_med.current()
                ][0]

                # =====================================
                # CONEXIÓN PARA ACTUALIZAR
                # =====================================

                conn_upd = conectar_bd()

                if conn_upd is None:
                    return

                try:

                    conn_upd.autocommit = False

                    with conn_upd.cursor() as cur:

                        # Bloquear tabla para evitar
                        # modificaciones simultáneas

                        cur.execute("""
                            LOCK TABLE public.cita
                            IN SHARE ROW EXCLUSIVE MODE;
                        """)

                        # =====================================
                        # VALIDAR DISPONIBILIDAD
                        # =====================================

                        cur.execute("""
                            SELECT id_cita
                            FROM public.cita
                            WHERE id_cita <> %s
                              AND fecha = %s
                              AND hora = %s
                              AND (
                                  id_medico = %s
                                  OR id_paciente = %s
                              );
                        """, (
                            id_cita_sel,
                            nueva_fecha,
                            nueva_hora,
                            nuevo_id_med,
                            nuevo_id_pac
                        ))

                        if cur.fetchone():

                            conn_upd.rollback()

                            messagebox.showwarning(
                                "Horario ocupado",
                                "Ya existe otra cita en esa fecha y hora "
                                "para ese médico o paciente.",
                                parent=modal
                            )

                            return

                        # =====================================
                        # EJECUTAR UPDATE
                        # =====================================

                        cur.execute("""
                            UPDATE public.cita
                            SET
                                id_paciente = %s,
                                id_medico = %s,
                                fecha = %s,
                                hora = %s
                            WHERE id_cita = %s;
                        """, (
                            nuevo_id_pac,
                            nuevo_id_med,
                            nueva_fecha,
                            nueva_hora,
                            id_cita_sel
                        ))

                        if cur.rowcount == 0:

                            conn_upd.rollback()

                            messagebox.showwarning(
                                "Cita no encontrada",
                                "La cita ya no existe en la base de datos.",
                                parent=modal
                            )

                            return

                    # =====================================
                    # CONFIRMAR TRANSACCIÓN
                    # =====================================

                    conn_upd.commit()

                    messagebox.showinfo(
                        "Cita actualizada",
                        f"La cita #{id_cita_sel} se actualizó correctamente.",
                        parent=modal
                    )

                    modal.destroy()

                    # Actualizar automáticamente la tabla

                    self.mostrar_consultas_cita()

                except Exception as error:

                    conn_upd.rollback()

                    messagebox.showerror(
                        "Error al actualizar",
                        f"No se pudo modificar la cita:\n{error}",
                        parent=modal
                    )

                finally:

                    conn_upd.close()

            # =====================================
            # BOTONES DEL MODAL
            # =====================================

            btns = tk.Frame(
                modal,
                bg=CARD_BG
            )

            btns.pack(
                anchor="e",
                padx=24,
                pady=(8, 16)
            )

            tk.Button(
                btns,
                text="Cancelar",
                font=("Segoe UI", 10, "bold"),
                bg="#e2e8f0",
                fg=TEXT_MAIN,
                relief="flat",
                padx=14,
                pady=8,
                cursor="hand2",
                command=modal.destroy
            ).pack(
                side="left",
                padx=(0, 10)
            )

            tk.Button(
                btns,
                text="Guardar cambios",
                font=("Segoe UI", 10, "bold"),
                bg="#10b981",
                fg="white",
                relief="flat",
                padx=14,
                pady=8,
                cursor="hand2",
                command=guardar_cambios
            ).pack(side="left")

        # =====================================
        # DOBLE CLIC PARA MODIFICAR
        # =====================================

        tabla.bind(
            "<Double-1>",
            abrir_modal_modificar
        )

        # =====================================
        # DESPLAZAMIENTO DE LA TABLA
        # =====================================

        def mover_tabla(event):

            direccion = -1 if event.delta > 0 else 1

            tabla.yview_scroll(
                direccion * 3,
                "units"
            )

            return "break"

        tabla.bind(
            "<MouseWheel>",
            mover_tabla
        )

        # =====================================
        # BÚSQUEDA AUTOMÁTICA
        # =====================================

        def cargar_tabla(*args):

            for elemento in tabla.get_children():
                tabla.delete(elemento)

            texto = self.normalizar_busqueda_cita(
                variable_busqueda.get()
            )

            cantidad = 0

            for cita in citas:

                (
                    id_cita,
                    id_paciente,
                    nombre_paciente,
                    id_medico,
                    nombre_medico,
                    fecha,
                    hora
                ) = cita

                fecha_formato = fecha.strftime(
                    "%d/%m/%Y"
                )

                hora_formato = hora.strftime(
                    "%H:%M"
                )

                paciente = (
                    f"{nombre_paciente} "
                    f"(ID {id_paciente})"
                )

                medico = (
                    f"{nombre_medico} "
                    f"(ID {id_medico})"
                )

                contenido = self.normalizar_busqueda_cita(
                    f"{id_cita} "
                    f"{paciente} "
                    f"{medico} "
                    f"{fecha_formato} "
                    f"{fecha.isoformat()} "
                    f"{hora_formato}"
                )

                if not all(
                    palabra in contenido
                    for palabra in texto.split()
                ):
                    continue

                etiqueta = (
                    "par" if cantidad % 2 == 0
                    else "impar"
                )

                tabla.insert(
                    "",
                    tk.END,
                    values=(
                        id_cita,
                        paciente,
                        medico,
                        fecha_formato,
                        hora_formato
                    ),
                    tags=(etiqueta,)
                )

                cantidad += 1

            contador.config(
                text=f"Mostrando {cantidad} de {len(citas)} citas"
            )

        variable_busqueda.trace_add(
            "write",
            cargar_tabla
        )

        cargar_tabla()


    def mostrar_mis_citas(self):

        # Verificar que exista una sesión de médico
        if self.rol_actual != "medico" or not self.empleado_actual:
            messagebox.showerror(
                "Acceso no autorizado",
                "Esta sección está disponible únicamente para médicos."
            )
            return

        id_medico = self.empleado_actual.get("id_medico")

        if id_medico is None:
            messagebox.showerror(
                "Error de sesión",
                "No se encontró el identificador del médico."
            )
            return

        # =====================================
        # CONSULTAR SOLAMENTE LAS CITAS DEL MÉDICO
        # =====================================

        conexion = conectar_bd()

        if conexion is None:
            return

        try:
            with conexion.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        c.id_cita,
                        p.id_paciente,
                        p.nombre_comp,
                        c.fecha,
                        c.hora
                    FROM public.cita AS c
                    INNER JOIN public.paciente AS p
                        ON c.id_paciente = p.id_paciente
                    WHERE c.id_medico = %s
                    ORDER BY c.fecha ASC, c.hora ASC;
                """, (id_medico,))

                citas = cursor.fetchall()

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"No se pudieron consultar tus citas:\\n{error}"
            )
            return

        finally:
            conexion.close()

        # =====================================
        # CONSTRUIR INTERFAZ
        # =====================================

        self.limpiar_contenedor()
        self.crear_barra_superior(self.main_container)

        content = self.crear_area_desplazable(
            padx=30,
            pady=25
        )

        tk.Button(
            content,
            text="← Volver al menú principal",
            font=("Segoe UI", 11, "bold"),
            bg="#e2e8f0",
            fg=TEXT_MAIN,
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=10,
            command=self.mostrar_dashboard
        ).pack(anchor="w", pady=(0, 20))

        tk.Label(
            content,
            text="Mis citas",
            font=("Segoe UI", 26, "bold"),
            bg=BG_COLOR,
            fg=TEXT_MAIN
        ).pack(anchor="w", pady=(0, 5))

        tk.Label(
            content,
            text="Aquí puedes consultar las citas que están asignadas a tu usuario.",
            font=("Segoe UI", 12),
            bg=BG_COLOR,
            fg=TEXT_MUTED
        ).pack(anchor="w", pady=(0, 25))

        panel = tk.Frame(
            content,
            bg=CARD_BG,
            padx=22,
            pady=22,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1
        )
        panel.pack(fill="both", expand=True)

        encabezado = tk.Frame(panel, bg=CARD_BG)
        encabezado.pack(fill="x", pady=(0, 15))

        tk.Label(
            encabezado,
            text=f"Citas asignadas: {len(citas)}",
            font=("Segoe UI", 12, "bold"),
            bg=CARD_BG,
            fg=TEXT_MAIN
        ).pack(side="left")

        tk.Button(
            encabezado,
            text="↻ Actualizar",
            font=("Segoe UI", 11, "bold"),
            bg=PRIMARY_COLOR,
            fg="white",
            relief="flat",
            padx=14,
            pady=8,
            cursor="hand2",
            command=self.mostrar_mis_citas
        ).pack(side="right")

        estilo = ttk.Style(self)
        estilo.configure(
            "MisCitas.Treeview",
            font=("Segoe UI", 11),
            rowheight=40,
            background="white",
            fieldbackground="white",
            foreground=TEXT_MAIN
        )
        estilo.configure(
            "MisCitas.Treeview.Heading",
            font=("Segoe UI", 11, "bold"),
            padding=10
        )

        marco_tabla = tk.Frame(panel, bg=CARD_BG)
        marco_tabla.pack(fill="both", expand=True)

        columnas = ("id_cita", "paciente", "fecha", "hora")
        tabla = ttk.Treeview(
            marco_tabla,
            columns=columnas,
            show="headings",
            style="MisCitas.Treeview",
            height=12
        )

        tabla.heading("id_cita", text="ID de cita")
        tabla.heading("paciente", text="Paciente")
        tabla.heading("fecha", text="Fecha")
        tabla.heading("hora", text="Hora")

        tabla.column("id_cita", width=110, minwidth=90, anchor="center")
        tabla.column("paciente", width=360, minwidth=220, anchor="w")
        tabla.column("fecha", width=140, minwidth=110, anchor="center")
        tabla.column("hora", width=110, minwidth=90, anchor="center")

        scrollbar_vertical = ttk.Scrollbar(
            marco_tabla,
            orient="vertical",
            command=tabla.yview
        )
        tabla.configure(yscrollcommand=scrollbar_vertical.set)

        tabla.pack(side="left", fill="both", expand=True)
        scrollbar_vertical.pack(side="right", fill="y")

        tabla.tag_configure("par", background="#ffffff")
        tabla.tag_configure("impar", background="#f1f5f9")

        for indice, cita in enumerate(citas):
            id_cita, id_paciente, nombre_paciente, fecha, hora = cita

            fecha_formato = fecha.strftime("%d/%m/%Y")
            hora_formato = hora.strftime("%H:%M")
            paciente = f"{nombre_paciente} (ID {id_paciente})"
            etiqueta = "par" if indice % 2 == 0 else "impar"

            tabla.insert(
                "",
                tk.END,
                values=(
                    id_cita,
                    paciente,
                    fecha_formato,
                    hora_formato
                ),
                tags=(etiqueta,)
            )

        if not citas:
            tk.Label(
                panel,
                text="Actualmente no tienes citas asignadas.",
                font=("Segoe UI", 11),
                bg=CARD_BG,
                fg=TEXT_MUTED
            ).pack(anchor="w", pady=(15, 0))

    def mostrar_mis_pacientes(self):
        """Muestra los datos de los pacientes que tienen citas con el médico actual."""

        # =====================================
        # VALIDAR SESIÓN DEL MÉDICO
        # =====================================

        if self.rol_actual != "medico" or not self.empleado_actual:
            messagebox.showerror(
                "Acceso no autorizado",
                "Esta sección está disponible únicamente para médicos."
            )
            return

        id_medico = self.empleado_actual.get("id_medico")

        if id_medico is None:
            messagebox.showerror(
                "Error de sesión",
                "No se encontró el identificador del médico."
            )
            return

        # =====================================
        # CONSULTAR SOLO PACIENTES CON CITA
        # ASIGNADA AL MÉDICO ACTUAL
        # =====================================

        conexion = conectar_bd()

        if conexion is None:
            return

        try:
            with conexion.cursor() as cursor:
                cursor.execute("""
                    SELECT DISTINCT
                        p.*,
                        EXISTS (
                            SELECT 1
                            FROM public.cita AS cita
                            INNER JOIN public.consulta AS consulta
                                ON consulta.id_cita = cita.id_cita
                            WHERE cita.id_paciente = p.id_paciente
                              AND cita.id_medico = %s
                        ) AS atendido
                    FROM public.paciente AS p
                    INNER JOIN public.cita AS c
                        ON c.id_paciente = p.id_paciente
                    WHERE c.id_medico = %s
                    ORDER BY p.nombre_comp;
                """, (id_medico, id_medico))

                pacientes = cursor.fetchall()
                columnas_bd = [
                    descripcion[0]
                    for descripcion in cursor.description
                ][:-1]
                mapa_pacientes = {
                    int(paciente[0]): paciente[:-1]
                    for paciente in pacientes
                }

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"No se pudo consultar la información de tus pacientes:\n{error}"
            )
            return

        finally:
            conexion.close()

        # =====================================
        # CONSTRUIR INTERFAZ
        # =====================================

        self.limpiar_contenedor()
        self.crear_barra_superior(self.main_container)

        content = self.crear_area_desplazable(
            padx=30,
            pady=25
        )

        tk.Button(
            content,
            text="← Volver al menú principal",
            font=("Segoe UI", 11, "bold"),
            bg="#e2e8f0",
            fg=TEXT_MAIN,
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=10,
            command=self.mostrar_dashboard
        ).pack(anchor="w", pady=(0, 20))

        tk.Label(
            content,
            text="Mis pacientes",
            font=("Segoe UI", 26, "bold"),
            bg=BG_COLOR,
            fg=TEXT_MAIN
        ).pack(anchor="w", pady=(0, 5))

        tk.Label(
            content,
            text="Información de los pacientes que tienen al menos una cita asignada a tu usuario.",
            font=("Segoe UI", 12),
            bg=BG_COLOR,
            fg=TEXT_MUTED
        ).pack(anchor="w", pady=(0, 25))

        panel = tk.Frame(
            content,
            bg=CARD_BG,
            padx=22,
            pady=22,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1
        )
        panel.pack(fill="both", expand=True)

        encabezado = tk.Frame(panel, bg=CARD_BG)
        encabezado.pack(fill="x", pady=(0, 15))

        tk.Label(
            encabezado,
            text=f"Pacientes asignados: {len(pacientes)}",
            font=("Segoe UI", 12, "bold"),
            bg=CARD_BG,
            fg=TEXT_MAIN
        ).pack(side="left")

        tk.Button(
            encabezado,
            text="↻ Actualizar",
            font=("Segoe UI", 11, "bold"),
            bg=PRIMARY_COLOR,
            fg="white",
            relief="flat",
            padx=14,
            pady=8,
            cursor="hand2",
            command=self.mostrar_mis_pacientes
        ).pack(side="right")

        # Reservar el espacio de acciones antes de la tabla expandible.
        # Así los botones permanecen visibles incluso cuando la tabla crece.
        acciones = tk.Frame(panel, bg=CARD_BG)
        acciones.pack(fill="x", pady=(0, 18))

        estilo = ttk.Style(self)
        estilo.configure(
            "MisPacientes.Treeview",
            font=("Segoe UI", 10),
            rowheight=38,
            background="white",
            fieldbackground="white",
            foreground=TEXT_MAIN
        )
        estilo.configure(
            "MisPacientes.Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            padding=9
        )

        marco_tabla = tk.Frame(panel, bg=CARD_BG)
        marco_tabla.pack(fill="both", expand=True)

        # Los nombres de las columnas se obtienen de PostgreSQL para
        # mostrar los campos reales de public.paciente sin asumir otros.
        columnas = tuple(f"campo_{i}" for i in range(len(columnas_bd)))
        tabla = ttk.Treeview(
            marco_tabla,
            columns=columnas,
            show="headings",
            style="MisPacientes.Treeview",
            height=12
        )

        for identificador, nombre_bd in zip(columnas, columnas_bd):
            encabezado_columna = nombre_bd.replace("_", " ").capitalize()
            tabla.heading(identificador, text=encabezado_columna)
            tabla.column(
                identificador,
                width=max(120, min(220, len(encabezado_columna) * 12)),
                minwidth=100,
                anchor="w"
            )

        scrollbar_vertical = ttk.Scrollbar(
            marco_tabla,
            orient="vertical",
            command=tabla.yview
        )
        scrollbar_horizontal = ttk.Scrollbar(
            marco_tabla,
            orient="horizontal",
            command=tabla.xview
        )
        tabla.configure(
            yscrollcommand=scrollbar_vertical.set,
            xscrollcommand=scrollbar_horizontal.set
        )

        tabla.grid(row=0, column=0, sticky="nsew")
        scrollbar_vertical.grid(row=0, column=1, sticky="ns")
        scrollbar_horizontal.grid(row=1, column=0, sticky="ew")

        marco_tabla.grid_columnconfigure(0, weight=1)
        marco_tabla.grid_rowconfigure(0, weight=1)

        tabla.tag_configure(
            "par",
            background="#ffffff",
            foreground=TEXT_MAIN
        )

        tabla.tag_configure(
            "impar",
            background="#f1f5f9",
            foreground=TEXT_MAIN
        )

        tabla.tag_configure(
            "atendido",
            background="#dcfce7",
            foreground="#166534"
        )

        for indice, paciente in enumerate(pacientes):

            # La última columna indica si ya existe una consulta.
            atendido = bool(paciente[-1])
            datos_paciente = paciente[:-1]

            valores = []
            for valor in datos_paciente:
                if hasattr(valor, "strftime"):
                    valor = valor.strftime("%d/%m/%Y")
                elif valor is None:
                    valor = ""
                valores.append(valor)

            if atendido:
                etiqueta = "atendido"
            else:
                etiqueta = "par" if indice % 2 == 0 else "impar"

            tabla.insert(
                "",
                tk.END,
                values=tuple(valores),
                tags=(etiqueta,)
            )

        if not pacientes:
            tk.Label(
                panel,
                text="Actualmente no tienes pacientes con citas asignadas.",
                font=("Segoe UI", 11),
                bg=CARD_BG,
                fg=TEXT_MUTED
            ).pack(anchor="w", pady=(15, 0))

        # Acciones disponibles después de seleccionar un paciente.
        def paciente_seleccionado():
            seleccion = tabla.selection()
            if not seleccion:
                return None
            try:
                pid = int(tabla.item(seleccion[0], "values")[0])
                return mapa_pacientes.get(pid)
            except (ValueError, TypeError, IndexError):
                return None

        def cambiar_estado_botones(event=None):
            estado = "normal" if paciente_seleccionado() else "disabled"
            btn_info.config(state=estado)
            btn_consulta.config(state=estado)

        def ver_info():
            p = paciente_seleccionado()
            if not p:
                return
            campos = (
                "ID", "Nombre completo", "Dirección", "Teléfono",
                "Fecha de nacimiento", "Sexo", "Edad", "Estatura"
            )
            modal = tk.Toplevel(self)
            modal.title("Información del paciente")
            modal.geometry("500x430")
            modal.configure(bg=CARD_BG)
            modal.transient(self)
            modal.grab_set()
            tk.Label(
                modal, text="Información del paciente",
                font=("Segoe UI", 17, "bold"), bg=CARD_BG, fg=TEXT_MAIN
            ).pack(anchor="w", padx=22, pady=(20, 12))
            cuerpo = tk.Frame(modal, bg=CARD_BG)
            cuerpo.pack(fill="both", expand=True, padx=22)
            for i, (campo, valor) in enumerate(zip(campos, p)):
                if hasattr(valor, "strftime"):
                    valor = valor.strftime("%d/%m/%Y")
                if valor is None:
                    valor = "No especificado"
                tk.Label(
                    cuerpo, text=f"{campo}:",
                    font=("Segoe UI", 10, "bold"),
                    bg=CARD_BG, fg=TEXT_MAIN
                ).grid(row=i, column=0, sticky="w", pady=6)
                tk.Label(
                    cuerpo, text=str(valor), font=("Segoe UI", 10),
                    bg=CARD_BG, fg=TEXT_MAIN, wraplength=300, justify="left"
                ).grid(row=i, column=1, sticky="w", padx=12, pady=6)
            tk.Button(
                modal, text="Cerrar", command=modal.destroy,
                bg="#e2e8f0", fg=TEXT_MAIN, relief="flat", padx=18, pady=8
            ).pack(anchor="e", padx=22, pady=16)

        def dar_consulta():
            p = paciente_seleccionado()
            if p:
                self.abrir_formulario_consulta_medica(p[0])

        btn_info = tk.Button(
            acciones, text="Ver información", command=ver_info,
            state="disabled", font=("Segoe UI", 10, "bold"),
            bg="#e2e8f0", fg=TEXT_MAIN, relief="flat",
            padx=16, pady=10, cursor="hand2"
        )
        btn_info.pack(side="left", padx=(0, 10))

        btn_consulta = tk.Button(
            acciones, text="Dar consulta médica", command=dar_consulta,
            state="disabled", font=("Segoe UI", 10, "bold"),
            bg="#0f766e", fg="white", relief="flat",
            padx=16, pady=10, cursor="hand2"
        )
        btn_consulta.pack(side="left")
        tabla.bind("<<TreeviewSelect>>", cambiar_estado_botones)


    def abrir_formulario_consulta_medica(self, id_paciente):
        """Abre el formulario para una cita del paciente y del médico en sesión."""
        if self.rol_actual != "medico" or not self.empleado_actual:
            messagebox.showerror("Acceso no autorizado", "Solo los médicos pueden registrar consultas.")
            return

        id_medico = self.empleado_actual.get("id_medico")
        if id_medico is None:
            messagebox.showerror("Error de sesión", "No se encontró el ID del médico.")
            return

        conn = conectar_bd()
        if conn is None:
            return
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT id_paciente, nombre_comp, direccion, telefono,
                           fecha_nac, sexo, edad, estatura
                    FROM public.paciente WHERE id_paciente = %s;
                """, (id_paciente,))
                paciente = cur.fetchone()

                cur.execute("""
                    SELECT id_medico, nombre_comp
                    FROM public.medico WHERE id_medico = %s;
                """, (id_medico,))
                medico = cur.fetchone()

                # Cada cita puede tener una sola consulta en esta implementación.
                cur.execute("""
                    SELECT c.id_cita, c.fecha, c.hora
                    FROM public.cita c
                    WHERE c.id_paciente = %s
                      AND c.id_medico = %s
                      AND NOT EXISTS (
                          SELECT 1 FROM public.consulta co
                          WHERE co.id_cita = c.id_cita
                      )
                    ORDER BY c.fecha DESC, c.hora DESC;
                """, (id_paciente, id_medico))
                citas = cur.fetchall()

                cur.execute("""
                    SELECT id_medicamento, nombre, presentacion,
                           via_administracion, fecha_caducidad
                    FROM public.medicamento
                    WHERE fecha_caducidad >= CURRENT_DATE
                    ORDER BY nombre;
                """)
                medicamentos = cur.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los datos:\n{e}")
            return
        finally:
            conn.close()

        if not paciente or not medico:
            messagebox.showerror("Error", "No se encontró el paciente o el médico.")
            return
        if not citas:
            messagebox.showwarning(
                "No hay citas disponibles",
                "El paciente no tiene citas sin consulta asignadas a tu usuario."
            )
            return
        if not medicamentos:
            messagebox.showwarning(
                "Sin medicamentos vigentes",
                "No hay medicamentos registrados con fecha de caducidad vigente."
            )
            return

        ventana = tk.Toplevel(self)
        ventana.title(f"Consulta médica - {paciente[1]}")
        ventana.geometry("760x780")
        ventana.minsize(680, 700)
        ventana.configure(bg=BG_COLOR)
        ventana.transient(self)
        ventana.grab_set()

        marco = tk.Frame(ventana, bg=BG_COLOR, padx=26, pady=22)
        marco.pack(fill="both", expand=True)

        tk.Label(
            marco, text="Registrar consulta médica",
            font=("Segoe UI", 20, "bold"), bg=BG_COLOR, fg=TEXT_MAIN
        ).pack(anchor="w", pady=(0, 6))
        tk.Label(
            marco, text=f"Paciente: {paciente[1]} (ID {paciente[0]})",
            font=("Segoe UI", 11, "bold"), bg=BG_COLOR, fg=TEXT_MAIN
        ).pack(anchor="w")
        tk.Label(
            marco, text=f"Médico: {medico[1]}",
            font=("Segoe UI", 10), bg=BG_COLOR, fg=TEXT_MUTED
        ).pack(anchor="w", pady=(2, 15))

        tk.Label(
            marco, text="Cita que se atenderá",
            font=("Segoe UI", 10, "bold"), bg=BG_COLOR, fg=TEXT_MAIN
        ).pack(anchor="w")
        opciones_citas = [
            f"Cita #{c[0]} | {c[1].strftime('%d/%m/%Y')} | {c[2].strftime('%H:%M')}"
            for c in citas
        ]
        combo_cita = ttk.Combobox(
            marco, values=opciones_citas, state="readonly", font=("Segoe UI", 10)
        )
        combo_cita.pack(fill="x", pady=(4, 14))
        combo_cita.current(0)

        tk.Label(
            marco, text="Diagnóstico y notas médicas",
            font=("Segoe UI", 10, "bold"), bg=BG_COLOR, fg=TEXT_MAIN
        ).pack(anchor="w")
        tk.Label(
            marco, text="Escribe las notas en texto libre; puedes utilizar varios párrafos.",
            font=("Segoe UI", 9), bg=BG_COLOR, fg=TEXT_MUTED
        ).pack(anchor="w", pady=(2, 5))

        area = tk.Frame(marco, bg=CARD_BG)
        area.pack(fill="both", expand=True, pady=(0, 14))
        txt = tk.Text(
            area, height=10, wrap="word", font=("Segoe UI", 10),
            relief="flat", padx=10, pady=10, undo=True
        )
        scroll = ttk.Scrollbar(area, orient="vertical", command=txt.yview)
        txt.configure(yscrollcommand=scroll.set)
        txt.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        tk.Label(
            marco, text="Medicamentos para la receta (puedes elegir varios)",
            font=("Segoe UI", 10, "bold"), bg=BG_COLOR, fg=TEXT_MAIN
        ).pack(anchor="w")
        tk.Label(
            marco,
            text="Mantén presionada la tecla Ctrl para elegir varios; usa Shift para seleccionar un rango.",
            font=("Segoe UI", 9), bg=BG_COLOR, fg=TEXT_MUTED
        ).pack(anchor="w", pady=(2, 5))

        opciones_med = [
            f"{m[1]} | {m[2]} | {m[3]} | ID {m[0]}" for m in medicamentos
        ]
        marco_lista = tk.Frame(marco, bg=BG_COLOR)
        marco_lista.pack(fill="x", pady=(0, 4))
        lista_med = tk.Listbox(
            marco_lista, selectmode=tk.EXTENDED, exportselection=False,
            height=min(6, max(3, len(opciones_med))),
            font=("Segoe UI", 10), relief="flat",
            bg="white", fg=TEXT_MAIN,
            selectbackground=PRIMARY_COLOR, selectforeground="white",
            activestyle="none", bd=1, highlightthickness=1,
            highlightbackground=BORDER_COLOR
        )
        scroll_med = ttk.Scrollbar(
            marco_lista, orient="vertical", command=lista_med.yview
        )
        lista_med.configure(yscrollcommand=scroll_med.set)
        lista_med.pack(side="left", fill="x", expand=True)
        scroll_med.pack(side="right", fill="y")
        for opcion in opciones_med:
            lista_med.insert(tk.END, opcion)

        detalle_med = tk.Label(
            marco, text="Selecciona uno o varios medicamentos para ver sus detalles.",
            font=("Segoe UI", 9), bg=BG_COLOR, fg=TEXT_MUTED,
            justify="left", wraplength=680
        )
        detalle_med.pack(anchor="w", pady=(0, 8))

        def refrescar_detalle(event=None):
            indices = lista_med.curselection()
            if not indices:
                detalle_med.config(text="No hay medicamentos seleccionados.")
                return
            lineas = []
            for i in indices:
                m = medicamentos[i]
                lineas.append(
                    f"{m[1]} — Presentación: {m[2]} | Vía: {m[3]} | "
                    f"Caducidad: {m[4].strftime('%d/%m/%Y')}"
                )
            detalle_med.config(text="\n".join(lineas))

        lista_med.bind("<<ListboxSelect>>", refrescar_detalle)

        def terminar():
            diagnostico = txt.get("1.0", "end-1c").strip()
            if not diagnostico:
                messagebox.showwarning(
                    "Falta el diagnóstico", "Escribe el diagnóstico o las notas.",
                    parent=ventana
                )
                txt.focus_set()
                return

            ic = combo_cita.current()
            indices_med = lista_med.curselection()
            if ic < 0 or not indices_med:
                messagebox.showwarning(
                    "Datos incompletos",
                    "Selecciona la cita y al menos un medicamento.",
                    parent=ventana
                )
                return

            cita = citas[ic]
            medicamentos_seleccionados = [medicamentos[i] for i in indices_med]
            ruta_pdf = filedialog.asksaveasfilename(
                parent=ventana, title="Guardar receta médica",
                defaultextension=".pdf",
                initialfile=f"receta_paciente_{id_paciente}_cita_{cita[0]}.pdf",
                filetypes=[("Archivo PDF", "*.pdf")]
            )
            if not ruta_pdf:
                return

            conn_save = conectar_bd()
            if conn_save is None:
                return

            id_consulta = None
            try:
                conn_save.autocommit = False
                with conn_save.cursor() as cur:
                    # La tabla no define DEFAULT para id_consulta.
                    # El bloqueo evita que dos médicos obtengan el mismo MAX+1.
                    cur.execute("""
                        LOCK TABLE public.consulta IN SHARE ROW EXCLUSIVE MODE;
                    """)
                    cur.execute("SELECT COALESCE(MAX(id_consulta), 0) + 1 FROM public.consulta;")
                    id_consulta = cur.fetchone()[0]

                    cur.execute("""
                        SELECT 1 FROM public.cita
                        WHERE id_cita = %s AND id_paciente = %s AND id_medico = %s
                        FOR UPDATE;
                    """, (cita[0], id_paciente, id_medico))
                    if cur.fetchone() is None:
                        raise ValueError("La cita ya no pertenece a este paciente y médico.")

                    cur.execute("SELECT 1 FROM public.consulta WHERE id_cita = %s;", (cita[0],))
                    if cur.fetchone():
                        raise ValueError("La cita ya cuenta con una consulta registrada.")

                    # Se conserva id_medicamento en consulta por compatibilidad
                    # con el esquema anterior; almacena el primer medicamento.
                    # La tabla intermedia guarda todos los medicamentos elegidos.
                    cur.execute("""
                        CREATE TABLE IF NOT EXISTS public.consulta_medicamento (
                            id_consulta INTEGER NOT NULL
                                REFERENCES public.consulta(id_consulta) ON DELETE CASCADE,
                            id_medicamento INTEGER NOT NULL
                                REFERENCES public.medicamento(id_medicamento),
                            PRIMARY KEY (id_consulta, id_medicamento)
                        );
                    """)

                    cur.execute("""
                        INSERT INTO public.consulta_medicamento
                            (id_consulta, id_medicamento)
                        SELECT co.id_consulta, co.id_medicamento
                        FROM public.consulta AS co
                        ON CONFLICT (id_consulta, id_medicamento) DO NOTHING;
                    """)

                    for medicamento in medicamentos_seleccionados:
                        cur.execute("""
                            SELECT 1 FROM public.medicamento
                            WHERE id_medicamento = %s
                              AND fecha_caducidad >= CURRENT_DATE;
                        """, (medicamento[0],))
                        if cur.fetchone() is None:
                            raise ValueError(
                                f"El medicamento '{medicamento[1]}' ya no está vigente o no existe."
                            )

                    cur.execute("""
                        INSERT INTO public.consulta
                            (id_consulta, id_cita, diagnostico, id_medicamento)
                        VALUES (%s, %s, %s, %s);
                    """, (
                        id_consulta, cita[0], diagnostico,
                        medicamentos_seleccionados[0][0]
                    ))

                    cur.executemany("""
                        INSERT INTO public.consulta_medicamento
                            (id_consulta, id_medicamento)
                        VALUES (%s, %s)
                        ON CONFLICT (id_consulta, id_medicamento) DO NOTHING;
                    """, [
                        (id_consulta, medicamento[0])
                        for medicamento in medicamentos_seleccionados
                    ])
                conn_save.commit()
            except Exception as e:
                conn_save.rollback()
                messagebox.showerror(
                    "Error al registrar", f"No se guardó la consulta:\n\n{e}",
                    parent=ventana
                )
                return
            finally:
                conn_save.close()

            try:
                self.generar_pdf_receta(
                    ruta_pdf, id_consulta, cita[0], paciente, medico,
                    diagnostico, medicamentos_seleccionados
                )
            except Exception as e:
                messagebox.showerror(
                    "PDF no generado",
                    "La consulta sí se guardó en PostgreSQL, pero falló la creación del PDF.\n\n"
                    f"{e}\n\nInstala reportlab con: pip install reportlab",
                    parent=ventana
                )
                ventana.destroy()
                self.mostrar_mis_pacientes()
                return

            messagebox.showinfo(
                "Consulta terminada",
                f"Consulta #{id_consulta} guardada correctamente.\n\nReceta PDF:\n{ruta_pdf}",
                parent=ventana
            )
            ventana.destroy()
            self.mostrar_mis_pacientes()

        botones = tk.Frame(marco, bg=BG_COLOR)
        botones.pack(fill="x", pady=(8, 0))
        tk.Button(
            botones, text="Cancelar", command=ventana.destroy,
            font=("Segoe UI", 10, "bold"), bg="#e2e8f0",
            fg=TEXT_MAIN, relief="flat", padx=16, pady=9
        ).pack(side="right", padx=(8, 0))
        tk.Button(
            botones, text="Terminar consulta y generar receta",
            command=terminar, font=("Segoe UI", 10, "bold"),
            bg="#0f766e", fg="white", relief="flat", padx=16, pady=9
        ).pack(side="right")

    def generar_pdf_receta(
        self, ruta_pdf, id_consulta, id_cita,
        paciente, medico, diagnostico, medicamentos
    ):
        """Genera una receta PDF a partir de los datos de PostgreSQL."""
        from xml.sax.saxutils import escape
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

        def fecha(valor):
            return valor.strftime("%d/%m/%Y") if valor else "No especificada"

        estilos = getSampleStyleSheet()
        titulo = ParagraphStyle(
            "TituloReceta", parent=estilos["Title"], alignment=TA_CENTER,
            fontSize=17, textColor=colors.HexColor("#123047"), spaceAfter=5
        )
        subtitulo = ParagraphStyle(
            "SubtituloReceta", parent=estilos["Normal"], alignment=TA_CENTER,
            fontSize=9, textColor=colors.HexColor("#526273"), spaceAfter=12
        )
        seccion = ParagraphStyle(
            "SeccionReceta", parent=estilos["Heading2"], fontSize=11,
            textColor=colors.HexColor("#123047"), spaceBefore=10, spaceAfter=6
        )
        normal = ParagraphStyle(
            "TextoReceta", parent=estilos["BodyText"], fontSize=9, leading=13
        )

        doc = SimpleDocTemplate(
            ruta_pdf, pagesize=letter,
            rightMargin=20*mm, leftMargin=20*mm,
            topMargin=18*mm, bottomMargin=18*mm,
            title=f"Receta médica - Consulta {id_consulta}",
            author=str(medico[1])
        )
        story = [
            Paragraph("NÚCLEO DE DIAGNÓSTICO", titulo),
            Paragraph("RECETA / REGISTRO DE CONSULTA MÉDICA", subtitulo),
            Paragraph(f"<b>Consulta:</b> {id_consulta} &nbsp;&nbsp; <b>Cita:</b> {id_cita}", normal),
            Paragraph("MÉDICO RESPONSABLE", seccion)
        ]

        def tabla_datos(filas):
            t = Table(filas, colWidths=[45*mm, 115*mm])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#edf2f7")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 7)
            ]))
            return t

        story.append(tabla_datos([
            ["Nombre del médico", str(medico[1])],
            ["ID del médico", str(medico[0])]
        ]))
        story.append(Paragraph("DATOS DEL PACIENTE", seccion))
        story.append(tabla_datos([
            ["Nombre completo", str(paciente[1])],
            ["ID del paciente", str(paciente[0])],
            ["Dirección", str(paciente[2] or "No especificada")],
            ["Teléfono", str(paciente[3] or "No especificado")],
            ["Fecha de nacimiento", fecha(paciente[4])],
            ["Sexo", str(paciente[5])],
            ["Edad", str(paciente[6])],
            ["Estatura", str(paciente[7]) if paciente[7] is not None else "No especificada"]
        ]))
        story.append(Paragraph("DIAGNÓSTICO Y NOTAS MÉDICAS", seccion))
        story.append(Paragraph(escape(diagnostico).replace("\n", "<br/>"), normal))
        story.append(Paragraph("MEDICAMENTOS REGISTRADOS", seccion))
        filas_medicamentos = [[
            "Nombre", "Presentación", "Vía de administración", "Caducidad"
        ]]
        for medicamento in medicamentos:
            filas_medicamentos.append([
                str(medicamento[1]), str(medicamento[2]),
                str(medicamento[3]), fecha(medicamento[4])
            ])
        tabla_medicamentos = Table(
            filas_medicamentos,
            colWidths=[48*mm, 48*mm, 48*mm, 25*mm],
            repeatRows=1
        )
        tabla_medicamentos.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#edf2f7")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 6)
        ]))
        story.append(tabla_medicamentos)
        story.extend([
            Spacer(1, 15*mm),
            Paragraph("Documento generado por el sistema Núcleo de Diagnóstico.", subtitulo)
        ])
        doc.build(story)

