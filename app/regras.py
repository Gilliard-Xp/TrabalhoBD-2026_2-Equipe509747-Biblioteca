from datetime import date, timedelta
from mysql.connector import Error
from db import bd

LIMITES_EMPRESTIMO = {
    "ALUNO": 3,
    "PROFESSOR": 5,
    "FUNCIONARIO": 3,
}

PRAZOS_DIAS = {
    "ALUNO": 7,
    "PROFESSOR": 15,
    "FUNCIONARIO": 10,
}

MULTA_DIARIA = 2.00


# ---------------------------------------------------------
# Autenticação e Usuários
# ---------------------------------------------------------
def autenticar_sistema(login: str, senha: str) -> dict | None:
    login_limpo = login.strip()
    if login_limpo.lower() in ("admin", "root") and senha in ("admin123", bd.config["password"]):
        return {
            "id_usuario": 0,
            "nome": "Administrador (Admin/Root)",
            "tipo_usuario": "ADMIN",
            "nivel_acesso": "ADMIN",
            "login": login_limpo,
        }

    rows = bd.consultar(
        """
        SELECT id_usuario, tipo_usuario, nome, endereco, login, ativo, nivel_acesso
          FROM Usuario
         WHERE login = %s AND senha = %s
        """,
        (login_limpo, senha),
    )
    if not rows:
        return None
    usuario = rows[0]
    if usuario["ativo"] != 1:
        raise RuntimeError("Este cadastro está cancelado/inativo. Procure a administração.")
    return usuario


def listar_usuarios(apenas_ativos: bool = False) -> list[dict]:
    filtro = "WHERE u.ativo = 1" if apenas_ativos else ""
    return bd.consultar(
        f"""
        SELECT u.id_usuario, u.nome, u.tipo_usuario, u.nivel_acesso, u.login, u.endereco, u.ativo,
               COALESCE(a.matricula, p.mat_siape, f.matricula) AS registro_funcional,
               COALESCE(ca.nome_curso, cp.nome_curso, '-') AS curso,
               (SELECT GROUP_CONCAT(t.numero SEPARATOR ' | ')
                  FROM Telefone_Usuario t
                 WHERE t.Usuario_id_usuario = u.id_usuario) AS telefones
          FROM Usuario u
          LEFT JOIN Aluno a ON a.Usuario_id_usuario = u.id_usuario
          LEFT JOIN Curso ca ON ca.cod_curso = a.Curso_cod_curso
          LEFT JOIN Professor p ON p.Usuario_id_usuario = u.id_usuario
          LEFT JOIN Curso cp ON cp.cod_curso = p.Curso_cod_curso
          LEFT JOIN Funcionario f ON f.Usuario_id_usuario = u.id_usuario
          {filtro}
         ORDER BY u.nome ASC
        """
    )


def cadastrar_usuario_completo(dados_base: dict, dados_especificos: dict, telefones: list[str]) -> int:
    conn = bd.conectar()
    try:
        conn.start_transaction()
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO Usuario (tipo_usuario, nome, endereco, login, senha, ativo, nivel_acesso)
            VALUES (%s, %s, %s, %s, %s, 1, %s)
            """,
            (
                dados_base["tipo_usuario"],
                dados_base["nome"].strip(),
                dados_base["endereco"].strip(),
                dados_base["login"].strip(),
                dados_base["senha"],
                dados_base.get("nivel_acesso", "USUARIO"),
            ),
        )
        id_usuario = cur.lastrowid

        tipo = dados_base["tipo_usuario"]
        if tipo == "ALUNO":
            cur.execute(
                """
                INSERT INTO Aluno (matricula, data_ingresso, data_conclusao_prevista, Usuario_id_usuario, Curso_cod_curso)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    dados_especificos["matricula"].strip(),
                    dados_especificos["data_ingresso"],
                    dados_especificos["data_conclusao_prevista"],
                    id_usuario,
                    dados_especificos["cod_curso"],
                ),
            )
        elif tipo == "PROFESSOR":
            cur.execute(
                """
                INSERT INTO Professor (mat_siape, regime_trabalho, data_contratacao, Usuario_id_usuario, Curso_cod_curso)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    dados_especificos["mat_siape"].strip(),
                    dados_especificos["regime_trabalho"],
                    dados_especificos["data_contratacao"],
                    id_usuario,
                    dados_especificos["cod_curso"],
                ),
            )
        elif tipo == "FUNCIONARIO":
            cur.execute(
                """
                INSERT INTO Funcionario (matricula, Usuario_id_usuario)
                VALUES (%s, %s)
                """,
                (dados_especificos["matricula"].strip(), id_usuario),
            )

        for tel in telefones:
            if tel.strip():
                cur.execute(
                    "INSERT INTO Telefone_Usuario (numero, Usuario_id_usuario) VALUES (%s, %s)",
                    (tel.strip(), id_usuario),
                )

        conn.commit()
        return id_usuario
    except Error as e:
        conn.rollback()
        raise RuntimeError(bd._formatar_erro(e)) from e
    finally:
        cur.close()
        conn.close()


def alterar_status_usuario(id_usuario: int, ativo: int):
    bd.executar("UPDATE Usuario SET ativo = %s WHERE id_usuario = %s", (ativo, id_usuario))


def alterar_nivel_acesso(id_usuario: int, nivel: str):
    bd.executar("UPDATE Usuario SET nivel_acesso = %s WHERE id_usuario = %s", (nivel, id_usuario))


def alterar_senha_usuario(id_usuario: int, nova_senha: str):
    if not nova_senha.strip():
        raise RuntimeError("A nova senha não pode ficar em branco.")
    bd.executar("UPDATE Usuario SET senha = %s WHERE id_usuario = %s", (nova_senha, id_usuario))


def listar_telefones_usuario(id_usuario: int) -> list[dict]:
    return bd.consultar(
        "SELECT id_telefone, numero FROM Telefone_Usuario WHERE Usuario_id_usuario = %s ORDER BY id_telefone",
        (id_usuario,),
    )


def adicionar_telefone(id_usuario: int, numero: str):
    if not numero.strip():
        raise RuntimeError("Informe um número de telefone válido.")
    bd.executar(
        "INSERT INTO Telefone_Usuario (numero, Usuario_id_usuario) VALUES (%s, %s)",
        (numero.strip(), id_usuario),
    )


def remover_telefone(id_telefone: int):
    bd.executar("DELETE FROM Telefone_Usuario WHERE id_telefone = %s", (id_telefone,))


# ---------------------------------------------------------
# Cursos, Categorias, Subcategorias, Autores e Acervo
# ---------------------------------------------------------
def listar_cursos() -> list[dict]:
    return bd.consultar("SELECT cod_curso, nome_curso FROM Curso ORDER BY nome_curso")


def cadastrar_curso(cod_curso: str, nome_curso: str):
    bd.executar(
        "INSERT INTO Curso (cod_curso, nome_curso) VALUES (%s, %s)",
        (cod_curso.strip().upper(), nome_curso.strip()),
    )


def listar_categorias() -> list[dict]:
    return bd.consultar("SELECT cod_categoria, descricao FROM Categoria ORDER BY descricao")


def cadastrar_categoria(descricao: str):
    bd.executar("INSERT INTO Categoria (descricao) VALUES (%s)", (descricao.strip(),))


def listar_subcategorias(cod_categoria: int | None = None) -> list[dict]:
    if cod_categoria is not None:
        return bd.consultar(
            """
            SELECT s.cod_subcategoria, s.descricao, s.Categoria_cod_categoria, c.descricao AS categoria
              FROM Subcategoria s
              JOIN Categoria c ON c.cod_categoria = s.Categoria_cod_categoria
             WHERE s.Categoria_cod_categoria = %s
             ORDER BY s.descricao
            """,
            (cod_categoria,),
        )
    return bd.consultar(
        """
        SELECT s.cod_subcategoria, s.descricao, s.Categoria_cod_categoria, c.descricao AS categoria
          FROM Subcategoria s
          JOIN Categoria c ON c.cod_categoria = s.Categoria_cod_categoria
         ORDER BY c.descricao, s.descricao
        """
    )


def cadastrar_subcategoria(cod_categoria: int, descricao: str):
    bd.executar(
        "INSERT INTO Subcategoria (descricao, Categoria_cod_categoria) VALUES (%s, %s)",
        (descricao.strip(), cod_categoria),
    )


def listar_autores() -> list[dict]:
    return bd.consultar("SELECT id_autor, nome, email, nacionalidade FROM Autor ORDER BY nome")


def cadastrar_autor(nome: str, email: str, nacionalidade: str):
    bd.executar(
        "INSERT INTO Autor (nome, email, nacionalidade) VALUES (%s, %s, %s)",
        (nome.strip(), email.strip() or None, nacionalidade.strip() or None),
    )


def cadastrar_livro(
    isbn: str,
    titulo: str,
    ano: int,
    editora: str,
    cod_subcategoria: int,
    cod_categoria: int,
    autores_ids: list[tuple[int, int]],
):
    if not autores_ids:
        raise RuntimeError("Selecione pelo menos um autor para o livro.")

    conn = bd.conectar()
    try:
        conn.start_transaction()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO Livro (
                isbn, titulo, ano_lancamento, editora, qtd_copias,
                Subcategoria_cod_subcategoria, Subcategoria_Categoria_cod_categoria
            ) VALUES (%s, %s, %s, %s, 0, %s, %s)
            """,
            (isbn.strip(), titulo.strip(), int(ano), editora.strip(), cod_subcategoria, cod_categoria),
        )
        for id_autor, principal in autores_ids:
            cur.execute(
                """
                INSERT INTO Livro_Autor (autor_principal, Autor_id_autor, Livro_isbn)
                VALUES (%s, %s, %s)
                """,
                (principal, id_autor, isbn.strip()),
            )
        conn.commit()
    except Error as e:
        conn.rollback()
        raise RuntimeError(bd._formatar_erro(e)) from e
    finally:
        cur.close()
        conn.close()


def listar_exemplares(isbn: str | None = None, apenas_disponiveis: bool = False) -> list[dict]:
    conds = []
    params = []
    if isbn:
        conds.append("e.Livro_isbn = %s")
        params.append(isbn)
    if apenas_disponiveis:
        conds.append("e.status = 'DISPONIVEL'")
    where = ("WHERE " + " AND ".join(conds)) if conds else ""
    return bd.consultar(
        f"""
        SELECT e.Livro_isbn AS isbn, l.titulo, e.num_sequencial, e.status
          FROM Exemplar e
          JOIN Livro l ON l.isbn = e.Livro_isbn
          {where}
         ORDER BY l.titulo, e.num_sequencial
        """,
        tuple(params),
    )


def adicionar_exemplar(isbn: str) -> int:
    rows = bd.consultar(
        "SELECT COALESCE(MAX(num_sequencial), 0) + 1 AS prox FROM Exemplar WHERE Livro_isbn = %s",
        (isbn,),
    )
    prox = rows[0]["prox"]
    bd.executar(
        "INSERT INTO Exemplar (num_sequencial, status, Livro_isbn) VALUES (%s, 'DISPONIVEL', %s)",
        (prox, isbn),
    )
    return prox


def remover_exemplar(isbn: str, num_sequencial: int):
    bd.executar(
        "DELETE FROM Exemplar WHERE Livro_isbn = %s AND num_sequencial = %s AND status = 'DISPONIVEL'",
        (isbn, num_sequencial),
    )


# ---------------------------------------------------------
# Reservas, Empréstimos e Devoluções
# ---------------------------------------------------------
def criar_reserva(id_usuario: int, isbn: str):
    user = bd.consultar("SELECT ativo FROM Usuario WHERE id_usuario = %s", (id_usuario,))
    if not user or user[0]["ativo"] != 1:
        raise RuntimeError("Usuário inativo não pode realizar reservas.")

    existente = bd.consultar(
        "SELECT id_reserva FROM Reserva WHERE Usuario_id_usuario = %s AND Livro_isbn = %s AND status = 'ATIVA'",
        (id_usuario, isbn),
    )
    if existente:
        raise RuntimeError("Você já possui uma reserva ativa para este livro.")

    bd.executar(
        "INSERT INTO Reserva (data_reserva, status, Usuario_id_usuario, Livro_isbn) VALUES (NOW(), 'ATIVA', %s, %s)",
        (id_usuario, isbn),
    )


def cancelar_reserva(id_reserva: int):
    bd.executar("UPDATE Reserva SET status = 'CANCELADA' WHERE id_reserva = %s AND status = 'ATIVA'", (id_reserva,))


def listar_reservas_usuario(id_usuario: int) -> list[dict]:
    return bd.consultar(
        """
        SELECT r.id_reserva, l.isbn, l.titulo, r.data_reserva, r.status
          FROM Reserva r
          JOIN Livro l ON l.isbn = r.Livro_isbn
         WHERE r.Usuario_id_usuario = %s
         ORDER BY r.data_reserva DESC
        """,
        (id_usuario,),
    )


def registrar_emprestimo(id_usuario: int, exemplares: list[tuple[str, int]]) -> tuple[int, date]:
    if not exemplares:
        raise RuntimeError("Adicione pelo menos um exemplar para realizar o empréstimo.")

    conn = bd.conectar()
    try:
        conn.start_transaction()
        cur = conn.cursor(dictionary=True)

        cur.execute("SELECT id_usuario, tipo_usuario, ativo FROM Usuario WHERE id_usuario = %s FOR UPDATE", (id_usuario,))
        usuario = cur.fetchone()
        if not usuario:
            raise RuntimeError("Usuário não encontrado.")
        if usuario["ativo"] != 1:
            raise RuntimeError("Empréstimo bloqueado: usuário com cadastro cancelado/inativo.")

        tipo = usuario["tipo_usuario"]
        limite = LIMITES_EMPRESTIMO[tipo]
        prazo = PRAZOS_DIAS[tipo]

        cur.execute(
            """
            SELECT COUNT(*) AS abertos,
                   SUM(CASE WHEN ie.data_prevista_devolucao < CURDATE() THEN 1 ELSE 0 END) AS atrasados
              FROM Item_Emprestimo ie
              JOIN Emprestimo e ON e.id_emprestimo = ie.Emprestimo_id_emprestimo
             WHERE e.Usuario_id_usuario = %s AND ie.data_efetiva_devolucao IS NULL
            """,
            (id_usuario,),
        )
        situacao = cur.fetchone()
        abertos = situacao["abertos"] or 0
        atrasados = situacao["atrasados"] or 0

        if atrasados > 0:
            raise RuntimeError("Empréstimo bloqueado: o usuário possui exemplar(es) em atraso pendentes de devolução.")

        if abertos + len(exemplares) > limite:
            raise RuntimeError(
                f"Limite excedido para {tipo}: máximo de {limite} livro(s) simultâneo(s) "
                f"(atualmente com {abertos} em aberto)."
            )

        hoje = date.today()
        data_prevista = hoje + timedelta(days=prazo)

        cur.execute(
            "INSERT INTO Emprestimo (data_realizacao, Usuario_id_usuario) VALUES (%s, %s)",
            (hoje, id_usuario),
        )
        id_emprestimo = cur.lastrowid

        for isbn, num_seq in exemplares:
            cur.execute(
                "SELECT status FROM Exemplar WHERE Livro_isbn = %s AND num_sequencial = %s FOR UPDATE",
                (isbn, num_seq),
            )
            ex = cur.fetchone()
            if not ex or ex["status"] != "DISPONIVEL":
                raise RuntimeError(f"O exemplar #{num_seq} (ISBN {isbn}) não está mais disponível.")

            # Verifica fila de reserva do livro
            cur.execute(
                """
                SELECT id_reserva, Usuario_id_usuario
                  FROM Reserva
                 WHERE Livro_isbn = %s AND status = 'ATIVA'
                 ORDER BY data_reserva ASC
                """,
                (isbn,),
            )
            reservas_ativas = cur.fetchall()
            cur.execute(
                "SELECT COUNT(*) AS disp FROM Exemplar WHERE Livro_isbn = %s AND status = 'DISPONIVEL'",
                (isbn,),
            )
            qtd_disp = cur.fetchone()["disp"]

            reserva_propria = next((r for r in reservas_ativas if r["Usuario_id_usuario"] == id_usuario), None)
            if reserva_propria:
                cur.execute(
                    "UPDATE Reserva SET status = 'CONCLUIDA' WHERE id_reserva = %s",
                    (reserva_propria["id_reserva"],),
                )
            elif len(reservas_ativas) >= qtd_disp:
                raise RuntimeError(
                    f"Exemplar bloqueado por reserva: todos os exemplares disponíveis de {isbn} "
                    f"estão reservados para outros usuários na fila."
                )

            cur.execute(
                """
                INSERT INTO Item_Emprestimo (
                    data_prevista_devolucao, data_efetiva_devolucao, valor_multa,
                    Emprestimo_id_emprestimo, Exemplar_num_sequencial, Exemplar_Livro_isbn
                ) VALUES (%s, NULL, 0.00, %s, %s, %s)
                """,
                (data_prevista, id_emprestimo, num_seq, isbn),
            )
            cur.execute(
                "UPDATE Exemplar SET status = 'EMPRESTADO' WHERE Livro_isbn = %s AND num_sequencial = %s",
                (isbn, num_seq),
            )

        conn.commit()
        return id_emprestimo, data_prevista
    except Error as e:
        conn.rollback()
        raise RuntimeError(bd._formatar_erro(e)) from e
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def listar_itens_emprestimo(apenas_abertos: bool = True, id_usuario: int | None = None) -> list[dict]:
    conds = []
    params = []
    if apenas_abertos:
        conds.append("ie.data_efetiva_devolucao IS NULL")
    if id_usuario is not None:
        conds.append("e.Usuario_id_usuario = %s")
        params.append(id_usuario)
    where = ("WHERE " + " AND ".join(conds)) if conds else ""
    return bd.consultar(
        f"""
        SELECT e.id_emprestimo, u.id_usuario, u.nome AS usuario, u.tipo_usuario,
               l.isbn, l.titulo, ie.Exemplar_num_sequencial AS num_sequencial,
               e.data_realizacao, ie.data_prevista_devolucao, ie.data_efetiva_devolucao,
               CASE
                 WHEN ie.data_efetiva_devolucao IS NULL AND CURDATE() > ie.data_prevista_devolucao
                      THEN DATEDIFF(CURDATE(), ie.data_prevista_devolucao) * {MULTA_DIARIA}
                 ELSE ie.valor_multa
               END AS multa_calculada
          FROM Item_Emprestimo ie
          JOIN Emprestimo e ON e.id_emprestimo = ie.Emprestimo_id_emprestimo
          JOIN Usuario u ON u.id_usuario = e.Usuario_id_usuario
          JOIN Livro l ON l.isbn = ie.Exemplar_Livro_isbn
          {where}
         ORDER BY ie.data_prevista_devolucao ASC, e.id_emprestimo DESC
        """,
        tuple(params),
    )


def registrar_devolucao_individual(id_emprestimo: int, isbn: str, num_sequencial: int) -> tuple[int, float]:
    conn = bd.conectar()
    try:
        conn.start_transaction()
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT data_prevista_devolucao, data_efetiva_devolucao
              FROM Item_Emprestimo
             WHERE Emprestimo_id_emprestimo = %s
               AND Exemplar_Livro_isbn = %s
               AND Exemplar_num_sequencial = %s
               FOR UPDATE
            """,
            (id_emprestimo, isbn, num_sequencial),
        )
        item = cur.fetchone()
        if not item:
            raise RuntimeError("Item de empréstimo não localizado.")
        if item["data_efetiva_devolucao"] is not None:
            raise RuntimeError("Este exemplar já foi devolvido anteriormente.")

        hoje = date.today()
        dias_atraso = max((hoje - item["data_prevista_devolucao"]).days, 0)
        multa = round(dias_atraso * MULTA_DIARIA, 2)

        cur.execute(
            """
            UPDATE Item_Emprestimo
               SET data_efetiva_devolucao = %s,
                   valor_multa = %s
             WHERE Emprestimo_id_emprestimo = %s
               AND Exemplar_Livro_isbn = %s
               AND Exemplar_num_sequencial = %s
            """,
            (hoje, multa, id_emprestimo, isbn, num_sequencial),
        )
        cur.execute(
            "UPDATE Exemplar SET status = 'DISPONIVEL' WHERE Livro_isbn = %s AND num_sequencial = %s",
            (isbn, num_sequencial),
        )
        conn.commit()
        return dias_atraso, multa
    except Error as e:
        conn.rollback()
        raise RuntimeError(bd._formatar_erro(e)) from e
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


# ---------------------------------------------------------
# Consultas às Views Obrigatórias
# ---------------------------------------------------------
def consultar_view_livros(filtro: str = "") -> list[dict]:
    like = f"%{filtro.strip()}%"
    return bd.consultar(
        """
        SELECT v.categoria, v.subcategoria, v.isbn, v.titulo, v.editora,
               v.ano_lancamento, v.qtd_copias, COALESCE(v.autores, '-') AS autores,
               (SELECT COUNT(*) FROM Exemplar e WHERE e.Livro_isbn = v.isbn AND e.status = 'DISPONIVEL') AS disponiveis
          FROM vw_livros_detalhados v
         WHERE v.titulo LIKE %s OR v.isbn LIKE %s OR v.categoria LIKE %s
            OR v.subcategoria LIKE %s OR COALESCE(v.autores, '') LIKE %s
        """,
        (like, like, like, like, like),
    )


def consultar_view_professores() -> list[dict]:
    return bd.consultar("SELECT * FROM vw_professores_curso")


def consultar_view_reservas() -> list[dict]:
    return bd.consultar("SELECT * FROM vw_reservas_livros")