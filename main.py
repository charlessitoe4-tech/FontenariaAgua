
import customtkinter as ctk

from views.clientes import ClientesView


class FontenariaApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Fontenaria Água | Gestão")
        self.geometry("1200x750")
        self.minsize(950, 600)

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.criar_menu()

        self.conteudo = ctk.CTkFrame(
            self,
            fg_color=("gray95", "#101820")
        )
        self.conteudo.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.abrir_clientes()

    def criar_menu(self):

        menu = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color="#102C46"
        )
        menu.pack(side="left", fill="y")
        menu.pack_propagate(False)

        ctk.CTkLabel(
            menu,
            text="💧 FONTENARIA",
            font=ctk.CTkFont(size=21, weight="bold"),
            text_color="white"
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            menu,
            text="Sistema de Gestão de Água",
            font=ctk.CTkFont(size=11),
            text_color="#B8DCEB"
        ).pack(pady=(0, 35))

        opcoes = [
            ("Clientes", self.abrir_clientes),
        ]

        for texto, comando in opcoes:

            ctk.CTkButton(
                menu,
                text=texto,
                anchor="w",
                height=45,
                corner_radius=8,
                fg_color="transparent",
                hover_color="#168AAD",
                text_color="white",
                command=comando
            ).pack(fill="x", padx=15, pady=4)

        ctk.CTkLabel(
            menu,
            text="VERSÃO 1.0",
            text_color="#B8DCEB",
            font=ctk.CTkFont(size=10)
        ).pack(side="bottom", pady=20)

    def limpar_conteudo(self):

        for widget in self.conteudo.winfo_children():
            widget.destroy()

    def abrir_clientes(self):

        self.limpar_conteudo()
        ClientesView(self.conteudo)


if __name__ == "__main__":

    app = FontenariaApp()
    app.mainloop()
