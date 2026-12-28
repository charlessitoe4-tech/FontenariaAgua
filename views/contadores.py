
import customtkinter as ctk
from tkinter import messagebox
from datetime import date

from models.contador import (
    cadastrar_contador,
    listar_contadores,
    pesquisar_contadores,
    obter_clientes_activos,
    substituir_contador,
    alterar_estado_contador
)


class ContadoresView(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        self.criar_interface()
        self.carregar_contadores()

    # =====================================================
    # INTERFACE PRINCIPAL
    # =====================================================

    def criar_interface(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        header.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            header,
            text="Gestão de Contadores",
            font=ctk.CTkFont(size=27, weight="bold")
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="+ Novo Contador",
            width=160,
            height=40,
            command=self.abrir_formulario
        ).pack(side="right")

        # PESQUISA
        pesquisa_frame = ctk.CTkFrame(
            self,
            corner_radius=12
        )
        pesquisa_frame.pack(fill="x", pady=(0, 18))

        self.campo_pesquisa = ctk.CTkEntry(
            pesquisa_frame,
            placeholder_text=(
                "Pesquisar por número, cliente, código ou casa..."
            ),
            height=42
        )
        self.campo_pesquisa.pack(
            side="left",
            fill="x",
            expand=True,
            padx=12,
            pady=12
        )

        self.campo_pesquisa.bind(
            "<Return>",
            lambda event: self.pesquisar()
        )

        ctk.CTkButton(
            pesquisa_frame,
            text="Pesquisar",
            width=110,
            command=self.pesquisar
        ).pack(side="left", padx=5, pady=12)

        ctk.CTkButton(
            pesquisa_frame,
            text="Limpar",
            width=85,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "white"),
            command=self.carregar_contadores
        ).pack(side="left", padx=(5, 12), pady=12)

        self.label_total = ctk.CTkLabel(
            self,
            text="Contadores encontrados: 0",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.label_total.pack(anchor="w", pady=(0, 10))

        # TABELA
        self.tabela = ctk.CTkFrame(
            self,
            corner_radius=12
        )
        self.tabela.pack(fill="both", expand=True)

        self.pesos_colunas = [2, 2, 2, 1, 1, 2]

        for indice, peso in enumerate(self.pesos_colunas):
            self.tabela.grid_columnconfigure(
                indice,
                weight=peso,
                uniform="contador_colunas"
            )

        self.tabela.grid_rowconfigure(1, weight=1)

        cabecalhos = [
            "N.º Contador",
            "Cliente",
            "Código",
            "Instalação",
            "Estado",
            "Acções"
        ]

        for indice, texto in enumerate(cabecalhos):

            ctk.CTkLabel(
                self.tabela,
                text=texto,
                font=ctk.CTkFont(size=12, weight="bold"),
                fg_color=("gray85", "gray20"),
                corner_radius=5,
                height=42
            ).grid(
                row=0,
                column=indice,
                sticky="ew",
                padx=3,
                pady=5
            )

        self.lista_frame = ctk.CTkScrollableFrame(
            self.tabela,
            fg_color="transparent"
        )

        self.lista_frame.grid(
            row=1,
            column=0,
            columnspan=6,
            sticky="nsew",
            padx=5,
            pady=5
        )

    # =====================================================
    # LISTAGEM
    # =====================================================

    def carregar_contadores(self):

        self.campo_pesquisa.delete(0, "end")

        try:
            contadores = listar_contadores()
            self.mostrar_contadores(contadores)

        except Exception as erro:
            messagebox.showerror(
                "Erro",
                f"Não foi possível carregar os contadores:\n{erro}"
            )

    def pesquisar(self):

        termo = self.campo_pesquisa.get().strip()

        if not termo:
            self.carregar_contadores()
            return

        try:
            contadores = pesquisar_contadores(termo)
            self.mostrar_contadores(contadores)

        except Exception as erro:
            messagebox.showerror("Erro na pesquisa", str(erro))

    def mostrar_contadores(self, contadores):

        for widget in self.lista_frame.winfo_children():
            widget.destroy()

        self.label_total.configure(
            text=f"Contadores encontrados: {len(contadores)}"
        )

        if not contadores:
            ctk.CTkLabel(
                self.lista_frame,
                text="Nenhum contador encontrado.",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            ).pack(pady=35)
            return

        for contador in contadores:
            self.criar_linha(contador)

    def criar_linha(self, contador):

        linha = ctk.CTkFrame(
            self.lista_frame,
            corner_radius=8,
            fg_color=("gray95", "gray14")
        )
        linha.pack(fill="x", padx=2, pady=3)

        for indice, peso in enumerate(self.pesos_colunas):
            linha.grid_columnconfigure(
                indice,
                weight=peso,
                uniform="contador_colunas"
            )

        estados = {
            "ACTIVE": ("Activo", "#168A55"),
            "REMOVED": ("Removido", "#B7791F"),
            "DAMAGED": ("Danificado", "#C0392B")
        }

        estado_texto, estado_cor = estados.get(
            contador["status"],
            ("Desconhecido", "#777777")
        )

        valores = [
            contador["meter_number"],
            contador["full_name"],
            contador["client_code"],
            contador["installation_date"],
            estado_texto
        ]

        for coluna, valor in enumerate(valores):

            ctk.CTkLabel(
                linha,
                text=str(valor),
                anchor="w",
                font=ctk.CTkFont(size=12),
                text_color=(
                    estado_cor if coluna == 4
                    else ("gray10", "white")
                )
            ).grid(
                row=0,
                column=coluna,
                sticky="ew",
                padx=7,
                pady=13
            )

        botoes = ctk.CTkFrame(
            linha,
            fg_color="transparent"
        )
        botoes.grid(
            row=0,
            column=5,
            sticky="ew",
            padx=3,
            pady=5
        )

        botoes.grid_columnconfigure((0, 1), weight=1)

        if contador["status"] == "ACTIVE":

            ctk.CTkButton(
                botoes,
                text="Substituir",
                width=85,
                height=30,
                command=lambda c=contador: self.abrir_substituicao(c)
            ).grid(row=0, column=0, padx=2)

            ctk.CTkButton(
                botoes,
                text="Danificado",
                width=85,
                height=30,
                fg_color="#B7791F",
                hover_color="#95600F",
                command=lambda c=contador: self.marcar_danificado(c)
            ).grid(row=0, column=1, padx=2)

        else:

            ctk.CTkLabel(
                botoes,
                text="Sem operações disponíveis",
                text_color="gray",
                font=ctk.CTkFont(size=11)
            ).pack(pady=8)

    # =====================================================
    # FORMULÁRIO DE NOVO CONTADOR
    # =====================================================

    def abrir_formulario(self):

        try:
            clientes = obter_clientes_activos()

        except Exception as erro:
            messagebox.showerror("Erro", str(erro))
            return

        if not clientes:
            messagebox.showwarning(
                "Sem clientes",
                "Cadastre primeiro um cliente activo."
            )
            return

        janela = ctk.CTkToplevel(self)
        janela.title("Registar Contador")
        janela.geometry("520x430")
        janela.resizable(False, False)
        janela.transient(self.winfo_toplevel())
        janela.grab_set()

        ctk.CTkLabel(
            janela,
            text="Registar Novo Contador",
            font=ctk.CTkFont(size=23, weight="bold")
        ).pack(pady=(25, 20))

        mapa_clientes = {}

        opcoes = []

        for cliente in clientes:

            descricao = (
                f"{cliente['client_code']} - "
                f"{cliente['full_name']} - "
                f"{cliente['neighborhood']}"
            )

            mapa_clientes[descricao] = cliente["id"]
            opcoes.append(descricao)

        ctk.CTkLabel(
            janela,
            text="Seleccionar cliente",
            anchor="w"
        ).pack(fill="x", padx=35, pady=(5, 5))

        cliente_var = ctk.StringVar(value=opcoes[0])

        ctk.CTkOptionMenu(
            janela,
            values=opcoes,
            variable=cliente_var,
            height=40
        ).pack(fill="x", padx=35)

        ctk.CTkLabel(
            janela,
            text="Número do contador",
            anchor="w"
        ).pack(fill="x", padx=35, pady=(15, 5))

        campo_numero = ctk.CTkEntry(
            janela,
            height=40,
            placeholder_text="Ex.: CNT-000001"
        )
        campo_numero.pack(fill="x", padx=35)

        ctk.CTkLabel(
            janela,
            text="Data de instalação (AAAA-MM-DD)",
            anchor="w"
        ).pack(fill="x", padx=35, pady=(15, 5))

        campo_data = ctk.CTkEntry(
            janela,
            height=40
        )
        campo_data.pack(fill="x", padx=35)
        campo_data.insert(0, date.today().isoformat())

        def guardar():

            try:

                cliente_id = mapa_clientes[cliente_var.get()]

                resultado = cadastrar_contador(
                    cliente_id,
                    campo_numero.get(),
                    campo_data.get()
                )

                messagebox.showinfo(
                    "Sucesso",
                    (
                        "Contador registado com sucesso!\n\n"
                        f"Número: {resultado['meter_number']}"
                    ),
                    parent=janela
                )

                janela.destroy()
                self.carregar_contadores()

            except (ValueError, KeyError) as erro:

                messagebox.showwarning(
                    "Validação",
                    str(erro),
                    parent=janela
                )

            except Exception as erro:

                messagebox.showerror(
                    "Erro",
                    f"Não foi possível registar o contador:\n{erro}",
                    parent=janela
                )

        ctk.CTkButton(
            janela,
            text="Registar Contador",
            height=43,
            command=guardar
        ).pack(fill="x", padx=35, pady=25)

    # =====================================================
    # SUBSTITUIR CONTADOR
    # =====================================================

    def abrir_substituicao(self, contador):

        janela = ctk.CTkToplevel(self)
        janela.title("Substituir Contador")
        janela.geometry("480x360")
        janela.resizable(False, False)
        janela.transient(self.winfo_toplevel())
        janela.grab_set()

        ctk.CTkLabel(
            janela,
            text="Substituição de Contador",
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(pady=(25, 10))

        ctk.CTkLabel(
            janela,
            text=(
                f"Cliente: {contador['full_name']}\n"
                f"Contador actual: {contador['meter_number']}"
            )
        ).pack(pady=10)

        ctk.CTkLabel(
            janela,
            text="Número do novo contador"
        ).pack(pady=(10, 5))

        campo_numero = ctk.CTkEntry(
            janela,
            placeholder_text="Ex.: CNT-000015",
            height=40
        )
        campo_numero.pack(fill="x", padx=35)

        ctk.CTkLabel(
            janela,
            text="Data de substituição (AAAA-MM-DD)"
        ).pack(pady=(15, 5))

        campo_data = ctk.CTkEntry(
            janela,
            height=40
        )
        campo_data.pack(fill="x", padx=35)
        campo_data.insert(0, date.today().isoformat())

        def confirmar():

            try:

                resultado = substituir_contador(
                    contador["id"],
                    campo_numero.get(),
                    campo_data.get()
                )

                messagebox.showinfo(
                    "Sucesso",
                    (
                        "Contador substituído com sucesso!\n\n"
                        f"Novo contador: {resultado['meter_number']}"
                    ),
                    parent=janela
                )

                janela.destroy()
                self.carregar_contadores()

            except ValueError as erro:

                messagebox.showwarning(
                    "Validação",
                    str(erro),
                    parent=janela
                )

            except Exception as erro:

                messagebox.showerror(
                    "Erro",
                    str(erro),
                    parent=janela
                )

        ctk.CTkButton(
            janela,
            text="Confirmar Substituição",
            height=43,
            command=confirmar
        ).pack(fill="x", padx=35, pady=25)

    # =====================================================
    # MARCAR CONTADOR COMO DANIFICADO
    # =====================================================

    def marcar_danificado(self, contador):

        confirmar = messagebox.askyesno(
            "Confirmar operação",
            (
                f"Deseja marcar o contador "
                f"{contador['meter_number']} como danificado?\n\n"
                "O histórico será preservado."
            ),
            parent=self
        )

        if not confirmar:
            return

        try:

            alterar_estado_contador(
                contador["id"],
                "DAMAGED"
            )

            messagebox.showinfo(
                "Sucesso",
                "Contador marcado como danificado.",
                parent=self
            )

            self.carregar_contadores()

        except Exception as erro:

            messagebox.showerror(
                "Erro",
                str(erro),
                parent=self
            )
