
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

        self.pack(fill="both", expand=True, padx=25, pady=25)

        self.criar_interface()
        self.carregar_clientes()

    def criar_interface(self):

        # Cabeçalho
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))

        titulo = ctk.CTkLabel(
            header,
            text="Gestão de Clientes",
            font=ctk.CTkFont(size=27, weight="bold")
        )
        titulo.pack(side="left")

        botao_novo = ctk.CTkButton(
            header,
            text="+ Novo Cliente",
            width=150,
            height=40,
            command=self.abrir_formulario
        )
        botao_novo.pack(side="right")

        # Pesquisa
        pesquisa_frame = ctk.CTkFrame(self, corner_radius=12)
        pesquisa_frame.pack(fill="x", pady=(0, 15))

        self.campo_pesquisa = ctk.CTkEntry(
            pesquisa_frame,
            placeholder_text="Pesquisar por nome, código, telefone ou casa...",
            height=42
        )
        self.campo_pesquisa.pack(
            side="left", fill="x", expand=True, padx=12, pady=12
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
        ).pack(side="left", padx=(0, 8), pady=12)

        ctk.CTkButton(
            pesquisa_frame,
            text="Limpar",
            width=85,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "white"),
            command=self.carregar_clientes
        ).pack(side="left", padx=(0, 12), pady=12)

        # Contador de clientes
        self.label_total = ctk.CTkLabel(
            self,
            text="Clientes registados",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.label_total.pack(anchor="w", pady=(0, 10))

        # Cabeçalho da tabela
        tabela = ctk.CTkFrame(self, corner_radius=12)
        tabela.pack(fill="both", expand=True)

        colunas = [
            ("Código", 1),
            ("Nome do cliente", 2),
            ("Telefone", 1),
            ("Bairro", 1),
            ("Casa", 1),
            ("Estado", 1),
            ("Acções", 2)
        ]

        for coluna, peso in colunas:
            tabela.grid_columnconfigure(
                colunas.index((coluna, peso)),
                weight=peso
            )

        for indice, (coluna, _) in enumerate(colunas):
            ctk.CTkLabel(
                tabela,
                text=coluna,
                font=ctk.CTkFont(size=12, weight="bold"),
                fg_color=("gray85", "gray20"),
                corner_radius=5,
                height=38
            ).grid(
                row=0,
                column=indice,
                sticky="ew",
                padx=3,
                pady=5
            )

        self.lista_frame = ctk.CTkScrollableFrame(
            tabela,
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

        tabela.grid_rowconfigure(1, weight=1)

    def carregar_clientes(self):

        self.campo_pesquisa.delete(0, "end")
        clientes = listar_clientes()

        self.mostrar_clientes(clientes)

    def pesquisar(self):

        termo = self.campo_pesquisa.get().strip()

        if not termo:
            self.carregar_clientes()
            return

        clientes = pesquisar_clientes(termo)
        self.mostrar_clientes(clientes)
        for indice, cliente in enumerate(clientes):
            pesos = [1, 2, 1, 1, 1, 1, 2]

for coluna, peso in enumerate(pesos):
    linha.grid_columnconfigure(coluna, weight=peso)

    def mostrar_clientes(self, clientes):

        for widget in self.lista_frame.winfo_children():
            widget.destroy()

        self.label_total.configure(
            text=f"Clientes encontrados: {len(clientes)}"
        )

        if not clientes:
            ctk.CTkLabel(
                self.lista_frame,
                text="Nenhum cliente encontrado.",
                font=ctk.CTkFont(size=14)
            ).pack(pady=30)
            return

        for indice, cliente in enumerate(clientes):

            linha = ctk.CTkFrame(
                self.lista_frame,
                fg_color=("gray95", "gray14"),
                corner_radius=8
            )
            linha.pack(fill="x", pady=3)

            valores = [
                cliente["client_code"],
                cliente["full_name"],
                cliente["phone"] or "-",
                cliente["neighborhood"],
                cliente["house_number"],
                cliente["status"]
            ]

            for coluna, valor in enumerate(valores):

                ctk.CTkLabel(
                    linha,
                    text=str(valor),
                    anchor="w",
                    font=ctk.CTkFont(size=12)
                ).grid(
                    row=0,
                    column=coluna,
                    sticky="ew",
                    padx=7,
                    pady=12
                )

            botoes = ctk.CTkFrame(
                linha,
                fg_color="transparent"
            )
            botoes.grid(row=0, column=6, padx=5, pady=5)

            ctk.CTkButton(
                botoes,
                text="Editar",
                width=65,
                height=30,
                command=lambda c=cliente: self.abrir_formulario(c)
            ).pack(side="left", padx=2)

            texto_estado = (
                "Desactivar"
                if cliente["status"] == "ACTIVE"
                else "Activar"
            )

            ctk.CTkButton(
                botoes,
                text=texto_estado,
                width=85,
                height=30,
                fg_color="#B7791F" if texto_estado == "Desactivar" else "#168AAD",
                hover_color="#95600F",
                command=lambda c=cliente: self.alterar_estado(c)
            ).pack(side="left", padx=2)

    def abrir_formulario(self, cliente=None):

        janela = ctk.CTkToplevel(self)
        janela.title(
            "Editar Cliente" if cliente else "Novo Cliente"
        )
        janela.geometry("520x620")
        janela.resizable(False, False)
        janela.transient(self.winfo_toplevel())
        janela.grab_set()

        titulo = "Editar Cliente" if cliente else "Cadastrar Novo Cliente"

        ctk.CTkLabel(
            janela,
            text=titulo,
            font=ctk.CTkFont(size=23, weight="bold")
        ).pack(pady=(20, 15))

        if cliente:
            ctk.CTkLabel(
                janela,
                text=f"Código: {cliente['client_code']}",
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

        for chave, legenda in definicoes:

            ctk.CTkLabel(
                janela,
                text=legenda,
                anchor="w"
            ).pack(fill="x", padx=35, pady=(8, 3))

            campo = ctk.CTkEntry(
                janela,
                height=38,
                placeholder_text=legenda
            )
            campo.pack(fill="x", padx=35)

            if cliente:
                campo.insert(0, cliente[chave] or "")

            campos[chave] = campo

        def guardar():

            dados = {
                chave: campo.get()
                for chave, campo in campos.items()
            }

            try:
                if cliente:
                    atualizar_cliente(cliente["id"], dados)
                    mensagem = "Cliente actualizado com sucesso!"
                else:
                    resultado = cadastrar_cliente(dados)
                    mensagem = (
                        f"Cliente cadastrado com sucesso!\n"
                        f"Código: {resultado['client_code']}"
                    )

                messagebox.showinfo("Sucesso", mensagem)
                janela.destroy()
                self.carregar_clientes()

            except ValueError as erro:
                messagebox.showwarning("Validação", str(erro))

            except Exception as erro:
                messagebox.showerror(
                    "Erro",
                    f"Não foi possível guardar os dados:\n{erro}"
                )

        ctk.CTkButton(
            janela,
            text="Guardar alterações" if cliente else "Cadastrar Cliente",
            height=43,
            command=guardar
        ).pack(fill="x", padx=35, pady=25)

    def alterar_estado(self, cliente):

        estado_atual = cliente["status"]

        novo_estado = (
            "INACTIVE" if estado_atual == "ACTIVE" else "ACTIVE"
        )

        acao = "desactivar" if novo_estado == "INACTIVE" else "reactivar"

        confirmar = messagebox.askyesno(
            "Confirmar operação",
            f"Deseja {acao} o cliente {cliente['full_name']}?"
        )

        if not confirmar:
            return

        try:
            alterar_estado_cliente(cliente["id"], novo_estado)

            messagebox.showinfo(
                "Sucesso",
                "Estado do cliente actualizado!"
            )

            self.carregar_clientes()

        except Exception as erro:
            messagebox.showerror("Erro", str(erro))
