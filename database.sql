-- Banco SQLite para TDE1, TDE2 e AV2. Executar apenas em um banco NOVO.

PRAGMA foreign_keys = ON;

BEGIN;

CREATE TABLE cursos (
	id INTEGER NOT NULL, 
	nome VARCHAR(120) NOT NULL, 
	descricao TEXT NOT NULL, 
	formato VARCHAR(20) NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_cursos_formato CHECK (formato IN ('presencial','ead','semi-presencial'))
);

CREATE TABLE templates (
	id INTEGER NOT NULL, 
	nome VARCHAR(120) NOT NULL, 
	nome_arquivo VARCHAR(120) NOT NULL, 
	configuracao JSON NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE usuarios (
	id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT, 
	email VARCHAR(120) NOT NULL, 
	nome VARCHAR(120) NOT NULL, 
	tipo VARCHAR(20) NOT NULL, 
	senha_hash VARCHAR(255) NOT NULL, 
	data_criacao DATETIME NOT NULL, 
	CONSTRAINT ck_usuarios_tipo CHECK (tipo IN ('admin', 'autor'))
);

CREATE UNIQUE INDEX ix_usuarios_email ON usuarios (email);

CREATE TABLE disciplinas (
	id INTEGER NOT NULL, 
	nome VARCHAR(120) NOT NULL, 
	descricao TEXT NOT NULL, 
	carga_horaria INTEGER NOT NULL, 
	turno VARCHAR(20) NOT NULL, 
	curso_id INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_disciplinas_carga CHECK (carga_horaria > 0), 
	CONSTRAINT ck_disciplinas_turno CHECK (turno IN ('vespertino','noturno')), 
	FOREIGN KEY(curso_id) REFERENCES cursos (id) ON DELETE RESTRICT
);

CREATE INDEX ix_disciplinas_curso_id ON disciplinas (curso_id);

CREATE TABLE usuario_cursos (
	usuario_id INTEGER NOT NULL, 
	curso_id INTEGER NOT NULL, 
	PRIMARY KEY (usuario_id, curso_id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE, 
	FOREIGN KEY(curso_id) REFERENCES cursos (id) ON DELETE RESTRICT
);

CREATE TABLE avaliacoes (
	id INTEGER NOT NULL, 
	curso_id INTEGER NOT NULL, 
	disciplina_id INTEGER NOT NULL, 
	autor_id INTEGER NOT NULL, 
	semestre VARCHAR(30) NOT NULL, 
	docente VARCHAR(120) NOT NULL, 
	data_avaliacao DATE NOT NULL, 
	data_elaboracao DATE NOT NULL, 
	tipo VARCHAR(40) NOT NULL, 
	valor NUMERIC(10, 2) NOT NULL, 
	quantidade_multipla_escolha INTEGER NOT NULL, 
	quantidade_abertas INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_avaliacoes_valor CHECK (valor > 0), 
	CONSTRAINT ck_avaliacoes_quantidades CHECK (quantidade_multipla_escolha >= 0 AND quantidade_abertas >= 0), 
	CONSTRAINT ck_avaliacoes_tipo CHECK (tipo IN ('AV1','AV1-SEGUNDA-CHAMADA','AV1-ADAPTADA','AV1-ADAPTADA-SEGUNDA-CHAMADA','AV2','AV2-SEGUNDA-CHAMADA','AV2-ADAPTADA','AV2-ADAPTADA-SEGUNDA-CHAMADA','FINAL','FINAL-SEGUNDA-CHAMADA','FINAL-ADAPTADA','FINAL-ADAPTADA-SEGUNDA-CHAMADA')), 
	FOREIGN KEY(curso_id) REFERENCES cursos (id) ON DELETE RESTRICT, 
	FOREIGN KEY(disciplina_id) REFERENCES disciplinas (id) ON DELETE RESTRICT, 
	FOREIGN KEY(autor_id) REFERENCES usuarios (id) ON DELETE RESTRICT
);

CREATE INDEX ix_avaliacoes_autor_id ON avaliacoes (autor_id);

CREATE INDEX ix_avaliacoes_curso_id ON avaliacoes (curso_id);

CREATE INDEX ix_avaliacoes_disciplina_id ON avaliacoes (disciplina_id);

CREATE TABLE questoes (
	id INTEGER NOT NULL, 
	tipo VARCHAR(20) NOT NULL, 
	dificuldade VARCHAR(10) NOT NULL, 
	descricao TEXT NOT NULL, 
	disciplina_id INTEGER NOT NULL, 
	autor_id INTEGER NOT NULL, 
	quantidade_opcoes INTEGER NOT NULL, 
	opcoes JSON NOT NULL, 
	resposta_correta INTEGER, 
	ja_utilizada BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_questoes_tipo CHECK (tipo IN ('aberta','multipla_escolha')), 
	CONSTRAINT ck_questoes_dificuldade CHECK (dificuldade IN ('facil','media','dificil')), 
	CONSTRAINT ck_questoes_opcoes CHECK ((tipo='aberta' AND quantidade_opcoes=0 AND resposta_correta IS NULL) OR (tipo='multipla_escolha' AND quantidade_opcoes>=2 AND resposta_correta IS NOT NULL AND resposta_correta BETWEEN 1 AND quantidade_opcoes)), 
	FOREIGN KEY(disciplina_id) REFERENCES disciplinas (id) ON DELETE RESTRICT, 
	FOREIGN KEY(autor_id) REFERENCES usuarios (id) ON DELETE RESTRICT
);

CREATE INDEX ix_questoes_autor_id ON questoes (autor_id);

CREATE INDEX ix_questoes_disciplina_id ON questoes (disciplina_id);

CREATE TABLE usuario_disciplinas (
	usuario_id INTEGER NOT NULL, 
	disciplina_id INTEGER NOT NULL, 
	PRIMARY KEY (usuario_id, disciplina_id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE, 
	FOREIGN KEY(disciplina_id) REFERENCES disciplinas (id) ON DELETE RESTRICT
);

CREATE TABLE avaliacao_questoes (
	avaliacao_id INTEGER NOT NULL, 
	questao_id INTEGER NOT NULL, 
	valor NUMERIC(10, 2) NOT NULL, 
	ordem INTEGER NOT NULL, 
	PRIMARY KEY (avaliacao_id, questao_id), 
	CONSTRAINT ck_avaliacao_questoes_valor CHECK (valor > 0), 
	FOREIGN KEY(avaliacao_id) REFERENCES avaliacoes (id) ON DELETE CASCADE, 
	FOREIGN KEY(questao_id) REFERENCES questoes (id) ON DELETE RESTRICT
);

CREATE INDEX ix_avaliacao_questoes_questao_id ON avaliacao_questoes (questao_id);

INSERT INTO usuarios (id, email, nome, tipo, senha_hash, data_criacao) VALUES (1, 'admin@email.com', 'Administrador do Sistema', 'admin', 'scrypt:32768:8:1$ccaa4e6a0625e8e8$9586c915ee0bcf0aff90fb452721f43a655d05cf6f43fde38b665f3fb2b52c249b3996a12b51924134c3f8498d435419a5e8246974842e8479d8848cee1562cd', '2026-11-24 12:00:00');

INSERT INTO usuarios (id, email, nome, tipo, senha_hash, data_criacao) VALUES (2, 'joao@email.com', 'João Silva', 'autor', 'scrypt:32768:8:1$8de91b69696657e5$cfb46d531b2b2a8cf4a593c73c5348def061c1767e695f439e3f8a6fc18c3bf2526372a4a2990f87142b8792169ad41dfe752e1fb40f43d2472e2ae27b90eb86', '2026-11-24 12:00:00');

INSERT INTO usuarios (id, email, nome, tipo, senha_hash, data_criacao) VALUES (3, 'maria@email.com', 'Maria Oliveira', 'autor', 'scrypt:32768:8:1$e012aa0215f0ad06$ae236d146b0e37e7cd93661539c9df374b3d32506f19ec03efd82108d01a739a77206f7d177f95c2f8afeb35e725bf2b3178e41edda4120ea41fde711c3ef3b7', '2026-11-24 12:00:00');

INSERT INTO cursos (id, nome, descricao, formato) VALUES (1, 'Análise e Desenvolvimento de Sistemas', 'Curso de tecnologia', 'presencial');

INSERT INTO disciplinas (id, nome, descricao, carga_horaria, turno, curso_id) VALUES (1, 'Programação Backend', 'APIs REST e persistência', 80, 'noturno', 1);

INSERT INTO usuario_cursos (usuario_id, curso_id) VALUES (1, 1);

INSERT INTO usuario_disciplinas (usuario_id, disciplina_id) VALUES (1, 1);

INSERT INTO usuario_cursos (usuario_id, curso_id) VALUES (2, 1);

INSERT INTO usuario_disciplinas (usuario_id, disciplina_id) VALUES (2, 1);

INSERT INTO usuario_cursos (usuario_id, curso_id) VALUES (3, 1);

INSERT INTO usuario_disciplinas (usuario_id, disciplina_id) VALUES (3, 1);

INSERT INTO questoes (id, tipo, dificuldade, descricao, disciplina_id, autor_id, quantidade_opcoes, opcoes, resposta_correta, ja_utilizada) VALUES (1, 'aberta', 'media', 'Explique a função do JWT.', 1, 2, 0, '[]', NULL, 1);

INSERT INTO questoes (id, tipo, dificuldade, descricao, disciplina_id, autor_id, quantidade_opcoes, opcoes, resposta_correta, ja_utilizada) VALUES (2, 'multipla_escolha', 'facil', 'Qual método cria um recurso?', 1, 2, 3, '["GET", "POST", "DELETE"]', 2, 1);

INSERT INTO avaliacoes (id, curso_id, disciplina_id, autor_id, semestre, docente, data_avaliacao, data_elaboracao, tipo, valor, quantidade_multipla_escolha, quantidade_abertas) VALUES (1, 1, 1, 2, '2026.2', 'João Silva', '2026-12-01', '2026-11-24', 'AV2', 10, 1, 1);

INSERT INTO avaliacao_questoes (avaliacao_id, questao_id, valor, ordem) VALUES (1, 1, 5, 1);

INSERT INTO avaliacao_questoes (avaliacao_id, questao_id, valor, ordem) VALUES (1, 2, 5, 2);

INSERT INTO templates (id, nome, nome_arquivo, configuracao) VALUES (1, 'Clássico', 'classico.json', '{"instituicao":"UNIFAN — Centro Universitário Nobre","titulo":"Avaliação acadêmica","rodape":"Boa prova!","cor":"#233B55","tamanho_fonte":11,"linhas_abertas":4}');

INSERT INTO templates (id, nome, nome_arquivo, configuracao) VALUES (2, 'Adaptado', 'adaptado.json', '{"instituicao":"UNIFAN — Centro Universitário Nobre","titulo":"Avaliação adaptada","rodape":"Leia com atenção e responda no seu ritmo.","cor":"#222222","tamanho_fonte":14,"linhas_abertas":6}');

COMMIT;
