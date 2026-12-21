-- Usuárias de teste (dados fictícios, inspirados em mulheres pioneiras da computação e da ciência)
-- Senha de todas: 123456  (guardada como hash do werkzeug)
-- Uso: mysql -u root -p controle_ponto < database/seed.sql

USE controle_ponto;

INSERT INTO usuario (nome, email, senha_hash, tipo) VALUES
    ('Ada Lovelace', 'ada.lovelace@exemplo.com', 'scrypt:32768:8:1$NdsO7DHjtr18NR6C$28a28065f7d103e3dd4b67772b4457ab66aef157a180e88a8f4244b0aa2ea92b2a50fd6f2b0e9c9851dad5e85d5a42cdb6790a323053f1e1b646fa3c7d0dcf93', 'admin'),
    ('Grace Hopper', 'grace.hopper@exemplo.com', 'scrypt:32768:8:1$W1fE2KZvYgnaWwmI$a6744b0af7b832f2d4c53a23bfb2f7258ede536a128524786f0dcb44d38f8d4580cbc2c60584665d9386d4406c01697ce9ff65dd854cb4742d2665b924b8578e', 'voluntario'),
    ('Katherine Johnson', 'katherine.johnson@exemplo.com', 'scrypt:32768:8:1$S8lDzY274SrY9iVI$aa9c6bb2f5885051c0e0e439f155cb80e9193cc03394ea0141dbe7c118c8901a323c3b8021f108fcce43fbeffbff39ec30f32c7d34518861d433682738a49514', 'voluntario'),
    ('Margaret Hamilton', 'margaret.hamilton@exemplo.com', 'scrypt:32768:8:1$HIPRnsHpd7nBNzjO$0a7ad207c7925fa3483f5d4f46220a3961f39adfae0a6b11266ec01b3831052a4acc712a413ae4f3ae2bd585cbcf5831b4ff262165384d8f99250de3ae95758b', 'voluntario'),
    ('Marie Curie', 'marie.curie@exemplo.com', 'scrypt:32768:8:1$yWmxMPfMVz31xW4m$d4713df38e6bc395153cf3b9b0ac12f65e69c291604837d822f4329c1363c6c94ed86b50ae173e34f6e21abf01591feeaa664dfaf9b2982c31039a47cce62963', 'voluntario'),
    ('Hedy Lamarr', 'hedy.lamarr@exemplo.com', 'scrypt:32768:8:1$kDIgMSfyWx7GZVAs$ccc83bbbef054d9fc0395a2ec3df2648418085a43e414556b18d10963635e0e106e3fa528f5a7934e39dc2052d22eeb6fded70ffb5aaa6685f2a76c853e8ba94', 'voluntario');

-- Crachás RFID das voluntárias (o primeiro é o UID que aparece no teste da ESP32)
UPDATE usuario SET chip_rfid = 'd659157e' WHERE email = 'grace.hopper@exemplo.com';
UPDATE usuario SET chip_rfid = '4a8c2f1b' WHERE email = 'katherine.johnson@exemplo.com';
UPDATE usuario SET chip_rfid = '7e31b9d0' WHERE email = 'margaret.hamilton@exemplo.com';
UPDATE usuario SET chip_rfid = 'c25a6e84' WHERE email = 'marie.curie@exemplo.com';
UPDATE usuario SET chip_rfid = '19f0d37a' WHERE email = 'hedy.lamarr@exemplo.com';

-- Alguns registros de ponto para o histórico não começar vazio
INSERT INTO registro_ponto (usuario_id, tipo, data_hora)
SELECT id, 'entrada', '2025-10-20 08:02:00' FROM usuario WHERE email = 'grace.hopper@exemplo.com' UNION ALL
SELECT id, 'saida',   '2025-10-20 12:05:00' FROM usuario WHERE email = 'grace.hopper@exemplo.com' UNION ALL
SELECT id, 'entrada', '2025-10-21 13:58:00' FROM usuario WHERE email = 'katherine.johnson@exemplo.com' UNION ALL
SELECT id, 'saida',   '2025-10-21 18:01:00' FROM usuario WHERE email = 'katherine.johnson@exemplo.com' UNION ALL
SELECT id, 'entrada', '2025-10-22 09:00:00' FROM usuario WHERE email = 'margaret.hamilton@exemplo.com' UNION ALL
SELECT id, 'saida',   '2025-10-22 11:30:00' FROM usuario WHERE email = 'margaret.hamilton@exemplo.com';

-- Um chamado já aberto, para a tela de Chamados do admin não começar vazia
INSERT INTO chamado_suporte (usuario_id, motivo)
SELECT id, 'O QR Code não abre no celular' FROM usuario WHERE email = 'hedy.lamarr@exemplo.com';
