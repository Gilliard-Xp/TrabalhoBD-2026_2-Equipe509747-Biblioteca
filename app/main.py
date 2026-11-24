import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

# Garante importação local tanto rodando via VS Code quanto compilado pelo PyInstaller
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from db import bd
import regras
from telas_usuario import FrameUsuario
from telas_biblio import FrameBiblio
from telas_admin import FrameAdmin


class AplicacaoBiblioteca(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Gerenciamento de Biblioteca - Equipe 509747")
        self.geometry("1120x680")
        self.minsize(980, 600)

        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)
        self.mostrar_tela_conexao()

    def _limpar_tela(self):
        for w in self.container.winfo_children():
            w.destroy()

    # ---------------------------------------------------------
    # ETAPA 1: Parametrização da Conexão ao MySQL
    # ---------------------------------------------------------
    def mostrar_tela_conexao(self):
        self._limpar_tela()
        card = ttk.LabelFrame(self.container, text="Etapa 1: Parâmetros de Conexão com o Banco de Dados (MySQL)")
        card.place(relx=0.5, rely=0.5, anchor="center", width=460, height=340)

        self.var_host = tk.StringVar(value=bd.config["host"])
        self.var_port = tk.StringVar(value=str(bd.config["port"]))
        self.var_db = tk.StringVar(value=bd.config["database"])
        self.var_db_user = tk.StringVar(value="root")
        self.var_db_pass = tk.StringVar()

        campos = [
            ("Servidor (Host):", self.var_host, False),
            ("Porta:", self.var_port, False),
            ("Banco / Schema:", self.var_db, False),
            ("Usuário do MySQL:", self.var_db_user, False),
            ("Senha do MySQL:", self.var_db_pass, True),
        ]
        for idx, (lbl, var, ocultar) in enumerate(campos):
            ttk.Label(card, text=lbl).grid(row=idx, column=0, padx=16, pady=8, sticky="w")
            ent = ttk.Entry(card, textvariable=var, width=28, show="*" if ocultar else "")
            ent.grid(row=idx, column=1, padx=12, pady=8)
            if ocultar:
                ent.focus_set()
                ent.bind("<Return>", lambda _: self._conectar_bd())

        ttk.Button(card, text="Conectar ao Banco de Dados", command=self._conectar_bd).grid(
            row=len(campos), column=0, columnspan=2, pady=18
        )

    def _conectar_bd(self):
        try:
            bd.configurar(
                self.var_host.get(),
                int(self.var_port.get()),
                self.var_db_user.get(),
                self.var_db_pass.get(),
                self.var_db.get(),
            )
            ok, msg = bd.testar_conexao()
            if ok:
                self.mostrar_tela_login()
            else:
                messagebox.showerror("Falha na Conexão", msg)
        except Exception as e:
            messagebox.showerror("Erro de Configuração", str(e))

    # ---------------------------------------------------------
    # ETAPA 2: Autenticação dos 3 Perfis
    # ---------------------------------------------------------
    def mostrar_tela_login(self):
        self._limpar_tela()
        card = ttk.LabelFrame(self.container, text="Etapa 2: Autenticação no Sistema da Biblioteca")
        card.place(relx=0.5, rely=0.5, anchor="center", width=460, height=310)

        self.var_login = tk.StringVar()
        self.var_senha = tk.StringVar()

        ttk.Label(card, text="Login do Sistema:").grid(row=0, column=0, padx=16, pady=12, sticky="w")
        ent_login = ttk.Entry(card, textvariable=self.var_login, width=28)
        ent_login.grid(row=0, column=1, padx=12, pady=12)
        ent_login.focus_set()

        ttk.Label(card, text="Senha:").grid(row=1, column=0, padx=16, pady=8, sticky="w")
        ent_senha = ttk.Entry(card, textvariable=self.var_senha, show="*", width=28)
        ent_senha.grid(row=1, column=1, padx=12, pady=8)
        ent_senha.bind("<Return>", lambda _: self._autenticar())

        btns = ttk.Frame(card)
        btns.grid(row=2, column=0, columnspan=2, pady=14)
        ttk.Button(btns, text="Entrar no Sistema", command=self._autenticar).pack(side="left", padx=6)
        ttk.Button(btns, text="Alterar Conexão BD", command=self.mostrar_tela_conexao).pack(side="left", padx=6)

        dica = (
            "Contas de teste disponíveis:\n"
            "• Admin/Root: login 'admin' (senha 'admin123' ou senha do root)\n"
            "• Bibliotecário: login 'biblio' | senha '1234'\n"
            "• Aluno: 'lucas.aluno' (1234) | Professor: 'marcos.prof' (1234)"
        )
        ttk.Label(card, text=dica, foreground="#444").grid(row=3, column=0, columnspan=2, padx=14, pady=6, sticky="w")

    def _autenticar(self):
        try:
            usuario = regras.autenticar_sistema(self.var_login.get(), self.var_senha.get())
            if not usuario:
                messagebox.showerror("Acesso Negado", "Login ou senha incorretos.")
                return
            self.mostrar_painel_principal(usuario)
        except Exception as e:
            messagebox.showerror("Erro de Autenticação", str(e))

    # ---------------------------------------------------------
    # ETAPA 3: Painel Principal conforme Nível de Acesso
    # ---------------------------------------------------------
    def mostrar_painel_principal(self, usuario: dict):
        self._limpar_tela()
        header = ttk.Frame(self.container)
        header.pack(fill="x", padx=12, pady=(10, 0))

        titulo = (
            f"Usuário: {usuario['nome']}  |  "
            f"Perfil: {usuario['tipo_usuario']}  |  "
            f"Nível de Acesso: {usuario['nivel_acesso']}"
        )
        ttk.Label(header, text=titulo, font=("Segoe UI", 10, "bold")).pack(side="left")
        ttk.Button(header, text="Trocar Usuário", command=self.mostrar_tela_login).pack(side="right")

        nivel = usuario["nivel_acesso"]
        if nivel == "ADMIN":
            painel = FrameAdmin(self.container, usuario)
        elif nivel == "BIBLIOTECARIO":
            painel = FrameBiblio(self.container, usuario)
        else:
            painel = FrameUsuario(self.container, usuario)

        painel.pack(fill="both", expand=True)


if __name__ == "__main__":
    app = AplicacaoBiblioteca()
    app.mainloop()