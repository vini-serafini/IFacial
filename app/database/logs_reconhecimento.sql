CREATE TABLE IF NOT EXISTS logs_reconhecimento (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    aluno_id INT NULL,
    nome VARCHAR(255) NOT NULL,
    matricula VARCHAR(50) NOT NULL,
    entrada DATETIME(6) NOT NULL,
    saida DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    INDEX idx_logs_reconhecimento_aluno_id (aluno_id),
    INDEX idx_logs_reconhecimento_matricula (matricula),
    INDEX idx_logs_reconhecimento_entrada (entrada),
    CONSTRAINT fk_logs_reconhecimento_aluno
        FOREIGN KEY (aluno_id) REFERENCES alunos (id)
        ON UPDATE CASCADE
        ON DELETE SET NULL,
    CONSTRAINT chk_logs_reconhecimento_horarios
        CHECK (saida >= entrada)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_general_ci;
