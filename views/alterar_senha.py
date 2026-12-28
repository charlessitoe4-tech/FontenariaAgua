
import customtkinter as ctk
from tkinter import messagebox

from models.utilizador import alterar_senha_utilizador
from services.sessao import Sessao


class AlterarSenhaView(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(
            master,
            fg_color="#F1F5F9",
            corner_radius=0
        )

        self.pack(fill="both", expand=True)

        self.criar_interface()

    def criar_interface(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        painel = ctk.CTkFrame(
            self,
            width=520,
            fg_color="white",
            corner_radius=16,
            border_width=1,
            border_color="#E2E8F0"
        )

        painel.grid(
            row=0,
            column=0,
            padx=25,
            pady=30
        )

        painel.grid_propagate(False)
        painel.configure(height=590)

        ctk.CTkLabel(
            painel,
            text="🔐 Alterar palavra-passe",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color="#102C46"
        ).pack(pady=(35, 8))

        ctk.CTkLabel(
            painel,
            text="Actualize as credenciais da sua conta.",
            font=ctk.CTkFont(size=13),
            text_color="#64748B"
        ).pack(pady=(0, 25))

        self.senha_actual = self.criar_campo(
            painel,
            "Palavra-passe actual"
        )

        self.nova_senha = self.criar_campo(
            painel,
            "Nova palavra-passe"
        )

        self.confirmar_senha = self.criar_campo(
            painel,
            "Confirmar nova palavra-passe"
        )

        self.mostrar_senhas = ctk.BooleanVar(value=False)

        ctk.CTkCheckBox(
            painel,
            text="Mostrar palavras-passe",
            variable=self.mostrar_senhas,
            command=self.alternar_visibilidade,
            font=ctk.CTkFont(size=12),
            text_color="#475569",
            fg_color="#168AAD",
            hover_color="#116B87"
        ).pack(
            anchor="w",
            padx=40,
            pady=(5, 20)
        )

        ctk.CTkLabel(
            painel,
            text=(
                "A palavra-passe deve ter pelo menos 8 caracteres, "
                "uma maiúscula, uma minúscula e um número."
            ),
            font=ctk.CTkFont(size=11),
            text_color="#64748B",
            wraplength=420,
            justify="left"
        ).pack(
            padx=40,
            pady=(0, 20)
        )

        self.botao_guardar = ctk.CTkButton(
            painel,
            text="Guardar nova palavra-passe",
            height=46,
            corner_radius=9,
            fg_color="#168AAD",
            hover_color="#116B87",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.guardar
        )

        self.botao_guardar.pack(
            fill="x",
            padx=40,
            pady=(5, 30)
        )

    def criar_campo(self, parent, texto):

        ctk.CTkLabel(
            parent,
            text=texto,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#334155"
        ).pack(
            anchor="w",
            padx=40,
            pady=(8, 5)
        )

        campo = ctk.CTkEntry(
            parent,
            width=420,
            height=43,
            show="*",
            placeholder_text=texto,
            corner_radius=8,
            border_color="#CBD5E1"
        )

        campo.pack(padx=40, pady=(0, 8))

        return campo

    def alternar_visibilidade(self):

        mostrar = "" if self.mostrar_senhas.get() else "*"

        self.senha_actual.configure(show=mostrar)
        self.nova_senha.configure(show=mostrar)
        self.confirmar_senha.configure(show=mostrar)

    def guardar(self):

        senha_actual = self.senha_actual.get()
        nova_senha = self.nova_senha.get()
        confirmar_senha = self.confirmar_senha.get()

        if not senha_actual or not nova_senha or not confirmar_senha:
            messagebox.showwarning(
                "Campos obrigatórios",
                "Preencha todos os campos.",
                parent=self
            )
            return

        if nova_senha != confirmar_senha:
            messagebox.showerror(
                "Palavras-passe diferentes",
                "A confirmação não corresponde à nova palavra-passe.",
                parent=self
            )
            return

        utilizador = Sessao.exigir_sessao()

        try:
            alterar_senha_utilizador(
                utilizador["id"],
                senha_actual,
                nova_senha
            )

            messagebox.showinfo(
                "Sucesso",
                "A palavra-passe foi alterada com sucesso.",
                parent=self
            )

            self.senha_actual.delete(0, "end")
            self.nova_senha.delete(0, "end")
            self.confirmar_senha.delete(0, "end")

        except ValueError as erro:
            messagebox.showerror(
                "Não foi possível alterar",
                str(erro),
                parent=self
            )

        except Exception as erro:
            messagebox.showerror(
                "Erro",
                f"Ocorreu um erro ao alterar a palavra-passe:\n{erro}",
                parent=self
            )
