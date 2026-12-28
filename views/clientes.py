
import customtkinter as ctk
from tkinter import messagebox

from models.cliente import (
    cadastrar_cliente,
    listar_clientes,
    pesquisar_clientes,
    atualizar_cliente,
    alterar_estado_cliente
)


class ClientesView(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        self.criar_interface()
        self.carregar_clientes()

    # =====================================================
    # INTERFACE PRINCIPAL
    # =====================================================

    def criar_interface(self):

        # CABEÇALHO
        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        header.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            header,
            text="Gestão de Clientes",
            font=ctk.CTkFont(
                size=27,
                weight="bold"
            )
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="+ Novo Cliente",
            width=150,
            height=40,
            corner_radius=8,
            command=self.abrir_formulario
        ).pack(side="right")

        # ÁREA DE PESQUISA
        pesquisa_frame = ctk.CTkFrame(
            self,
            corner_radius=12
        )
        pesquisa_frame.pack(
            fill="x",
            pady=(0, 18)
        )

        self.campo_pesquisa = ctk.CTkEntry(
            pesquisa_frame,
            placeholder_text=(
                "Pesquisar por nome, código, telefone ou casa..."
            ),
            height=42,
            font=ctk.CTkFont(size=13)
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
            height=40,
            command=self.pesquisar
        ).pack(
            side="left",
            padx=(0, 8),
            pady=12
        )

        ctk.CTkButton(
            pesquisa_frame,
            text="Limpar",
            width=85,
            height=40,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "white"),
            command=self.carregar_clientes
        ).pack(
            side="left",
            padx=(0, 12),
            pady=12
        )

        # TOTAL DE CLIENTES
        self.label_total = ctk.CTkLabel(
            self,
            text="Clientes registados: 0",
            font=ctk.CTkFont(
                size=14,
                weight="bold"
            )
        )

        self.label_total.pack(
            anchor="w",
            pady=(0, 10)
        )

        # TABELA PRINCIPAL
        self.tabela = ctk.CTkFrame(
            self,
            corner_radius=12
        )

        self.tabela.pack(
            fill="both",
            expand=True
        )

        # PROPORÇÕES DAS COLUNAS
        self.pesos_colunas = [1, 2, 1, 1, 1, 1, 2]

        for indice, peso in enumerate(self.pesos_colunas):
            self.tabela.grid_columnconfigure(
                indice,
                weight=peso,
                uniform="colunas"
            )

        self.tabela.grid_rowconfigure(
            1,
            weight=1
        )

        # CABEÇALHOS
        cabecalhos = [
            "Código",
            "Nome do cliente",
            "Telefone",
            "Bairro",
            "Casa",
            "Estado",
            "Acções"
        ]

        for indice, texto in enumerate(cabecalhos):

            ctk.CTkLabel(
                self.tabela,
                text=texto,
                font=ctk.CTkFont(
                    size=12,
                    weight="bold"
                ),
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

        # ÁREA DE LISTAGEM
        self.lista_frame = ctk.CTkScrollableFrame(
            self.tabela,
            fg_color="transparent"
        )

        self.lista_frame.grid(
            row=1,
            column=0,
            columnspan=7,
            sticky="nsew",
            padx=5,
            pady=5
        )

    # =====================================================
    # CARREGAR CLIENTES
    # =====================================================

    def carregar_clientes(self):

        self.campo_pesquisa.delete(0, "end")

        try:
            clientes = listar_clientes()
            self.mostrar_clientes(clientes)

        except Exception as erro:

            messagebox.showerror(
                "Erro",
                f"Não foi possível carregar os clientes:\n{erro}"
            )

    # =====================================================
    # PESQUISAR CLIENTES
    # =====================================================

    def pesquisar(self):

        termo = self.campo_pesquisa.get().strip()

        if not termo:
            self.carregar_clientes()
            return

        try:

            clientes = pesquisar_clientes(termo)

            self.mostrar_clientes(clientes)

        except Exception as erro:

            messagebox.showerror(
                "Erro na pesquisa",
                str(erro)
            )

    # =====================================================
    # MOSTRAR CLIENTES NA TABELA
    # =====================================================

    def mostrar_clientes(self, clientes):

        # Limpar listagem anterior
        for widget in self.lista_frame.winfo_children():
            widget.destroy()

        self.label_total.configure(
            text=f"Clientes encontrados: {len(clientes)}"
        )

        if not clientes:

            ctk.CTkLabel(
                self.lista_frame,
                text="Nenhum cliente encontrado.",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            ).pack(pady=35)

            return

        for cliente in clientes:

            self.criar_linha_cliente(cliente)

    # =====================================================
    # CRIAR LINHA DE CADA CLIENTE
    # =====================================================

    def criar_linha_cliente(self, cliente):

        linha = ctk.CTkFrame(
            self.lista_frame,
            corner_radius=8,
            fg_color=("gray95", "gray14")
        )

        linha.pack(
            fill="x",
            pady=3,
            padx=2
        )

        # CORRECÇÃO DO ALINHAMENTO DAS COLUNAS
        for indice, peso in enumerate(self.pesos_colunas):

            linha.grid_columnconfigure(
                indice,
                weight=peso,
                uniform="colunas"
            )

        # TRADUZIR ESTADO DO CLIENTE
        estados = {
            "ACTIVE": ("Activo", "#168A55"),
            "INACTIVE": ("Inactivo", "#B7791F"),
            "SUSPENDED": ("Suspenso", "#C0392B")
        }

        estado_texto, estado_cor = estados.get(
            cliente["status"],
            ("Desconhecido", "#777777")
        )

        valores = [
            cliente["client_code"],
            cliente["full_name"],
            cliente["phone"] or "-",
            cliente["neighborhood"],
            cliente["house_number"],
            estado_texto
        ]

        # MOSTRAR DADOS
        for coluna, valor in enumerate(valores):

            ctk.CTkLabel(
                linha,
                text=str(valor),
                anchor="w",
                font=ctk.CTkFont(size=12),
                text_color=(
                    estado_cor
                    if coluna == 5
                    else ("gray10", "white")
                )
            ).grid(
                row=0,
                column=coluna,
                sticky="ew",
                padx=7,
                pady=14
            )

        # ÁREA DE ACÇÕES
        botoes = ctk.CTkFrame(
            linha,
            fg_color="transparent"
        )

        botoes.grid(
            row=0,
            column=6,
            sticky="ew",
            padx=4,
            pady=5
        )

        botoes.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        # BOTÃO EDITAR
        ctk.CTkButton(
            botoes,
            text="Editar",
            width=65,
            height=30,
            corner_radius=6,
            command=lambda c=cliente: self.abrir_formulario(c)
        ).grid(
            row=0,
            column=0,
            padx=2
        )

        # BOTÃO ACTIVAR / DESACTIVAR
        if cliente["status"] == "ACTIVE":

            texto_estado = "Desactivar"
            cor_estado = "#B7791F"
            hover_estado = "#95600F"

        else:

            texto_estado = "Activar"
            cor_estado = "#168AAD"
            hover_estado = "#116B88"

        ctk.CTkButton(
            botoes,
            text=texto_estado,
            width=85,
            height=30,
            corner_radius=6,
            fg_color=cor_estado,
            hover_color=hover_estado,
            command=lambda c=cliente: self.alterar_estado(c)
        ).grid(
            row=0,
            column=1,
            padx=2
        )

    # =====================================================
    # FORMULÁRIO DE CADASTRO E EDIÇÃO
    # =====================================================

    def abrir_formulario(self, cliente=None):

        janela = ctk.CTkToplevel(self)

        janela.title(
            "Editar Cliente"
            if cliente
            else "Novo Cliente"
        )

        janela.geometry("520x620")
        janela.resizable(False, False)

        janela.transient(self.winfo_toplevel())
        janela.grab_set()

        titulo = (
            "Editar Cliente"
            if cliente
            else "Cadastrar Novo Cliente"
        )

        ctk.CTkLabel(
            janela,
            text=titulo,
            font=ctk.CTkFont(
                size=23,
                weight="bold"
            )
        ).pack(pady=(20, 15))

        if cliente:

            ctk.CTkLabel(
                janela,
                text=f"Código: {cliente['client_code']}",
                font=ctk.CTkFont(size=13),
                text_color="#168AAD"
            ).pack(pady=(0, 10))

        campos = {}

        definicoes = [
            ("full_name", "Nome completo *"),
            ("phone", "Telefone"),
            ("neighborhood", "Bairro *"),
            ("street", "Rua / Avenida"),
            ("house_number", "Número da casa *"),
            ("address_reference", "Referência da morada")
        ]

        # CRIAR CAMPOS DO FORMULÁRIO
        for chave, legenda in definicoes:

            ctk.CTkLabel(
                janela,
                text=legenda,
                anchor="w",
                font=ctk.CTkFont(size=13)
            ).pack(
                fill="x",
                padx=35,
                pady=(8, 3)
            )

            campo = ctk.CTkEntry(
                janela,
                height=38,
                placeholder_text=legenda,
                font=ctk.CTkFont(size=13)
            )

            campo.pack(
                fill="x",
                padx=35
            )

            if cliente:
                campo.insert(
                    0,
                    cliente[chave] or ""
                )

            campos[chave] = campo

        # =================================================
        # GUARDAR DADOS
        # =================================================

        def guardar():

            dados = {
                chave: campo.get()
                for chave, campo in campos.items()
            }

            try:

                if cliente:

                    atualizar_cliente(
                        cliente["id"],
                        dados
                    )

                    mensagem = (
                        "Cliente actualizado com sucesso!"
                    )

                else:

                    resultado = cadastrar_cliente(dados)

                    mensagem = (
                        "Cliente cadastrado com sucesso!\n\n"
                        f"Código: {resultado['client_code']}"
                    )

                messagebox.showinfo(
                    "Operação concluída",
                    mensagem,
                    parent=janela
                )

                janela.destroy()

                self.carregar_clientes()

            except ValueError as erro:

                messagebox.showwarning(
                    "Validação de dados",
                    str(erro),
                    parent=janela
                )

            except Exception as erro:

                messagebox.showerror(
                    "Erro",
                    f"Não foi possível guardar os dados:\n{erro}",
                    parent=janela
                )

        # BOTÃO GUARDAR
        ctk.CTkButton(
            janela,
            text=(
                "Guardar alterações"
                if cliente
                else "Cadastrar Cliente"
            ),
            height=43,
            corner_radius=8,
            font=ctk.CTkFont(
                size=14,
                weight="bold"
            ),
            command=guardar
        ).pack(
            fill="x",
            padx=35,
            pady=25
        )

    # =====================================================
    # ACTIVAR / DESACTIVAR CLIENTES
    # =====================================================

    def alterar_estado(self, cliente):

        estado_atual = cliente["status"]

        if estado_atual == "ACTIVE":

            novo_estado = "INACTIVE"
            acao = "desactivar"

        else:

            novo_estado = "ACTIVE"
            acao = "reactivar"

        confirmar = messagebox.askyesno(
            "Confirmar operação",
            (
                f"Deseja {acao} o cliente "
                f"{cliente['full_name']}?"
            ),
            parent=self
        )

        if not confirmar:
            return

        try:

            alterar_estado_cliente(
                cliente["id"],
                novo_estado
            )

            messagebox.showinfo(
                "Sucesso",
                "Estado do cliente actualizado com sucesso!",
                parent=self
            )

            self.carregar_clientes()

        except Exception as erro:

            messagebox.showerror(
                "Erro",
                f"Não foi possível actualizar o cliente:\n{erro}",
                parent=self
            )
