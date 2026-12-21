# Modelo do banco de dados

Banco `controle_ponto` (MySQL). O script que cria as tabelas está em
[`database/schema.sql`](../database/schema.sql), e os dados de teste em
[`database/seed.sql`](../database/seed.sql).

## Modelo atual

```mermaid
erDiagram
    usuario ||--o{ registro_ponto : "bate ponto"
    usuario ||--o{ chamado_suporte : "abre"
    usuario |o--o{ chamado_suporte : "resolve (admin)"
    chamado_suporte |o--o{ registro_ponto : "origina (ponto manual)"

    usuario {
        INT id PK
        VARCHAR nome
        VARCHAR email UK
        VARCHAR senha_hash "hash do werkzeug, nunca a senha pura"
        ENUM tipo "voluntario | admin"
        VARCHAR chip_rfid UK "número do crachá (pode ser vazio)"
        DATETIME criado_em
    }

    registro_ponto {
        INT id PK
        INT usuario_id FK
        ENUM tipo "entrada | saida"
        DATETIME data_hora
        ENUM origem "automatico (QR Code) | rfid | manual"
        INT chamado_id FK "só quando o suporte registrou"
    }

    chamado_suporte {
        INT id PK
        INT usuario_id FK
        VARCHAR motivo
        ENUM status "aberto | resolvido"
        DATETIME criado_em
        DATETIME resolvido_em
        INT resolvido_por FK
        VARCHAR resolucao
    }
```

## Como as tabelas se ligam

- **usuario → registro_ponto:** cada batida de ponto pertence a um usuário. Se o usuário for
  apagado, os registros dele também são (`ON DELETE CASCADE`).
- **usuario → chamado_suporte:** a voluntária que abriu o chamado e o administrador que o
  resolveu são os dois da tabela `usuario`.
- **chamado_suporte → registro_ponto:** quando o suporte registra o ponto pela voluntária, o
  registro guarda o número do chamado e fica com `origem = 'manual'`.
- **chip_rfid:** liga o crachá físico à pessoa. É assim que o servidor descobre de quem é a
  tag lida pela ESP32.

## Modelo da apresentação (2025)

O modelo lógico abaixo foi gerado com o *Reverse Engineer* do MySQL Workbench, na versão
apresentada na disciplina. Ele tinha só as tabelas `usuario` e `registro_ponto`.
A coluna `metodo_registro` dessa versão virou `origem` no modelo atual, e a tabela
`chamado_suporte` foi criada depois, junto com o botão de chamar o suporte.

![Modelo lógico do banco no MySQL Workbench](imagens/modelo-logico-workbench.jpg)

Registros gravados no banco durante os testes, vindos do leitor RFID e do QR Code:

![Registros de ponto com RFID e QR Code](imagens/registros-rfid-e-qrcode.jpg)

Teste de integração: à esquerda, a ESP32 no Thonny lendo a tag e publicando no MQTT; à
direita, o Flask recebendo a mensagem e registrando a entrada e a saída:

![Teste da ESP32 com o Flask](imagens/teste-esp32-e-flask.jpg)
