-- Banco do controle de ponto do Projeto Semente Cajuru
-- Uso: mysql -u root -p < database/schema.sql

CREATE DATABASE IF NOT EXISTS controle_ponto
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE controle_ponto;

-- Usuários do sistema (voluntários e administradores)
CREATE TABLE IF NOT EXISTS usuario (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    nome        VARCHAR(120) NOT NULL,
    email       VARCHAR(160) NOT NULL UNIQUE,
    senha_hash  VARCHAR(255) NOT NULL,          -- hash gerado pelo werkzeug, nunca a senha pura
    tipo        ENUM('voluntario', 'admin') NOT NULL DEFAULT 'voluntario',
    chip_rfid   VARCHAR(32) NULL UNIQUE,        -- número do crachá lido pela ESP32 (ex.: d659157e)
    criado_em   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Chamados de suporte: quando o QR Code falha, a voluntária pede ajuda
-- e um administrador registra o ponto por ela
CREATE TABLE IF NOT EXISTS chamado_suporte (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id    INT NOT NULL,
    motivo        VARCHAR(255) NOT NULL,
    status        ENUM('aberto', 'resolvido') NOT NULL DEFAULT 'aberto',
    criado_em     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolvido_em  DATETIME NULL,
    resolvido_por INT NULL,                     -- administrador que atendeu
    resolucao     VARCHAR(255) NULL,            -- o que foi feito
    CONSTRAINT fk_chamado_usuario
        FOREIGN KEY (usuario_id) REFERENCES usuario (id)
        ON DELETE CASCADE,
    CONSTRAINT fk_chamado_admin
        FOREIGN KEY (resolvido_por) REFERENCES usuario (id)
        ON DELETE SET NULL,
    INDEX idx_chamado_status (status, criado_em)
);

-- Cada batida de ponto (entrada ou saída)
CREATE TABLE IF NOT EXISTS registro_ponto (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id  INT NOT NULL,
    tipo        ENUM('entrada', 'saida') NOT NULL,
    data_hora   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    -- automatico = QR Code, rfid = crachá no leitor da ESP32, manual = feito pelo suporte
    origem      ENUM('automatico', 'manual', 'rfid') NOT NULL DEFAULT 'automatico',
    chamado_id  INT NULL,                       -- chamado que originou o registro manual
    CONSTRAINT fk_registro_usuario
        FOREIGN KEY (usuario_id) REFERENCES usuario (id)
        ON DELETE CASCADE,
    CONSTRAINT fk_registro_chamado
        FOREIGN KEY (chamado_id) REFERENCES chamado_suporte (id)
        ON DELETE SET NULL,
    INDEX idx_registro_usuario_data (usuario_id, data_hora)
);
