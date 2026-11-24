import getpass
import mysql.connector
from mysql.connector import Error

usuario = input("Usuário do MySQL (ex: root): ")
senha = getpass.getpass("Senha do MySQL: ")

try:
    conexao = mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user=usuario,
        password=senha,
        database="equipe509747"
    )

    if conexao.is_connected():
        cursor = conexao.cursor()
        cursor.execute("SELECT VERSION(), DATABASE();")
        versao, banco = cursor.fetchone()
        print(f"\nConexão bem-sucedida!")
        print(f"Servidor MySQL: {versao}")
        print(f"Banco ativo: {banco}")
        cursor.close()
        conexao.close()

except Error as erro:
    print(f"\nErro ao conectar ao MySQL: {erro}")