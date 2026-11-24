USE `equipe509747`;

-- Categorias e Subcategorias
INSERT INTO `Categoria` (`cod_categoria`, `descricao`) VALUES
(1, 'Computação'),
(2, 'Matemática'),
(3, 'Engenharia');

INSERT INTO `Subcategoria` (`cod_subcategoria`, `descricao`, `Categoria_cod_categoria`) VALUES
(1, 'Banco de Dados', 1),
(2, 'Sistemas Operacionais', 1),
(3, 'Cálculo Diferencial', 2),
(4, 'Sistemas de Controle', 3);

-- Cursos
INSERT INTO `Curso` (`cod_curso`, `nome_curso`) VALUES
('EC-SOB', 'Engenharia da Computação'),
('EE-SOB', 'Engenharia Elétrica');

-- Autores
INSERT INTO `Autor` (`id_autor`, `nome`, `email`, `nacionalidade`) VALUES
(1, 'Ramez Elmasri', 'elmasri@uta.edu', 'Egípcia'),
(2, 'Shamkant B. Navathe', 'navathe@gatech.edu', 'Indiana'),
(3, 'Abraham Silberschatz', 'avi@cs.yale.edu', 'Israelense'),
(4, 'James Stewart', NULL, 'Canadense');

-- Livros (qtd_copias inicia em 0 e sera atualizada automaticamente pelo trigger de Exemplar)
INSERT INTO `Livro` (`isbn`, `titulo`, `ano_lancamento`, `editora`, `qtd_copias`, `Subcategoria_cod_subcategoria`, `Subcategoria_Categoria_cod_categoria`) VALUES
('978-8543014159', 'Sistemas de Banco de Dados', 2018, 'Pearson', 0, 1, 1),
('978-8535283655', 'Sistemas Operacionais com Java', 2016, 'LTC', 0, 2, 1),
('978-8522125845', 'Cálculo - Volume 1', 2016, 'Cengage Learning', 0, 3, 2);

INSERT INTO `Livro_Autor` (`autor_principal`, `Autor_id_autor`, `Livro_isbn`) VALUES
(1, 1, '978-8543014159'),
(0, 2, '978-8543014159'),
(1, 3, '978-8535283655'),
(1, 4, '978-8522125845');

-- Exemplares (dispara trg_incrementa_qtd_copias automaticamente)
INSERT INTO `Exemplar` (`num_sequencial`, `status`, `Livro_isbn`) VALUES
(1, 'DISPONIVEL', '978-8543014159'),
(2, 'DISPONIVEL', '978-8543014159'),
(3, 'DISPONIVEL', '978-8543014159'),
(1, 'DISPONIVEL', '978-8535283655'),
(2, 'DISPONIVEL', '978-8535283655'),
(1, 'DISPONIVEL', '978-8522125845');

-- Usuarios (Bibliotecario, Aluno, Professor e Funcionario)
INSERT INTO `Usuario` (`id_usuario`, `tipo_usuario`, `nome`, `endereco`, `login`, `senha`, `ativo`, `nivel_acesso`) VALUES
(1, 'FUNCIONARIO', 'Carla Mendes (Bibliotecária)', 'Rua Coronel Mont Alverne, 120, Sobral - CE', 'biblio', '1234', 1, 'BIBLIOTECARIO'),
(2, 'ALUNO', 'Lucas Andrade', 'Av. John Sanford, 450, Sobral - CE', 'lucas.aluno', '1234', 1, 'USUARIO'),
(3, 'PROFESSOR', 'Dr. Marcos Vinícius', 'Rua Menino Deus, 310, Sobral - CE', 'marcos.prof', '1234', 1, 'USUARIO'),
(4, 'FUNCIONARIO', 'Fernanda Lima', 'Rua Domingos Olímpio, 88, Sobral - CE', 'fernanda.func', '1234', 1, 'USUARIO');

INSERT INTO `Telefone_Usuario` (`numero`, `Usuario_id_usuario`) VALUES
('(88) 99911-2233', 1),
('(88) 98822-3344', 2),
('(88) 3611-4455', 2),
('(88) 99733-4455', 3),
('(88) 99644-5566', 4);

INSERT INTO `Funcionario` (`matricula`, `Usuario_id_usuario`) VALUES
('FUNC-001', 1),
('FUNC-002', 4);

INSERT INTO `Aluno` (`matricula`, `data_ingresso`, `data_conclusao_prevista`, `Usuario_id_usuario`, `Curso_cod_curso`) VALUES
('509747', '2021-03-01', '2027-07-30', 2, 'EC-SOB');

INSERT INTO `Professor` (`mat_siape`, `regime_trabalho`, `data_contratacao`, `Usuario_id_usuario`, `Curso_cod_curso`) VALUES
('SIAPE-194820', 'DE', '2015-08-10', 3, 'EC-SOB');

-- Reserva inicial de exemplo
INSERT INTO `Reserva` (`data_reserva`, `status`, `Usuario_id_usuario`, `Livro_isbn`) VALUES
(NOW(), 'ATIVA', 2, '978-8543014159');