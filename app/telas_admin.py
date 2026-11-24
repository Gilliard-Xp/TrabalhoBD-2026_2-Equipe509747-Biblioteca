import tkinter as tk
from tkinter import ttk, messagebox
import regras
from telas_biblio import FrameBiblio


class FrameAdmin(FrameBiblio):
    def __init__(self, parent, usuario: dict):
        super().__init__(parent, usuario)
        self.tab_admin = ttk.Frame(self.nb)
        self.nb.add(self.tab_admin, text="Administração (Cursos e Permissões)")
        self._construir_tab_admin()

    def _construir_tab_admin(self):
        frm_curso = ttk.LabelFrame(self.tab_admin, text="Cadastrar Novo Curso")
        frm_curso.pack(fill="x", padx=10, pady=10)

        self.var_cod_curso = tk.StringVar()
        self.var_nome_curso = tk.StringVar()
        ttk.Label(frm_curso, text="Código do Curso:").pack(side="left", padx=8, pady=8)
        ttk.Entry(frm_curso, textvariable=self.var_cod_curso, width=15).pack(side="left", padx=4)
        ttk.Label(frm_curso, text="Nome do Curso:").pack(side="left", padx=8)
        ttk.Entry(frm_curso, textvariable=self.var_nome_curso, width=40).pack(side="left", padx=4)
        ttk.Button(frm_curso, text="Salvar Curso", command=self.acao_add_curso).pack(side="left", padx=8)

        frm_perm = ttk.LabelFrame(self.tab_admin, text="Gerenciar Nível de Acesso (Promover / Rebaixar Bibliotecário)")
        frm_perm.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        info = ttk.Label(
            frm_perm,
            text="Selecione um usuário na aba 'Cadastro de Usuários' e clique abaixo para definir seu papel no sistema:",
        )
        info.pack(anchor="w", padx=10, pady=8)

        bar = ttk.Frame(frm_perm)
        bar.pack(anchor="w", padx=10, pady=4)
        ttk.Button(
            bar,
            text="Definir Selecionado como BIBLIOTECARIO",
            command=lambda: self.acao_mudar_papel("BIBLIOTECARIO"),
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            bar,
            text="Definir Selecionado como USUARIO comum",
            command=lambda: self.acao_mudar_papel("USUARIO"),
        ).pack(side="left")

    def acao_add_curso(self):
        try:
            regras.cadastrar_curso(self.var_cod_curso.get(), self.var_nome_curso.get())
            self.var_cod_curso.set("")
            self.var_nome_curso.set("")
            messagebox.showinfo("Sucesso", "Curso cadastrado com sucesso!")
            self.atualizar_tudo()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def acao_mudar_papel(self, novo_nivel: str):
        sel = self.tree_users.selection()
        if not sel:
            messagebox.showwarning("Atenção", "Selecione primeiro um usuário na aba 'Cadastro de Usuários'.")
            return
        vals = self.tree_users.item(sel[0], "values")
        try:
            regras.alterar_nivel_acesso(int(vals[0]), novo_nivel)
            messagebox.showinfo("Permissão Atualizada", f"{vals[1]} agora possui nível: {novo_nivel}.")
            self.atualizar_tudo()
        except Exception as e:
            messagebox.showerror("Erro", str(e))