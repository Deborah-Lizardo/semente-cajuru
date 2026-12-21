-- Usuário próprio do sistema no MySQL, para o Flask e o node_backend não usarem o root
-- (requisito RNF002 da apresentação do projeto).
--
-- 1. Troque 'troque-esta-senha' por uma senha forte.
-- 2. Rode como root, depois do schema.sql:
--      mysql -u root -p < database/usuario_app.sql
-- 3. No .env, use DB_USER=semente_app e DB_PASSWORD=<a senha que você escolheu>.

CREATE USER IF NOT EXISTS 'semente_app'@'localhost' IDENTIFIED BY 'troque-esta-senha';
CREATE USER IF NOT EXISTS 'semente_app'@'127.0.0.1' IDENTIFIED BY 'troque-esta-senha';

-- Só o necessário para o dia a dia: ler e gravar dados. Sem criar, apagar ou alterar tabelas.
GRANT SELECT, INSERT, UPDATE, DELETE ON controle_ponto.* TO 'semente_app'@'localhost';
GRANT SELECT, INSERT, UPDATE, DELETE ON controle_ponto.* TO 'semente_app'@'127.0.0.1';
