import mysql.connector
from mysql.connector import Error


class GerenciadorBD:
    def __init__(self):
        self.config = {
            "host": "127.0.0.1",
            "port": 3306,
            "user": "",
            "password": "",
            "database": "equipe509747",
            "charset": "utf8mb4",
            "use_unicode": True,
        }

    def configurar(self, host: str, port: int, user: str, password: str, database: str = "equipe509747"):
        self.config["host"] = host.strip() or "127.0.0.1"
        self.config["port"] = int(port)
        self.config["user"] = user.strip()
        self.config["password"] = password
        self.config["database"] = database.strip() or "equipe509747"

    def conectar(self):
        return mysql.connector.connect(**self.config)

    def testar_conexao(self) -> tuple[bool, str]:
        try:
            conn = self.conectar()
            if conn.is_connected():
                cursor = conn.cursor()
                cursor.execute("SELECT VERSION(), DATABASE();")
                versao, banco = cursor.fetchone()
                cursor.close()
                conn.close()
                return True, f"Conectado ao MySQL {versao} (banco: {banco})."
            return False, "Não foi possível estabelecer conexão com o servidor."
        except Error as e:
            return False, self._formatar_erro(e)

    def consultar(self, sql: str, params: tuple = ()) -> list[dict]:
        conn = self.conectar()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(sql, params)
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    def executar(self, sql: str, params: tuple = ()) -> int:
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            conn.commit()
            return cursor.lastrowid
        except Error as e:
            conn.rollback()
            raise RuntimeError(self._formatar_erro(e)) from e
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def _formatar_erro(erro: Error) -> str:
        # Erro 1644 corresponde ao SIGNAL SQLSTATE '45000' disparado pelos triggers
        if erro.errno == 1644:
            return erro.msg
        if erro.errno == 1062:
            return "Registro duplicado: já existe um cadastro com essa chave ou matrícula/login."
        if erro.errno == 1451:
            return "Operação bloqueada: este registro possui vínculos ativos em outras tabelas."
        if erro.errno == 1045:
            return "Acesso negado: usuário ou senha do MySQL inválidos."
        return f"Erro no banco de dados ({erro.errno}): {erro.msg}"


bd = GerenciadorBD()