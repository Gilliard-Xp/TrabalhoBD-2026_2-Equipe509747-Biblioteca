import tkinter as tk
from tkinter import ttk, messagebox
import regras


class FrameBiblio(ttk.Frame):
    def __init__(self, parent, usuario: dict):
        super().__init__(parent)
        self.usuario = usuario
        self.carrinho_exemplares: list[tuple[str, int, str]] = []
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_emp = ttk.Frame(self.nb)
        self.tab_dev = ttk.Frame(self.nb)
        self.tab_acervo = ttk.Frame(self.nb)
        self.tab_usuarios = ttk.Frame(self.nb)
        self.tab_views = ttk.Frame(self.nb)

        self.nb.add(self.tab_emp, text="Novo Empréstimo")
        self.nb.add(self.tab_dev, text="Devoluções e Multas")
        self.nb.add(self.tab_acervo, text="Cadastro de Acervo")
        self.nb.add(self.tab_usuarios, text="Cadastro de Usuários")
        self.nb.add(self.tab_views, text="Relatórios (Views)")

        self._construir_tab_emp()
        self._construir_tab_dev()
        self._construir_tab_acervo()
        self._construir_tab_usuarios()
        self._construir_tab_views()
        self.atualizar_tudo()

    # ---------------- ABA EMPRÉSTIMO ----------------
    def _construir_tab_emp(self):
        top = ttk.LabelFrame(self.tab_emp, text="1. Selecione o Usuário Ativo")
        top.pack(fill="x", padx=8, pady=6)
        self.cb_usuario_emp = ttk.Combobox(top, state="readonly", width=70)
        self.cb_usuario_emp.pack(side="left", padx=8, pady=8)
        ttk.Button(top, text="Recarregar Listas", command=self.carregar_dados_emp).pack(side="left", padx=4)

        meio = ttk.Frame(self.tab_emp)
        meio.pack(fill="both", expand=True, padx=8, pady=4)

        esq = ttk.LabelFrame(meio, text="2. Exemplares Disponíveis")
        esq.pack(side="left", fill="both", expand=True, padx=(0, 6))
        self.tree_disp = ttk.Treeview(esq, columns=("isbn", "titulo", "seq"), show="headings", height=12)
        self.tree_disp.heading("isbn", text="ISBN")
        self.tree_disp.heading("titulo", text="Título")
        self.tree_disp.heading("seq", text="Exemplar #")
        self.tree_disp.column("isbn", width=120)
        self.tree_disp.column("titulo", width=230)
        self.tree_disp.column("seq", width=80, anchor="center")
        self.tree_disp.pack(fill="both", expand=True, padx=6, pady=6)
        ttk.Button(esq, text="Adicionar ao Empréstimo >>", command=self.acao_add_carrinho).pack(pady=(0, 6))

        dir_frm = ttk.LabelFrame(meio, text="3. Itens Selecionados para Retirada")
        dir_frm.pack(side="right", fill="both", expand=True, padx=(6, 0))
        self.tree_cart = ttk.Treeview(dir_frm, columns=("isbn", "titulo", "seq"), show="headings", height=12)
        self.tree_cart.heading("isbn", text="ISBN")
        self.tree_cart.heading("titulo", text="Título")
        self.tree_cart.heading("seq", text="Exemplar #")
        self.tree_cart.column("isbn", width=120)
        self.tree_cart.column("titulo", width=230)
        self.tree_cart.column("seq", width=80, anchor="center")
        self.tree_cart.pack(fill="both", expand=True, padx=6, pady=6)

        botoes = ttk.Frame(dir_frm)
        botoes.pack(fill="x", padx=6, pady=(0, 6))
        ttk.Button(botoes, text="Remover Item", command=self.acao_rem_carrinho).pack(side="left")
        ttk.Button(botoes, text="Confirmar Empréstimo", command=self.acao_confirmar_emp).pack(side="right")

    # ---------------- ABA DEVOLUÇÃO ----------------
    def _construir_tab_dev(self):
        top = ttk.Frame(self.tab_dev)
        top.pack(fill="x", padx=8, pady=8)
        ttk.Button(top, text="Atualizar Empréstimos em Aberto", command=self.carregar_devolucoes).pack(side="left")
        ttk.Button(
            top,
            text="Registrar Devolução Individual do Exemplar Selecionado",
            command=self.acao_devolver_item,
        ).pack(side="right")

        cols = ("emp", "usuario", "tipo", "isbn", "titulo", "seq", "retirada", "prevista", "multa")
        self.tree_dev = ttk.Treeview(self.tab_dev, columns=cols, show="headings", height=16)
        for c, txt, w in [
            ("emp", "Empréstimo", 85),
            ("usuario", "Usuário", 180),
            ("tipo", "Perfil", 95),
            ("isbn", "ISBN", 120),
            ("titulo", "Livro", 220),
            ("seq", "Exemplar #", 80),
            ("retirada", "Retirada", 95),
            ("prevista", "Prevista", 95),
            ("multa", "Multa Atual (R$)", 105),
        ]:
            self.tree_dev.heading(c, text=txt)
            self.tree_dev.column(c, width=w, anchor="center" if c not in ("usuario", "isbn", "titulo") else "w")
        self.tree_dev.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    # ---------------- ABA ACERVO ----------------
    def _construir_tab_acervo(self):
        topo = ttk.Frame(self.tab_acervo)
        topo.pack(fill="x", padx=8, pady=6)

        # Categoria / Subcategoria / Autor rápidos
        frm_cat = ttk.LabelFrame(topo, text="Nova Categoria")
        frm_cat.pack(side="left", fill="both", expand=True, padx=(0, 4))
        self.var_cat_desc = tk.StringVar()
        ttk.Entry(frm_cat, textvariable=self.var_cat_desc).pack(side="left", fill="x", expand=True, padx=6, pady=6)
        ttk.Button(frm_cat, text="Salvar", command=self.acao_add_cat).pack(side="right", padx=6)

        frm_sub = ttk.LabelFrame(topo, text="Nova Subcategoria")
        frm_sub.pack(side="left", fill="both", expand=True, padx=4)
        self.cb_cat_sub = ttk.Combobox(frm_sub, state="readonly", width=18)
        self.cb_cat_sub.pack(side="left", padx=4, pady=6)
        self.var_sub_desc = tk.StringVar()
        ttk.Entry(frm_sub, textvariable=self.var_sub_desc, width=18).pack(side="left", padx=4)
        ttk.Button(frm_sub, text="Salvar", command=self.acao_add_sub).pack(side="right", padx=4)

        frm_aut = ttk.LabelFrame(topo, text="Novo Autor")
        frm_aut.pack(side="left", fill="both", expand=True, padx=(4, 0))
        self.var_aut_nome = tk.StringVar()
        self.var_aut_nac = tk.StringVar()
        ttk.Entry(frm_aut, textvariable=self.var_aut_nome, width=20).pack(side="left", padx=4, pady=6)
        ttk.Entry(frm_aut, textvariable=self.var_aut_nac, width=12).pack(side="left", padx=4)
        ttk.Button(frm_aut, text="Salvar", command=self.acao_add_autor).pack(side="right", padx=4)

        # Cadastro de Livro
        frm_livro = ttk.LabelFrame(self.tab_acervo, text="Cadastrar Novo Livro")
        frm_livro.pack(fill="x", padx=8, pady=6)

        self.var_isbn = tk.StringVar()
        self.var_titulo = tk.StringVar()
        self.var_editora = tk.StringVar()
        self.var_ano = tk.StringVar()

        ttk.Label(frm_livro, text="ISBN:").grid(row=0, column=0, padx=6, pady=4, sticky="w")
        ttk.Entry(frm_livro, textvariable=self.var_isbn, width=18).grid(row=0, column=1, padx=4, pady=4)
        ttk.Label(frm_livro, text="Título:").grid(row=0, column=2, padx=6, pady=4, sticky="w")
        ttk.Entry(frm_livro, textvariable=self.var_titulo, width=32).grid(row=0, column=3, padx=4, pady=4)
        ttk.Label(frm_livro, text="Editora:").grid(row=0, column=4, padx=6, pady=4, sticky="w")
        ttk.Entry(frm_livro, textvariable=self.var_editora, width=20).grid(row=0, column=5, padx=4, pady=4)

        ttk.Label(frm_livro, text="Ano:").grid(row=1, column=0, padx=6, pady=4, sticky="w")
        ttk.Entry(frm_livro, textvariable=self.var_ano, width=10).grid(row=1, column=1, padx=4, pady=4, sticky="w")
        ttk.Label(frm_livro, text="Subcategoria (Categoria):").grid(row=1, column=2, padx=6, pady=4, sticky="w")
        self.cb_sub_livro = ttk.Combobox(frm_livro, state="readonly", width=30)
        self.cb_sub_livro.grid(row=1, column=3, padx=4, pady=4)

        ttk.Label(frm_livro, text="Autor Principal:").grid(row=1, column=4, padx=6, pady=4, sticky="w")
        self.cb_autor_livro = ttk.Combobox(frm_livro, state="readonly", width=24)
        self.cb_autor_livro.grid(row=1, column=5, padx=4, pady=4)

        ttk.Button(frm_livro, text="Cadastrar Livro", command=self.acao_add_livro).grid(
            row=2, column=5, padx=4, pady=6, sticky="e"
        )

        # Lista de Livros + Controle de Exemplares
        frm_ex = ttk.LabelFrame(self.tab_acervo, text="Acervo e Controle de Exemplares (Triggers de qtd_copias)")
        frm_ex.pack(fill="both", expand=True, padx=8, pady=6)

        bar_ex = ttk.Frame(frm_ex)
        bar_ex.pack(fill="x", padx=6, pady=4)
        ttk.Button(bar_ex, text="+ Adicionar 1 Exemplar ao Livro Selecionado", command=self.acao_add_ex).pack(side="left")
        ttk.Button(bar_ex, text="- Remover Último Exemplar Disponível", command=self.acao_rem_ex).pack(side="left", padx=8)

        cols = ("isbn", "titulo", "categoria", "subcategoria", "autores", "qtd_copias")
        self.tree_livros_cad = ttk.Treeview(frm_ex, columns=cols, show="headings", height=9)
        for c, txt, w in [
            ("isbn", "ISBN", 130),
            ("titulo", "Título", 260),
            ("categoria", "Categoria", 120),
            ("subcategoria", "Subcategoria", 140),
            ("autores", "Autores", 220),
            ("qtd_copias", "Qtd. Cópias", 90),
        ]:
            self.tree_livros_cad.heading(c, text=txt)
            self.tree_livros_cad.column(c, width=w, anchor="center" if c == "qtd_copias" else "w")
        self.tree_livros_cad.pack(fill="both", expand=True, padx=6, pady=(0, 6))

    # ---------------- ABA USUÁRIOS ----------------
    def _construir_tab_usuarios(self):
        frm_cad = ttk.LabelFrame(self.tab_usuarios, text="Cadastrar Novo Usuário (Aluno / Professor / Funcionário)")
        frm_cad.pack(fill="x", padx=8, pady=6)

        self.var_u_tipo = tk.StringVar(value="ALUNO")
        self.var_u_nome = tk.StringVar()
        self.var_u_end = tk.StringVar()
        self.var_u_login = tk.StringVar()
        self.var_u_senha = tk.StringVar()
        self.var_u_tel = tk.StringVar()
        self.var_u_reg = tk.StringVar()
        self.var_u_d1 = tk.StringVar(value="2026-03-01")
        self.var_u_d2 = tk.StringVar(value="2028-12-20")
        self.var_u_regime = tk.StringVar(value="DE")

        ttk.Label(frm_cad, text="Perfil:").grid(row=0, column=0, padx=6, pady=4, sticky="w")
        cb_tipo = ttk.Combobox(frm_cad, textvariable=self.var_u_tipo, values=["ALUNO", "PROFESSOR", "FUNCIONARIO"], state="readonly", width=15)
        cb_tipo.grid(row=0, column=1, padx=4, pady=4, sticky="w")

        ttk.Label(frm_cad, text="Nome:").grid(row=0, column=2, padx=6, pady=4, sticky="w")
        ttk.Entry(frm_cad, textvariable=self.var_u_nome, width=28).grid(row=0, column=3, padx=4, pady=4)

        ttk.Label(frm_cad, text="Endereço:").grid(row=0, column=4, padx=6, pady=4, sticky="w")
        ttk.Entry(frm_cad, textvariable=self.var_u_end, width=28).grid(row=0, column=5, padx=4, pady=4)

        ttk.Label(frm_cad, text="Login:").grid(row=1, column=0, padx=6, pady=4, sticky="w")
        ttk.Entry(frm_cad, textvariable=self.var_u_login, width=18).grid(row=1, column=1, padx=4, pady=4)

        ttk.Label(frm_cad, text="Senha:").grid(row=1, column=2, padx=6, pady=4, sticky="w")
        ttk.Entry(frm_cad, textvariable=self.var_u_senha, width=18).grid(row=1, column=3, padx=4, pady=4, sticky="w")

        ttk.Label(frm_cad, text="Telefones (separar por vírgula):").grid(row=1, column=4, padx=6, pady=4, sticky="w")
        ttk.Entry(frm_cad, textvariable=self.var_u_tel, width=28).grid(row=1, column=5, padx=4, pady=4)

        ttk.Label(frm_cad, text="Matrícula / SIAPE:").grid(row=2, column=0, padx=6, pady=4, sticky="w")
        ttk.Entry(frm_cad, textvariable=self.var_u_reg, width=18).grid(row=2, column=1, padx=4, pady=4)

        ttk.Label(frm_cad, text="Curso (Aluno/Prof):").grid(row=2, column=2, padx=6, pady=4, sticky="w")
        self.cb_u_curso = ttk.Combobox(frm_cad, state="readonly", width=26)
        self.cb_u_curso.grid(row=2, column=3, padx=4, pady=4)

        ttk.Label(frm_cad, text="Regime Prof (20h/40h/DE):").grid(row=2, column=4, padx=6, pady=4, sticky="w")
        ttk.Combobox(frm_cad, textvariable=self.var_u_regime, values=["20h", "40h", "DE"], state="readonly", width=10).grid(
            row=2, column=5, padx=4, pady=4, sticky="w"
        )

        ttk.Label(frm_cad, text="Ingresso/Contrat. (AAAA-MM-DD):").grid(row=3, column=0, columnspan=2, padx=6, pady=4, sticky="w")
        ttk.Entry(frm_cad, textvariable=self.var_u_d1, width=14).grid(row=3, column=2, padx=4, pady=4, sticky="w")

        ttk.Label(frm_cad, text="Conclusão Prev. Aluno (AAAA-MM-DD):").grid(row=3, column=3, padx=6, pady=4, sticky="w")
        ttk.Entry(frm_cad, textvariable=self.var_u_d2, width=14).grid(row=3, column=4, padx=4, pady=4, sticky="w")

        ttk.Button(frm_cad, text="Cadastrar Usuário", command=self.acao_add_usuario).grid(row=3, column=5, padx=4, pady=6, sticky="e")

        # Tabela de usuários + Cancelamento/Reativação
        bar_u = ttk.Frame(self.tab_usuarios)
        bar_u.pack(fill="x", padx=8, pady=4)
        ttk.Button(bar_u, text="Cancelar Cadastro Selecionado (Inativar)", command=lambda: self.acao_status_user(0)).pack(side="left")
        ttk.Button(bar_u, text="Reativar Cadastro Selecionado", command=lambda: self.acao_status_user(1)).pack(side="left", padx=8)

        cols = ("id", "nome", "tipo", "nivel", "reg", "curso", "login", "telefones", "ativo")
        self.tree_users = ttk.Treeview(self.tab_usuarios, columns=cols, show="headings", height=10)
        for c, txt, w in [
            ("id", "ID", 45),
            ("nome", "Nome", 180),
            ("tipo", "Perfil", 95),
            ("nivel", "Acesso", 95),
            ("reg", "Matrícula/SIAPE", 110),
            ("curso", "Curso", 140),
            ("login", "Login", 100),
            ("telefones", "Telefones", 150),
            ("ativo", "Status", 75),
        ]:
            self.tree_users.heading(c, text=txt)
            self.tree_users.column(c, width=w, anchor="center" if c in ("id", "ativo") else "w")
        self.tree_users.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    # ---------------- ABA VIEWS ----------------
    def _construir_tab_views(self):
        top = ttk.Frame(self.tab_views)
        top.pack(fill="x", padx=8, pady=8)
        ttk.Label(top, text="Selecione a View do Banco:").pack(side="left")
        self.cb_view = ttk.Combobox(
            top,
            state="readonly",
            width=45,
            values=[
                "vw_livros_detalhados (Livros por Categoria/Subcategoria/Autor)",
                "vw_professores_curso (Professores por Curso)",
                "vw_reservas_livros (Reservas por Livro e Usuário)",
            ],
        )
        self.cb_view.current(0)
        self.cb_view.pack(side="left", padx=8)
        ttk.Button(top, text="Consultar View", command=self.carregar_view_selecionada).pack(side="left")

        self.tree_views = ttk.Treeview(self.tab_views, show="headings", height=17)
        self.tree_views.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    # ---------------- MÉTODOS DE CARGA E AÇÃO ----------------
    def atualizar_tudo(self):
        self.carregar_dados_emp()
        self.carregar_devolucoes()
        self.carregar_combos_acervo()
        self.carregar_usuarios_lista()
        self.carregar_view_selecionada()

    def carregar_dados_emp(self):
        users = regras.listar_usuarios(apenas_ativos=True)
        self.mapa_users_emp = {f"{u['id_usuario']} - {u['nome']} ({u['tipo_usuario']})": u["id_usuario"] for u in users}
        self.cb_usuario_emp["values"] = list(self.mapa_users_emp.keys())
        if self.cb_usuario_emp["values"]:
            self.cb_usuario_emp.current(0)

        for i in self.tree_disp.get_children():
            self.tree_disp.delete(i)
        for ex in regras.listar_exemplares(apenas_disponiveis=True):
            self.tree_disp.insert("", "end", values=(ex["isbn"], ex["titulo"], ex["num_sequencial"]))

    def acao_add_carrinho(self):
        sel = self.tree_disp.selection()
        if not sel:
            return
        isbn, titulo, seq = self.tree_disp.item(sel[0], "values")
        item = (isbn, int(seq), titulo)
        if item in self.carrinho_exemplares:
            messagebox.showinfo("Aviso", "Este exemplar já está na lista de retirada.")
            return
        self.carrinho_exemplares.append(item)
        self.tree_cart.insert("", "end", values=(isbn, titulo, seq))

    def acao_rem_carrinho(self):
        sel = self.tree_cart.selection()
        if not sel:
            return
        isbn, titulo, seq = self.tree_cart.item(sel[0], "values")
        self.carrinho_exemplares = [x for x in self.carrinho_exemplares if not (x[0] == isbn and x[1] == int(seq))]
        self.tree_cart.delete(sel[0])

    def acao_confirmar_emp(self):
        chave = self.cb_usuario_emp.get()
        if not chave:
            return
        id_u = self.mapa_users_emp[chave]
        itens = [(x[0], x[1]) for x in self.carrinho_exemplares]
        try:
            id_emp, dt_prev = regras.registrar_emprestimo(id_u, itens)
            messagebox.showinfo(
                "Empréstimo Concluído",
                f"Empréstimo #{id_emp} registrado!\nDevolução prevista até: {dt_prev.strftime('%d/%m/%Y')}",
            )
            self.carrinho_exemplares.clear()
            for i in self.tree_cart.get_children():
                self.tree_cart.delete(i)
            self.atualizar_tudo()
        except Exception as e:
            messagebox.showerror("Empréstimo Bloqueado", str(e))

    def carregar_devolucoes(self):
        for i in self.tree_dev.get_children():
            self.tree_dev.delete(i)
        for r in regras.listar_itens_emprestimo(apenas_abertos=True):
            self.tree_dev.insert(
                "",
                "end",
                values=(
                    r["id_emprestimo"], r["usuario"], r["tipo_usuario"], r["isbn"],
                    r["titulo"], r["num_sequencial"], r["data_realizacao"],
                    r["data_prevista_devolucao"], f"{float(r['multa_calculada']):.2f}",
                ),
            )

    def acao_devolver_item(self):
        sel = self.tree_dev.selection()
        if not sel:
            messagebox.showwarning("Atenção", "Selecione um item emprestado para registrar a devolução.")
            return
        vals = self.tree_dev.item(sel[0], "values")
        try:
            dias, multa = regras.registrar_devolucao_individual(int(vals[0]), vals[3], int(vals[5]))
            msg = f"Exemplar #{vals[5]} devolvido com sucesso!"
            if dias > 0:
                msg += f"\nAtraso de {dias} dia(s). Multa registrada: R$ {multa:.2f}."
            else:
                msg += "\nDevolvido dentro do prazo (sem multa)."
            messagebox.showinfo("Devolução Registrada", msg)
            self.atualizar_tudo()
        except Exception as e:
            messagebox.showerror("Erro na Devolução", str(e))

    def carregar_combos_acervo(self):
        cats = regras.listar_categorias()
        self.mapa_cats = {f"{c['cod_categoria']} - {c['descricao']}": c["cod_categoria"] for c in cats}
        self.cb_cat_sub["values"] = list(self.mapa_cats.keys())
        if self.cb_cat_sub["values"]:
            self.cb_cat_sub.current(0)

        subs = regras.listar_subcategorias()
        self.mapa_subs = {
            f"{s['descricao']} ({s['categoria']})": (s["cod_subcategoria"], s["Categoria_cod_categoria"])
            for s in subs
        }
        self.cb_sub_livro["values"] = list(self.mapa_subs.keys())
        if self.cb_sub_livro["values"]:
            self.cb_sub_livro.current(0)

        auts = regras.listar_autores()
        self.mapa_auts = {f"{a['id_autor']} - {a['nome']}": a["id_autor"] for a in auts}
        self.cb_autor_livro["values"] = list(self.mapa_auts.keys())
        if self.cb_autor_livro["values"]:
            self.cb_autor_livro.current(0)

        for i in self.tree_livros_cad.get_children():
            self.tree_livros_cad.delete(i)
        for l in regras.consultar_view_livros():
            self.tree_livros_cad.insert(
                "",
                "end",
                values=(l["isbn"], l["titulo"], l["categoria"], l["subcategoria"], l["autores"], l["qtd_copias"]),
            )

    def acao_add_cat(self):
        try:
            regras.cadastrar_categoria(self.var_cat_desc.get())
            self.var_cat_desc.set("")
            self.carregar_combos_acervo()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def acao_add_sub(self):
        if not self.cb_cat_sub.get():
            return
        try:
            regras.cadastrar_subcategoria(self.mapa_cats[self.cb_cat_sub.get()], self.var_sub_desc.get())
            self.var_sub_desc.set("")
            self.carregar_combos_acervo()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def acao_add_autor(self):
        try:
            regras.cadastrar_autor(self.var_aut_nome.get(), "", self.var_aut_nac.get())
            self.var_aut_nome.set("")
            self.var_aut_nac.set("")
            self.carregar_combos_acervo()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def acao_add_livro(self):
        if not self.cb_sub_livro.get() or not self.cb_autor_livro.get():
            return
        cod_sub, cod_cat = self.mapa_subs[self.cb_sub_livro.get()]
        id_aut = self.mapa_auts[self.cb_autor_livro.get()]
        try:
            regras.cadastrar_livro(
                self.var_isbn.get(),
                self.var_titulo.get(),
                int(self.var_ano.get()),
                self.var_editora.get(),
                cod_sub,
                cod_cat,
                [(id_aut, 1)],
            )
            messagebox.showinfo("Sucesso", "Livro cadastrado! Agora adicione seus exemplares abaixo.")
            self.var_isbn.set("")
            self.var_titulo.set("")
            self.carregar_combos_acervo()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def acao_add_ex(self):
        sel = self.tree_livros_cad.selection()
        if not sel:
            messagebox.showwarning("Atenção", "Selecione um livro na tabela.")
            return
        isbn = self.tree_livros_cad.item(sel[0], "values")[0]
        try:
            seq = regras.adicionar_exemplar(isbn)
            messagebox.showinfo("Exemplar Criado", f"Exemplar #{seq} adicionado (qtd_copias atualizada pelo trigger).")
            self.atualizar_tudo()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def acao_rem_ex(self):
        sel = self.tree_livros_cad.selection()
        if not sel:
            return
        isbn = self.tree_livros_cad.item(sel[0], "values")[0]
        exs = regras.listar_exemplares(isbn=isbn, apenas_disponiveis=True)
        if not exs:
            messagebox.showwarning("Aviso", "Não há exemplares disponíveis para remover.")
            return
        ultimo = max(e["num_sequencial"] for e in exs)
        try:
            regras.remover_exemplar(isbn, ultimo)
            messagebox.showinfo("Removido", f"Exemplar #{ultimo} removido (qtd_copias atualizada pelo trigger).")
            self.atualizar_tudo()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def carregar_usuarios_lista(self):
        cursos = regras.listar_cursos()
        self.mapa_cursos = {f"{c['cod_curso']} - {c['nome_curso']}": c["cod_curso"] for c in cursos}
        self.cb_u_curso["values"] = list(self.mapa_cursos.keys())
        if self.cb_u_curso["values"]:
            self.cb_u_curso.current(0)

        for i in self.tree_users.get_children():
            self.tree_users.delete(i)
        for u in regras.listar_usuarios(apenas_ativos=False):
            self.tree_users.insert(
                "",
                "end",
                values=(
                    u["id_usuario"], u["nome"], u["tipo_usuario"], u["nivel_acesso"],
                    u["registro_funcional"], u["curso"], u["login"],
                    u["telefones"] or "-", "ATIVO" if u["ativo"] == 1 else "CANCELADO",
                ),
            )

    def acao_add_usuario(self):
        tipo = self.var_u_tipo.get()
        cod_curso = self.mapa_cursos.get(self.cb_u_curso.get(), "")
        base = {
            "tipo_usuario": tipo,
            "nome": self.var_u_nome.get(),
            "endereco": self.var_u_end.get(),
            "login": self.var_u_login.get(),
            "senha": self.var_u_senha.get(),
            "nivel_acesso": "USUARIO",
        }
        esp = {
            "matricula": self.var_u_reg.get(),
            "mat_siape": self.var_u_reg.get(),
            "cod_curso": cod_curso,
            "data_ingresso": self.var_u_d1.get(),
            "data_conclusao_prevista": self.var_u_d2.get(),
            "data_contratacao": self.var_u_d1.get(),
            "regime_trabalho": self.var_u_regime.get(),
        }
        tels = [t.strip() for t in self.var_u_tel.get().split(",") if t.strip()]
        try:
            regras.cadastrar_usuario_completo(base, esp, tels)
            messagebox.showinfo("Sucesso", "Usuário cadastrado com sucesso!")
            self.var_u_nome.set("")
            self.var_u_login.set("")
            self.var_u_senha.set("")
            self.var_u_reg.set("")
            self.atualizar_tudo()
        except Exception as e:
            messagebox.showerror("Validação do Banco / Erro", str(e))

    def acao_status_user(self, novo_status: int):
        sel = self.tree_users.selection()
        if not sel:
            return
        id_u = int(self.tree_users.item(sel[0], "values")[0])
        try:
            regras.alterar_status_usuario(id_u, novo_status)
            self.atualizar_tudo()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def carregar_view_selecionada(self):
        idx = self.cb_view.current()
        if idx == 0:
            dados = regras.consultar_view_livros()
        elif idx == 1:
            dados = regras.consultar_view_professores()
        else:
            dados = regras.consultar_view_reservas()

        for i in self.tree_views.get_children():
            self.tree_views.delete(i)

        if not dados:
            self.tree_views["columns"] = ("msg",)
            self.tree_views.heading("msg", text="Resultado")
            self.tree_views.insert("", "end", values=("Nenhum registro encontrado nesta view.",))
            return

        colunas = list(dados[0].keys())
        self.tree_views["columns"] = colunas
        for c in colunas:
            self.tree_views.heading(c, text=c.upper())
            self.tree_views.column(c, width=130)
        for row in dados:
            self.tree_views.insert("", "end", values=[row[c] for c in colunas])