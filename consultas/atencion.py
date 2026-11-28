import calendar
import datetime
import os
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog

from config.conexion import conectar_bd
from gui.estilos import (
    BG_COLOR, CARD_BG, PRIMARY_COLOR, TEXT_MAIN, TEXT_MUTED, BORDER_COLOR
)

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False


class AtencionConsulta:
    """Flujo de agenda/calendario del médico y registro de consulta + receta PDF en la misma ventana."""

    def _init_consulta_estado(self):
        self.cita_seleccionada = None
        self.paciente_actual = None
        self.medicamentos_map = {}
        self.medicamentos_receta = []
        self.ultima_consulta_guardada = None
        self.citas_medico = []
        self.fechas_con_cita = set()
        self.fecha_filtro = None

        hoy = datetime.date.today()
        self.cal_anio = hoy.year
        self.cal_mes = hoy.month

    def _obtener_id_medico(self):
        emp = getattr(self, "empleado_actual", None) or {}
        return emp.get("id_medico") or emp.get("id_empleado")

    def _obtener_nombre_medico(self):
        emp = getattr(self, "empleado_actual", None) or {}
        return emp.get("nombre_comp", "Médico")

    # ------------------------------------------------------------------
    # SECCIÓN 1: Calendario y Citas Agendadas del Médico en Sesión
    # ------------------------------------------------------------------
    def mostrar_citas_y_consulta(self):
        self._init_consulta_estado()
        self.limpiar_contenedor()
        self.crear_barra_superior(self.main_container)

        id_medico = self._obtener_id_medico()
        nombre_medico = self._obtener_nombre_medico()

        contenedor = tk.Frame(self.main_container, bg=BG_COLOR)
        contenedor.pack(fill="both", expand=True, padx=25, pady=15)

        header = tk.Frame(contenedor, bg=BG_COLOR)
        header.pack(fill="x", pady=(0, 12))

        tk.Button(
            header,
            text="← Volver al Menú",
            font=("Segoe UI", 10, "bold"),
            bg="#475569",
            fg="white",
            relief="flat",
            padx=12,
            pady=5,
            cursor="hand2",
            command=self.mostrar_dashboard
        ).pack(side="left")

        tk.Label(
            header,
            text=f"Citas Agendadas — {nombre_medico}",
            font=("Segoe UI", 17, "bold"),
            bg=BG_COLOR,
            fg=TEXT_MAIN
        ).pack(side="left", padx=20)

        cuerpo = tk.Frame(contenedor, bg=BG_COLOR)
        cuerpo.pack(fill="both", expand=True)
        cuerpo.columnconfigure(0, weight=1)
        cuerpo.columnconfigure(1, weight=2)

        # --- Izquierda: Calendario ---
        card_cal = tk.Frame(
            cuerpo, bg=CARD_BG, relief="flat", bd=1,
            highlightbackground=BORDER_COLOR, highlightthickness=1
        )
        card_cal.grid(row=0, column=0, sticky="nsew", padx=(0, 10), ipadx=12, ipady=12)

        nav_cal = tk.Frame(card_cal, bg=CARD_BG)
        nav_cal.pack(fill="x", padx=8, pady=(4, 8))

        tk.Button(
            nav_cal, text="◀", font=("Segoe UI", 10, "bold"),
            bg="#e2e8f0", fg=TEXT_MAIN, relief="flat", width=3,
            cursor="hand2", command=self._mes_anterior
        ).pack(side="left")

        self.lbl_mes_anio = tk.Label(
            nav_cal, text="", font=("Segoe UI", 12, "bold"),
            bg=CARD_BG, fg=PRIMARY_COLOR
        )
        self.lbl_mes_anio.pack(side="left", expand=True)

        tk.Button(
            nav_cal, text="▶", font=("Segoe UI", 10, "bold"),
            bg="#e2e8f0", fg=TEXT_MAIN, relief="flat", width=3,
            cursor="hand2", command=self._mes_siguiente
        ).pack(side="right")

        self.frame_dias_cal = tk.Frame(card_cal, bg=CARD_BG)
        self.frame_dias_cal.pack(fill="x", padx=6)

        tk.Label(
            card_cal,
            text="• Días sombreados: citas asignadas",
            font=("Segoe UI", 9),
            bg=CARD_BG,
            fg=TEXT_MUTED
        ).pack(anchor="w", padx=10, pady=(8, 4))

        tk.Button(
            card_cal,
            text="Ver Todas Mis Citas",
            font=("Segoe UI", 10, "bold"),
            bg="#475569",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self._limpiar_filtro_fecha
        ).pack(fill="x", padx=10, pady=(4, 0))

        # --- Derecha: Pacientes Agendados + Botón Registro de Consulta ---
        card_lista = tk.Frame(
            cuerpo, bg=CARD_BG, relief="flat", bd=1,
            highlightbackground=BORDER_COLOR, highlightthickness=1
        )
        card_lista.grid(row=0, column=1, sticky="nsew", padx=(10, 0), ipadx=12, ipady=12)

        top_lista = tk.Frame(card_lista, bg=CARD_BG)
        top_lista.pack(fill="x", padx=12, pady=(4, 6))

        self.lbl_subtitulo_citas = tk.Label(
            top_lista,
            text="Pacientes asignados en agenda",
            font=("Segoe UI", 12, "bold"),
            bg=CARD_BG,
            fg=PRIMARY_COLOR
        )
        self.lbl_subtitulo_citas.pack(side="left")

        estilo_tree = ttk.Style()
        estilo_tree.configure("Agenda.Treeview", rowheight=32, font=("Segoe UI", 10))
        estilo_tree.configure("Agenda.Treeview.Heading", font=("Segoe UI", 10, "bold"))

        columnas = ("id_cita", "id_paciente", "paciente", "fecha", "hora")
        self.tree_citas = ttk.Treeview(
            card_lista,
            columns=columnas,
            show="headings",
            height=6,
            style="Agenda.Treeview"
        )
        encabezados = {
            "id_cita": ("Cita", 60, False),
            "id_paciente": ("ID Pac.", 70, False),
            "paciente": ("Paciente", 280, True),
            "fecha": ("Fecha", 110, False),
            "hora": ("Hora", 95, False),
        }
        for col, (texto, ancho, estirar) in encabezados.items():
            self.tree_citas.heading(col, text=texto)
            self.tree_citas.column(
                col,
                width=ancho,
                stretch=estirar,
                anchor="center" if ancho < 150 else "w"
            )

        scroll_x = ttk.Scrollbar(
            card_lista, orient="horizontal", command=self.tree_citas.xview
        )
        self.tree_citas.configure(xscrollcommand=scroll_x.set)

        self.tree_citas.pack(fill="both", expand=True, padx=12, pady=(6, 0))
        scroll_x.pack(fill="x", padx=12, pady=(0, 4))
        self.tree_citas.bind("<<TreeviewSelect>>", self._on_seleccionar_cita)

        pie_accion = tk.Frame(card_lista, bg=CARD_BG)
        pie_accion.pack(fill="x", padx=12, pady=(8, 4))

        self.lbl_paciente_elegido = tk.Label(
            pie_accion,
            text="Selecciona un paciente de la agenda.",
            font=("Segoe UI", 10),
            bg=CARD_BG,
            fg=TEXT_MUTED
        )
        self.lbl_paciente_elegido.pack(side="left")

        self.btn_registro_consulta = tk.Button(
            pie_accion,
            text="Registro de Consulta →",
            font=("Segoe UI", 10, "bold"),
            bg="#15803d",
            fg="white",
            relief="flat",
            padx=16,
            pady=7,
            state="disabled",
            cursor="hand2",
            command=self.mostrar_seccion_registro_consulta
        )
        self.btn_registro_consulta.pack(side="right")

        self._cargar_citas_medico(id_medico)
        self._renderizar_calendario()
        self._poblar_tabla_citas()

    def _mes_anterior(self):
        if self.cal_mes == 1:
            self.cal_mes = 12
            self.cal_anio -= 1
        else:
            self.cal_mes -= 1
        self._renderizar_calendario()

    def _mes_siguiente(self):
        if self.cal_mes == 12:
            self.cal_mes = 1
            self.cal_anio += 1
        else:
            self.cal_mes += 1
        self._renderizar_calendario()

    def _limpiar_filtro_fecha(self):
        self.fecha_filtro = None
        self.lbl_subtitulo_citas.config(text="Pacientes asignados en agenda (todas las fechas)")
        self._poblar_tabla_citas()

    def _seleccionar_dia_calendario(self, fecha_iso):
        self.fecha_filtro = fecha_iso
        self.lbl_subtitulo_citas.config(text=f"Citas agendadas para el {fecha_iso}")
        self._poblar_tabla_citas()

    def _renderizar_calendario(self):
        for w in self.frame_dias_cal.winfo_children():
            w.destroy()

        meses_es = [
            "", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
            "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
        ]
        self.lbl_mes_anio.config(text=f"{meses_es[self.cal_mes]} {self.cal_anio}")

        dias_semana = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
        for idx, d in enumerate(dias_semana):
            tk.Label(
                self.frame_dias_cal, text=d, font=("Segoe UI", 9, "bold"),
                bg=CARD_BG, fg=TEXT_MUTED, width=4
            ).grid(row=0, column=idx, padx=2, pady=3)

        cal = calendar.Calendar(firstweekday=0)
        semanas = cal.monthdayscalendar(self.cal_anio, self.cal_mes)

        for fila_idx, semana in enumerate(semanas, start=1):
            for col_idx, dia in enumerate(semana):
                if dia == 0:
                    tk.Label(
                        self.frame_dias_cal, text="", bg=CARD_BG, width=4
                    ).grid(row=fila_idx, column=col_idx, padx=2, pady=2)
                    continue

                fecha_iso = f"{self.cal_anio:04d}-{self.cal_mes:02d}-{dia:02d}"
                tiene_cita = fecha_iso in self.fechas_con_cita
                es_filtro = (fecha_iso == self.fecha_filtro)

                if es_filtro:
                    bg_btn, fg_btn = PRIMARY_COLOR, "white"
                elif tiene_cita:
                    bg_btn, fg_btn = "#dcfce7", "#14532d"
                else:
                    bg_btn, fg_btn = "#f1f5f9", TEXT_MAIN

                tk.Button(
                    self.frame_dias_cal,
                    text=str(dia),
                    font=("Segoe UI", 9, "bold" if tiene_cita or es_filtro else "normal"),
                    bg=bg_btn,
                    fg=fg_btn,
                    relief="flat",
                    width=4,
                    cursor="hand2",
                    command=lambda f=fecha_iso: self._seleccionar_dia_calendario(f)
                ).grid(row=fila_idx, column=col_idx, padx=2, pady=2)

    def _cargar_citas_medico(self, id_medico):
        self.citas_medico.clear()
        self.fechas_con_cita.clear()

        conexion = conectar_bd()
        if not conexion:
            return
        try:
            with conexion.cursor() as cur:
                cur.execute("""
                    SELECT c.id_cita, p.id_paciente, p.nombre_comp, c.fecha, c.hora
                    FROM public.cita c
                    INNER JOIN public.paciente p ON p.id_paciente = c.id_paciente
                    WHERE c.id_medico = %s
                    ORDER BY c.fecha, c.hora, c.id_cita;
                """, (id_medico,))
                for id_cita, id_pac, nom_pac, fecha_val, hora_val in cur.fetchall():
                    fecha_str = str(fecha_val)
                    hora_str = str(hora_val)
                    self.citas_medico.append({
                        "id_cita": id_cita,
                        "id_paciente": id_pac,
                        "nombre_paciente": nom_pac,
                        "fecha": fecha_str,
                        "hora": hora_str,
                    })
                    self.fechas_con_cita.add(fecha_str)
        except Exception as e:
            messagebox.showerror("Error al cargar citas", str(e))
        finally:
            conexion.close()

    def _poblar_tabla_citas(self):
        for item in self.tree_citas.get_children():
            self.tree_citas.delete(item)

        for cita in self.citas_medico:
            if self.fecha_filtro and cita["fecha"] != self.fecha_filtro:
                continue
            self.tree_citas.insert(
                "", "end",
                values=(
                    cita["id_cita"],
                    cita["id_paciente"],
                    cita["nombre_paciente"],
                    cita["fecha"],
                    cita["hora"],
                )
            )

        self.cita_seleccionada = None
        self.paciente_actual = None
        self.btn_registro_consulta.config(state="disabled")
        self.lbl_paciente_elegido.config(text="Selecciona un paciente de la agenda.")

    def _on_seleccionar_cita(self, _event=None):
        sel = self.tree_citas.selection()
        if not sel:
            return
        valores = self.tree_citas.item(sel[0], "values")
        self.cita_seleccionada = {
            "id_cita": valores[0],
            "id_paciente": valores[1],
            "nombre_paciente": valores[2],
            "fecha": valores[3],
            "hora": valores[4],
        }
        self._cargar_paciente_completo(valores[1])
        self.lbl_paciente_elegido.config(
            text=f"Seleccionado: {valores[2]} (Cita #{valores[0]} · {valores[3]} {valores[4]})",
            fg=TEXT_MAIN
        )
        self.btn_registro_consulta.config(state="normal")

    def _cargar_paciente_completo(self, id_paciente):
        conexion = conectar_bd()
        if not conexion:
            return
        try:
            with conexion.cursor() as cur:
                cur.execute("""
                    SELECT id_paciente, nombre_comp
                    FROM public.paciente
                    WHERE id_paciente = %s;
                """, (id_paciente,))
                pac = cur.fetchone()
                if pac:
                    self.paciente_actual = {
                        "id_paciente": pac[0],
                        "nombre_comp": pac[1],
                    }
        except Exception as e:
            messagebox.showerror("Error al cargar paciente", str(e))
        finally:
            conexion.close()

    def _cargar_medicamentos(self):
        self.medicamentos_map.clear()
        valores = []
        conexion = conectar_bd()
        if not conexion:
            return
        try:
            with conexion.cursor() as cur:
                cur.execute("""
                    SELECT id_medicamento, nombre, via_administracion, presentacion
                    FROM public.medicamento
                    ORDER BY id_medicamento;
                """)
                for med_id, nombre, via, pres in cur.fetchall():
                    etiqueta = f"{med_id} - {nombre} ({pres}, {via})"
                    valores.append(etiqueta)
                    self.medicamentos_map[etiqueta] = {
                        "id": med_id,
                        "nombre": nombre,
                        "via": via,
                        "presentacion": pres,
                    }
            self.combo_medicamento["values"] = valores
            if valores:
                self.combo_medicamento.current(0)
        except Exception as e:
            messagebox.showerror("Error al cargar medicamentos", str(e))
        finally:
            conexion.close()

    # ------------------------------------------------------------------
    # SECCIÓN 2: Registro de Consulta, Expediente y Receta en la Misma Ventana
    # ------------------------------------------------------------------
    def mostrar_seccion_registro_consulta(self):
        if not self.cita_seleccionada or not self.paciente_actual:
            messagebox.showwarning("Sin selección", "Selecciona primero un paciente de la agenda.")
            return

        self.medicamentos_receta = []
        self.ultima_consulta_guardada = None
        self.limpiar_contenedor()
        self.crear_barra_superior(self.main_container)

        pac = self.paciente_actual
        cita = self.cita_seleccionada

        area = self.crear_area_desplazable(padx=40, pady=25)

        header = tk.Frame(area, bg=BG_COLOR)
        header.pack(fill="x", pady=(0, 14))

        tk.Button(
            header,
            text="← Volver a la Agenda",
            font=("Segoe UI", 10, "bold"),
            bg="#475569",
            fg="white",
            relief="flat",
            padx=12,
            pady=5,
            cursor="hand2",
            command=self.mostrar_citas_y_consulta
        ).pack(side="left")

        tk.Label(
            header,
            text=f"Registro de Consulta — {pac['nombre_comp']}",
            font=("Segoe UI", 17, "bold"),
            bg=BG_COLOR,
            fg=TEXT_MAIN
        ).pack(side="left", padx=20)

        tk.Label(
            header,
            text=f"Cita #{cita['id_cita']} · {cita['fecha']} {cita['hora']}",
            font=("Segoe UI", 11, "bold"),
            bg=BG_COLOR,
            fg=PRIMARY_COLOR
        ).pack(side="right")

        # 1. Expediente en general (sin dirección ni datos numéricos sueltos)
        card_exp = tk.Frame(
            area, bg=CARD_BG, relief="flat", bd=1,
            highlightbackground=BORDER_COLOR, highlightthickness=1
        )
        card_exp.pack(fill="x", pady=(0, 14), ipadx=16, ipady=12)

        tk.Label(
            card_exp, text="Expediente General del Paciente",
            font=("Segoe UI", 12, "bold"), bg=CARD_BG, fg=PRIMARY_COLOR
        ).pack(anchor="w", pady=(0, 4))

        tk.Label(
            card_exp,
            text=f"Paciente: {pac['nombre_comp']}",
            font=("Segoe UI", 10, "bold"),
            bg=CARD_BG,
            fg=TEXT_MAIN
        ).pack(anchor="w", pady=(0, 6))

        tk.Label(
            card_exp, text="Notas Generales del Expediente:",
            font=("Segoe UI", 10, "bold"), bg=CARD_BG, fg=TEXT_MAIN
        ).pack(anchor="w", pady=(2, 2))

        self.txt_expediente = scrolledtext.ScrolledText(
            card_exp, height=3, font=("Segoe UI", 10), wrap="word"
        )
        self.txt_expediente.pack(fill="x")

        # 2. Lo ocurrido en la cita y diagnóstico
        card_clinica = tk.Frame(
            area, bg=CARD_BG, relief="flat", bd=1,
            highlightbackground=BORDER_COLOR, highlightthickness=1
        )
        card_clinica.pack(fill="x", pady=(0, 14), ipadx=16, ipady=12)

        tk.Label(
            card_clinica, text="Lo Ocurrido en la Cita:",
            font=("Segoe UI", 10, "bold"), bg=CARD_BG, fg=PRIMARY_COLOR
        ).pack(anchor="w", pady=(0, 2))

        self.txt_ocurrido = scrolledtext.ScrolledText(
            card_clinica, height=3, font=("Segoe UI", 10), wrap="word"
        )
        self.txt_ocurrido.pack(fill="x", pady=(0, 8))

        tk.Label(
            card_clinica, text="Diagnóstico:",
            font=("Segoe UI", 10, "bold"), bg=CARD_BG, fg=PRIMARY_COLOR
        ).pack(anchor="w", pady=(0, 2))

        self.txt_diagnostico = scrolledtext.ScrolledText(
            card_clinica, height=3, font=("Segoe UI", 10), wrap="word"
        )
        self.txt_diagnostico.pack(fill="x")

        # 3. Receta: acumular uno o varios medicamentos
        card_med = tk.Frame(
            area, bg=CARD_BG, relief="flat", bd=1,
            highlightbackground=BORDER_COLOR, highlightthickness=1
        )
        card_med.pack(fill="x", pady=(0, 14), ipadx=16, ipady=12)

        tk.Label(
            card_med, text="Medicamentos de la Receta",
            font=("Segoe UI", 12, "bold"), bg=CARD_BG, fg=PRIMARY_COLOR
        ).pack(anchor="w", pady=(0, 6))

        fila1 = tk.Frame(card_med, bg=CARD_BG)
        fila1.pack(fill="x", pady=3)

        tk.Label(
            fila1, text="Medicamento:", font=("Segoe UI", 10, "bold"), bg=CARD_BG
        ).pack(side="left")
        self.combo_medicamento = ttk.Combobox(fila1, state="readonly", width=36)
        self.combo_medicamento.pack(side="left", padx=(6, 18))

        tk.Label(
            fila1, text="Días:", font=("Segoe UI", 10, "bold"), bg=CARD_BG
        ).pack(side="left")
        self.entry_dias = tk.Entry(fila1, width=8, font=("Segoe UI", 10))
        self.entry_dias.pack(side="left", padx=(6, 0))

        fila2 = tk.Frame(card_med, bg=CARD_BG)
        fila2.pack(fill="x", pady=6)

        tk.Label(
            fila2, text="Horario suministro:", font=("Segoe UI", 10, "bold"), bg=CARD_BG
        ).pack(side="left")
        self.entry_horario = tk.Entry(fila2, width=32, font=("Segoe UI", 10))
        self.entry_horario.pack(side="left", padx=(6, 14))

        tk.Button(
            fila2,
            text="➕ Agregar a la Receta",
            font=("Segoe UI", 10, "bold"),
            bg=PRIMARY_COLOR,
            fg="white",
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2",
            command=self._agregar_medicamento_a_receta
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            fila2,
            text="Quitar Seleccionado",
            font=("Segoe UI", 9, "bold"),
            bg="#64748b",
            fg="white",
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
            command=self._quitar_medicamento_receta
        ).pack(side="left")

        self.lista_receta = tk.Listbox(
            card_med,
            height=4,
            font=("Segoe UI", 10),
            selectmode="browse"
        )
        self.lista_receta.pack(fill="x", pady=(8, 0))

        # 4. Guardar Consulta y Descargar Receta PDF
        acciones = tk.Frame(area, bg=BG_COLOR)
        acciones.pack(fill="x", pady=(4, 16))

        tk.Button(
            acciones,
            text="Guardar Consulta",
            font=("Segoe UI", 10, "bold"),
            bg="#0284c7",
            fg="white",
            relief="flat",
            padx=16,
            pady=8,
            cursor="hand2",
            command=self._guardar_consulta_seccion
        ).pack(side="left", padx=(0, 12))

        tk.Button(
            acciones,
            text="Generar y Descargar Receta (receta.pdf)",
            font=("Segoe UI", 10, "bold"),
            bg="#15803d",
            fg="white",
            relief="flat",
            padx=16,
            pady=8,
            cursor="hand2",
            command=self._generar_y_descargar_receta
        ).pack(side="left")

        self._cargar_medicamentos()

    def _agregar_medicamento_a_receta(self):
        med_key = self.combo_medicamento.get().strip()
        dias = self.entry_dias.get().strip()
        horario = self.entry_horario.get().strip()

        if not med_key or not dias or not horario:
            messagebox.showwarning(
                "Datos del medicamento incompletos",
                "Selecciona un medicamento e indica días de tratamiento y horario de suministro."
            )
            return

        med = self.medicamentos_map[med_key]
        item = {
            "id": med["id"],
            "nombre": med["nombre"],
            "via": med["via"],
            "presentacion": med["presentacion"],
            "dias": dias,
            "horario": horario,
        }
        self.medicamentos_receta.append(item)
        self._refrescar_lista_receta()

        self.entry_dias.delete(0, "end")
        self.entry_horario.delete(0, "end")

    def _quitar_medicamento_receta(self):
        sel = self.lista_receta.curselection()
        if not sel:
            return
        idx = sel[0]
        self.medicamentos_receta.pop(idx)
        self._refrescar_lista_receta()

    def _refrescar_lista_receta(self):
        self.lista_receta.delete(0, "end")
        for i, m in enumerate(self.medicamentos_receta, start=1):
            texto = (
                f"{i}. {m['nombre']} ({m['presentacion']}, {m['via']}) "
                f"— {m['dias']} días | Horario: {m['horario']}"
            )
            self.lista_receta.insert("end", texto)

    def _obtener_lista_medicamentos_final(self):
        # Si el usuario llenó campos pero no dio clic en Agregar, los toma también
        if not self.medicamentos_receta:
            med_key = self.combo_medicamento.get().strip()
            dias = self.entry_dias.get().strip()
            horario = self.entry_horario.get().strip()
            if med_key and dias and horario:
                med = self.medicamentos_map[med_key]
                return [{
                    "id": med["id"],
                    "nombre": med["nombre"],
                    "via": med["via"],
                    "presentacion": med["presentacion"],
                    "dias": dias,
                    "horario": horario,
                }]
        return list(self.medicamentos_receta)

    def _guardar_consulta_seccion(self):
        expediente = self.txt_expediente.get("1.0", "end").strip()
        ocurrido = self.txt_ocurrido.get("1.0", "end").strip()
        diagnostico = self.txt_diagnostico.get("1.0", "end").strip()
        meds = self._obtener_lista_medicamentos_final()

        if not ocurrido or not diagnostico or not meds:
            messagebox.showwarning(
                "Campos incompletos",
                "Completa lo ocurrido en la cita, el diagnóstico y agrega al menos un medicamento con días y horario."
            )
            return

        lineas_tratamiento = [
            f"{m['nombre']} ({m['presentacion']}, {m['via']}) | Días: {m['dias']} | Horario: {m['horario']}"
            for m in meds
        ]
        detalle_tratamiento = " ; ".join(lineas_tratamiento)
        historial_completo = (
            f"Diagnóstico: {diagnostico}\n"
            f"Ocurrido en la cita: {ocurrido}\n"
            f"Expediente general: {expediente or 'Sin notas adicionales'}\n"
            f"Tratamiento: {detalle_tratamiento}"
        )

        conexion = conectar_bd()
        if not conexion:
            return
        try:
            with conexion.cursor() as cur:
                cur.execute("""
                    INSERT INTO public.consulta (id_cita, diagnostico, tratamiento)
                    VALUES (%s, %s, %s)
                    RETURNING id_consulta;
                """, (self.cita_seleccionada["id_cita"], historial_completo, detalle_tratamiento))
                id_consulta = cur.fetchone()[0]
            conexion.commit()

            self.ultima_consulta_guardada = {
                "id_consulta": id_consulta,
                "paciente": self.paciente_actual["nombre_comp"],
                "medico": self._obtener_nombre_medico(),
                "expediente": expediente or "Sin notas adicionales",
                "ocurrido": ocurrido,
                "diagnostico": diagnostico,
                "medicamentos": meds,
            }
            messagebox.showinfo(
                "Consulta guardada",
                f"Consulta #{id_consulta} registrada correctamente."
            )
        except Exception as e:
            conexion.rollback()
            messagebox.showerror("Error al guardar consulta", str(e))
        finally:
            conexion.close()

    def _generar_y_descargar_receta(self):
        if not self.ultima_consulta_guardada:
            self._guardar_consulta_seccion()
            if not self.ultima_consulta_guardada:
                return

        if not HAS_REPORTLAB:
            messagebox.showerror(
                "Falta reportlab",
                "Instala reportlab con: python -m pip install reportlab"
            )
            return

        ruta_guardado = filedialog.asksaveasfilename(
            title="Descargar Receta Médica",
            initialfile="receta.pdf",
            defaultextension=".pdf",
            filetypes=[("Archivo PDF", "*.pdf")]
        )
        if not ruta_guardado:
            return

        datos = self.ultima_consulta_guardada

        try:
            c = canvas.Canvas(ruta_guardado, pagesize=letter)
            ancho, alto = letter

            logo_path = os.path.join("recursos", "LogoND.png")
            if os.path.exists(logo_path):
                c.drawImage(
                    ImageReader(logo_path),
                    50, alto - 105, width=110, height=50,
                    preserveAspectRatio=True, mask="auto"
                )

            c.setFont("Helvetica-Bold", 16)
            c.drawString(180, alto - 70, "NÚCLEO DE DIAGNÓSTICO")
            c.setFont("Helvetica", 11)
            c.drawString(180, alto - 88, "Receta Médica")

            c.line(50, alto - 115, ancho - 50, alto - 115)

            y = alto - 145
            c.setFont("Helvetica-Bold", 11)
            c.drawString(50, y, f"Paciente: {datos['paciente']}")
            y -= 20
            c.drawString(50, y, f"Médico: {datos['medico']}")
            y -= 28

            c.setFont("Helvetica-Bold", 11)
            c.drawString(50, y, "Medicamentos Indicados:")
            y -= 18
            c.setFont("Helvetica", 10)
            for idx, m in enumerate(datos["medicamentos"], start=1):
                c.drawString(
                    65, y,
                    f"{idx}. {m['nombre']} ({m['presentacion']}, {m['via']}) — {m['dias']} días | Horario: {m['horario']}"
                )
                y -= 16

            y -= 12
            c.setFont("Helvetica-Bold", 11)
            c.drawString(50, y, "Diagnóstico:")
            y -= 16
            c.setFont("Helvetica", 10)
            for linea in datos["diagnostico"].splitlines():
                c.drawString(65, y, linea[:95])
                y -= 14

            y -= 8
            c.setFont("Helvetica-Bold", 11)
            c.drawString(50, y, "Lo ocurrido en la cita:")
            y -= 16
            c.setFont("Helvetica", 10)
            for linea in datos["ocurrido"].splitlines():
                c.drawString(65, y, linea[:95])
                y -= 14

            y -= 8
            c.setFont("Helvetica-Bold", 11)
            c.drawString(50, y, "Expediente general:")
            y -= 16
            c.setFont("Helvetica", 10)
            for linea in datos["expediente"].splitlines():
                c.drawString(65, y, linea[:95])
                y -= 14

            c.save()
            messagebox.showinfo(
                "Receta descargada",
                f"Receta guardada en:\n{ruta_guardado}"
            )
        except Exception as e:
            messagebox.showerror("Error al generar PDF", str(e))