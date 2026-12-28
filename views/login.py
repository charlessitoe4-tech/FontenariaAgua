
import customtkinter as ctk
from tkinter import messagebox

from models.utilizador import autenticar_utilizador


class LoginView(ctk.CTkFrame):

    def __init__(self, master, on_login):

        super().__init__(
            master,
            fg_color="#F1F5F9",
            corner_radius=0
        )

        self.on_login = on_login

        self.pack(
            fill="both",
            expand=True
        )

        self.criar_interface()

    # =====================================================
    # CONSTRUIR INTERFACE DE LOGIN
    # =====================================================

    def criar_interface(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # PAINEL PRINCIPAL

        painel = ctk.CTkFrame(
            self,
            width=600,
            height=630,
            corner_radius=20,
            fg_color="white",
            border_width=1,
            border_color="#E2E8F0"
        )

        painel.grid(
            row=0,
            column=0,
            padx=20,
            pady=25
        )

        painel.grid_propagate(False)

        # FORMULÁRIO INTERNO

        form = ctk.CTkFrame(
            painel,
            fg_color="transparent"
        )

        form.pack(
            fill="both",
            expand=True,
            padx=80,
            pady=25
        )

        # CABEÇALHO

        ctk.CTkLabel(
            form,
            text="💧",
            font=ctk.CTkFont(size=48),
            text_color="#168AAD"
        ).pack(pady=(15, 5))

        ctk.CTkLabel(
            form,
            text="FONTENARIA ÁGUA",
            font=ctk.CTkFont(
                size=24,
                weight="bold"
            ),
            text_color="#102C46"
        ).pack(pady=(0, 4))

        ctk.CTkLabel(
            form,
            text="Sistema de Gestão de Água",
            font=ctk.CTkFont(size=13),
            text_color="#64748B"
        ).pack(pady=(0, 22))

        ctk.CTkLabel(
            form,
            text="Iniciar sessão",
            font=ctk.CTkFont(
                size=20,
                weight="bold"
            ),
            text_color="#102C46"
        ).pack(pady=(0, 18))

        # NOME DE UTILIZADOR

        ctk.CTkLabel(
            form,
            text="Nome de utilizador",
            font=ctk.CTkFont(
                size=12,
                weight="bold"
            ),
            text_color="#334155"
        ).pack(anchor="w")

        self.campo_username = ctk.CTkEntry(
            form,
            width=440,
            height=44,
            placeholder_text="Introduza o nome de utilizador",
            corner_radius=8,
            border_color="#CBD5E1",
            fg_color="#F8FAFC",
            text_color="#102C46",
            font=ctk.CTkFont(size=13)
        )

        self.campo_username.pack(
            fill="x",
            pady=(6, 16)
        )

        # PALAVRA-PASSE

        ctk.CTkLabel(
            form,
            text="Palavra-passe",
            font=ctk.CTkFont(
                size=12,
                weight="bold"
            ),
            text_color="#334155"
        ).pack(anchor="w")

        self.campo_password = ctk.CTkEntry(
            form,
            width=440,
            height=44,
            placeholder_text="Introduza a palavra-passe",
            show="*",
            corner_radius=8,
            border_color="#CBD5E1",
            fg_color="#F8FAFC",
            text_color="#102C46",
            font=ctk.CTkFont(size=13)
        )

        self.campo_password.pack(
            fill="x",
            pady=(6, 8)
        )

        # MOSTRAR / OCULTAR PALAVRA-PASSE

        self.mostrar_senha = ctk.BooleanVar(
            value=False
        )

        ctk.CTkCheckBox(
            form,
            text="Mostrar palavra-passe",
            variable=self.mostrar_senha,
            command=self.alternar_visibilidade,
            font=ctk.CTkFont(size=12),
            text_color="#64748B",
            fg_color="#168AAD",
            hover_color="#126782",
            border_color="#CBD5E1",
            border_width=2,
            checkmark_color="white"
        ).pack(
            anchor="w",
            pady=(0, 18)
        )

        # BOTÃO DE ENTRADA

        self.botao_entrar = ctk.CTkButton(
            form,
            text="ENTRAR NO SISTEMA",
            width=440,
            height=46,
            corner_radius=8,
            fg_color="#168AAD",
            hover_color="#126782",
            text_color="white",
            font=ctk.CTkFont(
                size=14,
                weight="bold"
            ),
            command=self.entrar
        )

        self.botao_entrar.pack(
            fill="x",
            pady=(0, 14)
        )

        # RODAPÉ

        ctk.CTkLabel(
            form,
            text="Acesso restrito a utilizadores autorizados",
            font=ctk.CTkFont(size=11),
            text_color="#94A3B8"
        ).pack(anchor="center")

        # ATALHOS DE TECLADO

        self.campo_username.bind(
            "<Return>",
            lambda event: self.campo_password.focus()
        )

        self.campo_password.bind(
            "<Return>",
            lambda event: self.entrar()
        )

        self.campo_username.focus()

    # =====================================================
    # MOSTRAR / OCULTAR PALAVRA-PASSE
    # =====================================================

    def alternar_visibilidade(self):

        if self.mostrar_senha.get():

            self.campo_password.configure(
                show=""
            )

        else:

            self.campo_password.configure(
                show="*"
            )

    # =====================================================
    # AUTENTICAÇÃO DO UTILIZADOR
    # =====================================================

    def entrar(self):

        username = self.campo_username.get().strip()
        password = self.campo_password.get()

        # VALIDAR CAMPOS

        if not username or not password:

            messagebox.showwarning(
                "Campos obrigatórios",
                "Introduza o nome de utilizador e a palavra-passe.",
                parent=self
            )

            return

        # BLOQUEAR BOTÃO DURANTE AUTENTICAÇÃO

        self.botao_entrar.configure(
            state="disabled",
            text="A autenticar..."
        )

        self.update_idletasks()

        try:

            # CONSULTAR BASE DE DADOS

            utilizador = autenticar_utilizador(
                username,
                password
            )

            # CREDENCIAIS INVÁLIDAS

            if utilizador is None:

                messagebox.showerror(
                    "Acesso negado",
                    "Nome de utilizador ou palavra-passe incorrectos.\n\n"
                    "Verifique também se a sua conta está activa.",
                    parent=self
                )

                self.campo_password.delete(
                    0,
                    "end"
                )

                self.campo_password.focus()

                self.botao_entrar.configure(
                    state="normal",
                    text="ENTRAR NO SISTEMA"
                )

                return

            # CREDENCIAIS CORRECTAS
            # O MAIN.PY RECEBE O UTILIZADOR E INICIA A SESSÃO.

            self.on_login(utilizador)

        except Exception as erro:

            messagebox.showerror(
                "Erro de autenticação",
                f"Não foi possível iniciar sessão:\n\n{erro}",
                parent=self
            )

            self.botao_entrar.configure(
                state="normal",
                text="ENTRAR NO SISTEMA"
            )
