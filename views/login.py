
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

        self.pack(fill="both", expand=True)

        self.criar_interface()

    def criar_interface(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        painel = ctk.CTkFrame(
            self,
            width=430,
            height=520,
            corner_radius=20,
            fg_color="white",
            border_width=1,
            border_color="#E2E8F0"
        )

        painel.grid(
            row=0,
            column=0,
            padx=20,
            pady=30
        )

        painel.grid_propagate(False)

        ctk.CTkLabel(
            painel,
            text="💧",
            font=ctk.CTkFont(size=48),
            text_color="#168AAD"
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            painel,
            text="FONTENARIA ÁGUA",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#102C46"
        ).pack(pady=(0, 5))

        ctk.CTkLabel(
            painel,
            text="Sistema de Gestão de Água",
            font=ctk.CTkFont(size=13),
            text_color="#64748B"
        ).pack(pady=(0, 30))

        ctk.CTkLabel(
            painel,
            text="Iniciar sessão",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#102C46"
        ).pack(pady=(0, 20))

        ctk.CTkLabel(
            painel,
            text="Nome de utilizador",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#334155"
        ).pack(anchor="w", padx=45)

        self.campo_username = ctk.CTkEntry(
            painel,
            width=340,
            height=45,
            placeholder_text="Introduza o nome de utilizador",
            corner_radius=8,
            border_color="#CBD5E1",
            fg_color="#F8FAFC",
            text_color="#102C46"
        )

        self.campo_username.pack(pady=(6, 18))

        ctk.CTkLabel(
            painel,
            text="Palavra-passe",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#334155"
        ).pack(anchor="w", padx=45)

        self.campo_password = ctk.CTkEntry(
            painel,
            width=340,
            height=45,
            placeholder_text="Introduza a palavra-passe",
            show="*",
            corner_radius=8,
            border_color="#CBD5E1",
            fg_color="#F8FAFC",
            text_color="#102C46"
        )

        self.campo_password.pack(pady=(6, 8))

        self.mostrar_senha = ctk.BooleanVar(value=False)

        ctk.CTkCheckBox(
            painel,
            text="Mostrar palavra-passe",
            variable=self.mostrar_senha,
            command=self.alternar_visibilidade,
            font=ctk.CTkFont(size=11),
            text_color="#64748B",
            fg_color="#168AAD",
            hover_color="#126782"
        ).pack(anchor="w", padx=45, pady=(0, 18))

        self.botao_entrar = ctk.CTkButton(
            painel,
            text="ENTRAR NO SISTEMA",
            width=340,
            height=46,
            corner_radius=8,
            fg_color="#168AAD",
            hover_color="#126782",
            text_color="white",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.entrar
        )

        self.botao_entrar.pack(pady=(5, 15))

        ctk.CTkLabel(
            painel,
            text="Acesso restrito a utilizadores autorizados",
            font=ctk.CTkFont(size=10),
            text_color="#94A3B8"
        ).pack(pady=(5, 0))

        self.campo_username.bind(
            "<Return>",
            lambda event: self.campo_password.focus()
        )

        self.campo_password.bind(
            "<Return>",
            lambda event: self.entrar()
        )

        self.campo_username.focus()

    def alternar_visibilidade(self):

        if self.mostrar_senha.get():
            self.campo_password.configure(show="")
        else:
            self.campo_password.configure(show="*")

    def entrar(self):

        username = self.campo_username.get().strip()
        password = self.campo_password.get()

        if not username or not password:

            messagebox.showwarning(
                "Campos obrigatórios",
                "Introduza o nome de utilizador e a palavra-passe.",
                parent=self
            )

            return

        self.botao_entrar.configure(
            state="disabled",
            text="A autenticar..."
        )

        try:

            utilizador = autenticar_utilizador(
                username,
                password
            )

            if utilizador is None:

                messagebox.showerror(
                    "Acesso negado",
                    "Nome de utilizador ou palavra-passe incorrectos.\n"
                    "Verifique também se a conta está activa.",
                    parent=self
                )

                self.campo_password.delete(0, "end")
                self.campo_password.focus()

                return

            self.on_login(utilizador)

        except Exception as erro:

            messagebox.showerror(
                "Erro de autenticação",
                f"Não foi possível iniciar sessão:\n{erro}",
                parent=self
            )

        finally:

            if self.winfo_exists():

                self.botao_entrar.configure(
                    state="normal",
                    text="ENTRAR NO SISTEMA"
                )
