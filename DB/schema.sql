-- Banco do Sistema de Levantamento de Terreno
-- Pode ser executado no MySQL Workbench (File > Open SQL Script > Executar)
-- O app Flask também cria tudo isso sozinho ao iniciar.

CREATE DATABASE IF NOT EXISTS sistema_terreno
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE sistema_terreno;

CREATE TABLE IF NOT EXISTS usuarios (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    nome        VARCHAR(100) NOT NULL,
    usuario     VARCHAR(50)  NOT NULL UNIQUE,
    email       VARCHAR(120) NOT NULL UNIQUE,
    senha_hash  VARCHAR(255) NOT NULL,
    criado_em   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS terrenos (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id          INT           NOT NULL,
    vertices            JSON          NOT NULL,  -- [{x, y}, ...] do terreno
    vertices_construcao JSON          NOT NULL,  -- [{x, y}, ...] área a marcar (trajeto do robô)
    lado_frente         INT           NOT NULL DEFAULT 0,
    angulo_norte        DECIMAL(6,2)  NOT NULL DEFAULT 0,
    recuo_frontal       DECIMAL(8,2)  NOT NULL DEFAULT 0,
    recuo_lateral_fundo DECIMAL(8,2)  NOT NULL DEFAULT 0,
    taxa_ocupacao       DECIMAL(5,2)  NOT NULL DEFAULT 0,
    area_total          DECIMAL(12,2) NOT NULL,
    area_construivel    DECIMAL(12,2) NOT NULL,
    perimetro           DECIMAL(12,2) NOT NULL,
    criado_em           DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
);
