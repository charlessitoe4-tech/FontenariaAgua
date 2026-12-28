
import customtkinter as ctk
from tkinter import messagebox

from views.clientes import ClientesView
from views.contadores import ContadoresView


class FontenariaApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("Fontenaria Água | Sistema de Gestão")
        self.geometry("1250x780")
        self.minsize(1050, 650)

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.protocol(
            "WM_DELETE_WINDOW",
            self.fechar_aplicacao
        )

        self.criar_menu()

        self.conteudo = ctk.CTkFrame(
            self,
            fg_color=("gray95", "#101820"),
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

        self.menu = ctk.CTkFrame(
            self,
            width=235,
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
        ).pack(pady=(0, 35))

        opcoes = [
            ("Clientes", self.abrir_clientes),
            ("Contadores", self.abrir_contadores)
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

        ctk.CTkLabel(
            self.menu,
            text="VERSÃO 1.0",
            text_color="#B8DCEB",
            font=ctk.CTkFont(size=10)
        ).pack(
            side="bottom",
            pady=20
        )

    # =====================================================
    # LIMPAR ÁREA DE CONTEÚDO
    # =====================================================

    def limpar_conteudo(self):

        for widget in self.conteudo.winfo_children():
            widget.destroy()

    # =====================================================
    # ABRIR CLIENTES
    # =====================================================

    def abrir_clientes(self):

        self.limpar_conteudo()

        ClientesView(self.conteudo)

    # =====================================================
    # ABRIR CONTADORES
    # =====================================================

    def abrir_contadores(self):

        self.limpar_conteudo()

        ContadoresView(self.conteudo)

    # =====================================================
    # FECHAR APLICAÇÃO
    # =====================================================

    def fechar_aplicacao(self):

        confirmar = messagebox.askyesno(
            "Fechar sistema",
            "Deseja realmente sair do sistema?"
        )

        if confirmar:
            self.destroy()


if __name__ == "__main__":

    app = FontenariaApp()
    app.mainloop()
