import tkinter as tk
from tkinter import ttk, messagebox
import regras


class FrameUsuario(ttk.Frame):
    def __init__(self, parent, usuario: dict):
        super().__init__(parent)
        self.usuario = usuario
        self._montar_ui()
        self.atualizar_tudo()

    def _montar_ui(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_acervo = ttk.Frame(nb)
        self.tab_reservas = ttk.Frame(nb)
        self.tab_emprestimos = ttk.Frame(nb)
        self.tab_perfil = ttk.Frame(nb)

        nb.add(self.tab_acervo, text="Consulta ao Acervo e Reservas")
        nb.add(self.tab_reservas, text="Minhas Reservas")
        nb.add(self.tab_emprestimos, text="Meus Empréstimos e Multas")
        nb.add(self.tab_perfil, text="Meus Dados e Telefones")

        self._construir_tab_acervo()
        self._construir_tab_reservas()
        self._construir_tab_emprestimos()
        self._construir_tab_perfil()

    def _construir_tab_acervo(self):
        top = ttk.Frame(self.tab_acervo)
        top.pack(fill="x", padx=8, pady=8)

        ttk.Label(top, text="Buscar (Título, ISBN, Categoria ou Autor):").pack(side="left")
        self.var_busca = tk.StringVar()
        ent = ttk.Entry(top, textvariable=self.var_busca, width=40)
        ent.pack(side="left", padx=6)
        ent.bind("<Return>", lambda _: self.carregar_acervo())

        ttk.Button(top, text="Pesquisar", command=self.carregar_acervo).pack(side="left", padx=4)
        ttk.Button(top, text="Reservar Livro Selecionado", command=self.acao_reservar).pack(side="right")

        cols = ("isbn", "titulo", "autores", "categoria", "subcategoria", "editora", "ano", "total", "disp")
        self.tree_acervo = ttk.Treeview(self.tab_acervo, columns=cols, show="headings", height=16)
        headers = {
            "isbn": ("ISBN", 120),
            "titulo": ("Título", 230),
            "autores": ("Autores", 210),
            "categoria": ("Categoria", 110),
            "subcategoria": ("Subcategoria", 130),
            "editora": ("Editora", 100),
            "ano": ("Ano", 55),
            "total": ("Cópias", 60),
            "disp": ("Disponíveis", 80),
        }
        for c, (txt, w) in headers.items():
            self.tree_acervo.heading(c, text=txt)
            self.tree_acervo.column(c, width=w, anchor="center" if c in ("ano", "total", "disp") else "w")
        self.tree_acervo.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    def _construir_tab_reservas(self):
        top = ttk.Frame(self.tab_reservas)
        top.pack(fill="x", padx=8, pady=8)
        ttk.Button(top, text="Atualizar", command=self.carregar_reservas).pack(side="left")
        ttk.Button(top, text="Cancelar Reserva Selecionada", command=self.acao_cancelar_reserva).pack(side="right")

        cols = ("id", "isbn", "titulo", "data", "status")
        self.tree_res = ttk.Treeview(self.tab_reservas, columns=cols, show="headings", height=16)
        for c, txt, w in [
            ("id", "Cód. Reserva", 100),
            ("isbn", "ISBN", 140),
            ("titulo", "Livro", 320),
            ("data", "Data/Hora", 160),
            ("status", "Status", 120),
        ]:
            self.tree_res.heading(c, text=txt)
            self.tree_res.column(c, width=w, anchor="center" if c in ("id", "status") else "w")
        self.tree_res.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    def _construir_tab_emprestimos(self):
        top = ttk.Frame(self.tab_emprestimos)
        top.pack(fill="x", padx=8, pady=8)
        ttk.Button(top, text="Atualizar Histórico", command=self.carregar_emprestimos).pack(side="left")

        cols = ("emp", "isbn", "titulo", "ex", "retirada", "prevista", "devolucao", "multa")
        self.tree_emp = ttk.Treeview(self.tab_emprestimos, columns=cols, show="headings", height=16)
        for c, txt, w in [
            ("emp", "Empréstimo", 90),
            ("isbn", "ISBN", 125),
            ("titulo", "Livro", 260),
            ("ex", "Exemplar", 75),
            ("retirada", "Data Retirada", 105),
            ("prevista", "Devolução Prevista", 125),
            ("devolucao", "Devolução Efetiva", 125),
            ("multa", "Multa (R$)", 95),
        ]:
            self.tree_emp.heading(c, text=txt)
            self.tree_emp.column(c, width=w, anchor="center" if c not in ("isbn", "titulo") else "w")
        self.tree_emp.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    def _construir_tab_perfil(self):
        container = ttk.Frame(self.tab_perfil)
        container.pack(fill="both", expand=True, padx=12, pady=12)

        frm_tel = ttk.LabelFrame(container, text="Meus Telefones Cadastrados")
        frm_tel.pack(side="left", fill="both", expand=True, padx=(0, 8))

        add_bar = ttk.Frame(frm_tel)
        add_bar.pack(fill="x", padx=8, pady=8)
        self.var_novo_tel = tk.StringVar()
        ttk.Entry(add_bar, textvariable=self.var_novo_tel, width=22).pack(side="left", padx=(0, 6))
        ttk.Button(add_bar, text="Adicionar", command=self.acao_add_tel).pack(side="left")
        ttk.Button(add_bar, text="Remover Selecionado", command=self.acao_rem_tel).pack(side="right")

        self.tree_tel = ttk.Treeview(frm_tel, columns=("id", "numero"), show="headings", height=10)
        self.tree_tel.heading("id", text="ID")
        self.tree_tel.heading("numero", text="Número")
        self.tree_tel.column("id", width=60, anchor="center")
        self.tree_tel.column("numero", width=220)
        self.tree_tel.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        frm_senha = ttk.LabelFrame(container, text="Alterar Minha Senha")
        frm_senha.pack(side="right", fill="y", padx=(8, 0))
        ttk.Label(frm_senha, text="Nova Senha:").pack(anchor="w", padx=12, pady=(12, 4))
        self.var_nova_senha = tk.StringVar()
        ttk.Entry(frm_senha, textvariable=self.var_nova_senha, show="*", width=26).pack(padx=12, pady=4)
        ttk.Button(frm_senha, text="Salvar Nova Senha", command=self.acao_trocar_senha).pack(padx=12, pady=12)

    def atualizar_tudo(self):
        self.carregar_acervo()
        self.carregar_reservas()
        self.carregar_emprestimos()
        self.carregar_telefones()

    def carregar_acervo(self):
        for i in self.tree_acervo.get_children():
            self.tree_acervo.delete(i)
        for r in regras.consultar_view_livros(self.var_busca.get()):
            self.tree_acervo.insert(
                "",
                "end",
                values=(
                    r["isbn"], r["titulo"], r["autores"], r["categoria"],
                    r["subcategoria"], r["editora"], r["ano_lancamento"],
                    r["qtd_copias"], r["disponiveis"],
                ),
            )

    def carregar_reservas(self):
        for i in self.tree_res.get_children():
            self.tree_res.delete(i)
        for r in regras.listar_reservas_usuario(self.usuario["id_usuario"]):
            self.tree_res.insert("", "end", values=(r["id_reserva"], r["isbn"], r["titulo"], r["data_reserva"], r["status"]))

    def carregar_emprestimos(self):
        for i in self.tree_emp.get_children():
            self.tree_emp.delete(i)
        for r in regras.listar_itens_emprestimo(apenas_abertos=False, id_usuario=self.usuario["id_usuario"]):
            self.tree_emp.insert(
                "",
                "end",
                values=(
                    r["id_emprestimo"], r["isbn"], r["titulo"], r["num_sequencial"],
                    r["data_realizacao"], r["data_prevista_devolucao"],
                    r["data_efetiva_devolucao"] or "Em aberto",
                    f"{float(r['multa_calculada']):.2f}",
                ),
            )

    def carregar_telefones(self):
        for i in self.tree_tel.get_children():
            self.tree_tel.delete(i)
        for t in regras.listar_telefones_usuario(self.usuario["id_usuario"]):
            self.tree_tel.insert("", "end", values=(t["id_telefone"], t["numero"]))

    def acao_reservar(self):
        sel = self.tree_acervo.selection()
        if not sel:
            messagebox.showwarning("Atenção", "Selecione um livro na tabela para reservar.")
            return
        isbn, titulo = self.tree_acervo.item(sel[0], "values")[:2]
        try:
            regras.criar_reserva(self.usuario["id_usuario"], isbn)
            messagebox.showinfo("Sucesso", f"Reserva registrada para '{titulo}'.")
            self.carregar_reservas()
        except Exception as e:
            messagebox.showerror("Erro na Reserva", str(e))

    def acao_cancelar_reserva(self):
        sel = self.tree_res.selection()
        if not sel:
            messagebox.showwarning("Atenção", "Selecione uma reserva ativa para cancelar.")
            return
        vals = self.tree_res.item(sel[0], "values")
        if vals[4] != "ATIVA":
            messagebox.showwarning("Aviso", "Apenas reservas com status ATIVA podem ser canceladas.")
            return
        try:
            regras.cancelar_reserva(int(vals[0]))
            messagebox.showinfo("Sucesso", "Reserva cancelada.")
            self.carregar_reservas()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def acao_add_tel(self):
        try:
            regras.adicionar_telefone(self.usuario["id_usuario"], self.var_novo_tel.get())
            self.var_novo_tel.set("")
            self.carregar_telefones()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def acao_rem_tel(self):
        sel = self.tree_tel.selection()
        if not sel:
            return
        id_tel = int(self.tree_tel.item(sel[0], "values")[0])
        try:
            regras.remover_telefone(id_tel)
            self.carregar_telefones()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def acao_trocar_senha(self):
        try:
            regras.alterar_senha_usuario(self.usuario["id_usuario"], self.var_nova_senha.get())
            self.var_nova_senha.set("")
            messagebox.showinfo("Sucesso", "Senha atualizada com sucesso.")
        except Exception as e:
            messagebox.showerror("Erro", str(e))