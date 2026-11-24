# TrabalhoBD-2026_2-Equipe509747-Biblioteca
Equipe509747
Ádrian Emanoel Oliveira Azevedo - 509747
Gilliard Ripardo Furtado - 581454
Lucas Vinicius Lima Cavalcante - 566004 

# Sistema de Gerenciamento de Biblioteca — Equipe 509747

Aplicação desktop em Python integrada ao MySQL para controle de acervo, usuários, reservas, empréstimos e devoluções com cálculo automático de multas.

## Tecnologias e Versões
* **SGBD:** MySQL Server 5.7.44-log (`equipe509747`, `utf8mb4`)
* **Modelagem:** MySQL Workbench (Diagrama EER com 15 tabelas)
* **Linguagem:** Python 3.15.2 (interface gráfica `tkinter` / `ttk`)
* **IDE:** Visual Studio Code 1.147.0
* **Bibliotecas:** `mysql-connector-python` e `PyInstaller`

## Estrutura do Repositório
* `modelagem/` — Modelo relacional (`.mwb`) e diagrama EER (`.png`).
* `script/` — Scripts SQL de criação (`01_criacao_banco.sql` com tabelas, 3 triggers e 3 views) e povoamento (`02_povoamento.sql`).
* `app/` — Código-fonte modular da aplicação (`main.py`, `db.py`, `regras.py`, `telas_admin.py`, `telas_biblio.py`, `telas_usuario.py`).
* `docs/` — Documentação descritiva das ferramentas, manual de utilização e slides da apresentação.

## Como Executar
1. No MySQL Workbench, execute `script/01_criacao_banco.sql` e depois `script/02_povoamento.sql`.
2. Execute o arquivo `executavel/SistemaBiblioteca_509747.exe` **ou** rode via código-fonte:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   python app\main.py