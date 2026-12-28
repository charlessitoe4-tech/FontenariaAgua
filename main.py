
import customtkinter as ctk
from tkinter import messagebox

from views.login import LoginView
from views.clientes import ClientesView
from views.contadores import ContadoresView
from views.alterar_senha import AlterarSenhaView

from services.sessao import Sessao


class FontenariaApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.title("Fontenaria Água | Sistema de Gestão")
        self.geometry("1250x780")
        self.minsize(1050, 650)

        self.protocol(
            "WM_DELETE_WINDOW",
            self.fechar_aplicacao
        )

        self.login_view = None
        self.menu = None
        self.conteudo = None

        self.mostrar_login()

    # =====================================================
    # TELA DE LOGIN
    # =====================================================

    def mostrar_login(self):

        self.limpar_janela()

        self.login_view = LoginView(
            self,
            self.iniciar_sessao
        )

    # =====================================================
    # INICIAR SESSÃO
    # =====================================================

    def iniciar_sessao(self, utilizador):

        Sessao.iniciar(utilizador)

        self.mostrar_dashboard()

    # =====================================================
    # PAINEL PRINCIPAL
    # =====================================================

    def mostrar_dashboard(self):

        self.limpar_janela()

        self.criar_menu()

        self.conteudo = ctk.CTkFrame(
            self,
            fg_color="#F1F5F9",
            corner_radius=0
        )

        self.conteudo.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.abrir_clientes()

    # =====================================================
    # MENU LATERAL
    # =====================================================

    def criar_menu(self):

        utilizador = Sessao.exigir_sessao()

        self.menu = ctk.CTkFrame(
            self,
            width=245,
            corner_radius=0,
            fg_color="#102C46"
        )

        self.menu.pack(
            side="left",
            fill="y"
        )

        self.menu.pack_propagate(False)

        ctk.CTkLabel(
            self.menu,
            text="💧 FONTENARIA",
            font=ctk.CTkFont(
                size=21,
                weight="bold"
            ),
            text_color="white"
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            self.menu,
            text="Sistema de Gestão de Água",
            font=ctk.CTkFont(size=11),
            text_color="#B8DCEB"
        ).pack(pady=(0, 30))

        ctk.CTkFrame(
            self.menu,
            height=1,
            fg_color="#31516B"
        ).pack(fill="x", padx=15, pady=5)

        opcoes = [
            ("Clientes", self.abrir_clientes),
            ("Contadores", self.abrir_contadores),
            ("Alterar palavra-passe", self.abrir_alterar_senha)
        ]

        for texto, comando in opcoes:

            ctk.CTkButton(
                self.menu,
                text=texto,
                anchor="w",
                height=45,
                corner_radius=8,
                fg_color="transparent",
                hover_color="#168AAD",
                text_color="white",
                font=ctk.CTkFont(size=14),
                command=comando
            ).pack(
                fill="x",
                padx=15,
                pady=4
            )

        ctk.CTkFrame(
            self.menu,
            height=1,
            fg_color="#31516B"
        ).pack(fill="x", padx=15, pady=(20, 12))

        ctk.CTkLabel(
            self.menu,
            text=utilizador["full_name"],
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="white",
            wraplength=205
        ).pack(padx=15, pady=(5, 3))

        perfil = (
            "Administrador"
            if utilizador["role"] == "ADMIN"
            else "Operador"
        )

        ctk.CTkLabel(
            self.menu,
            text=perfil,
            font=ctk.CTkFont(size=11),
            text_color="#B8DCEB"
        ).pack(pady=(0, 15))

        ctk.CTkButton(
            self.menu,
            text="Terminar sessão",
            anchor="w",
            height=42,
            corner_radius=8,
            fg_color="#A83232",
            hover_color="#842525",
            text_color="white",
            font=ctk.CTkFont(size=13),
            command=self.terminar_sessao
        ).pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=(5, 15)
        )

        ctk.CTkLabel(
            self.menu,
            text="VERSÃO 1.0",
            text_color="#B8DCEB",
            font=ctk.CTkFont(size=10)
        ).pack(
            side="bottom",
            pady=8
        )

    # =====================================================
    # LIMPAR JANELA
    # =====================================================

    def limpar_janela(self):

        for widget in self.winfo_children():
            widget.destroy()

    # =====================================================
    # LIMPAR CONTEÚDO
    # =====================================================

    def limpar_conteudo(self):

        if self.conteudo is None:
            return

        for widget in self.conteudo.winfo_children():
            widget.destroy()

    # =====================================================
    # ABRIR CLIENTES
    # =====================================================

    def abrir_clientes(self):

        if not Sessao.esta_activa():
            return

        self.limpar_conteudo()

        ClientesView(self.conteudo)

    # =====================================================
    # ABRIR CONTADORES
    # =====================================================

    def abrir_contadores(self):

        if not Sessao.esta_activa():
            return

        self.limpar_conteudo()

        ContadoresView(self.conteudo)

    # =====================================================
    # ALTERAR PALAVRA-PASSE
    # =====================================================

    def abrir_alterar_senha(self):

        if not Sessao.esta_activa():
            return

        self.limpar_conteudo()

        AlterarSenhaView(self.conteudo)

    # =====================================================
    # TERMINAR SESSÃO
    # =====================================================

    def terminar_sessao(self):

        confirmar = messagebox.askyesno(
            "Terminar sessão",
            "Deseja realmente terminar a sessão actual?",
            parent=self
        )

        if confirmar:

            Sessao.terminar()

            self.mostrar_login()

    # =====================================================
    # FECHAR APLICAÇÃO
    # =====================================================

    def fechar_aplicacao(self):

        confirmar = messagebox.askyesno(
            "Fechar sistema",
            "Deseja realmente sair do sistema?",
            parent=self
        )

        if confirmar:

            Sessao.terminar()

            self.destroy()


if __name__ == "__main__":

    app = FontenariaApp()
    app.mainloop()
