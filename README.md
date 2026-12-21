# Projeto Semente Cajuru

Sistema de registro de ponto para o programa de voluntariado do **Hospital Universitário Cajuru**,
em Curitiba. O voluntário registra a entrada e a saída aproximando o crachá de um leitor RFID
ou lendo um QR Code com o celular, e a coordenação acompanha tudo pelo site.

**[Abrir a demonstração online](https://deborah-lizardo.github.io/semente-cajuru/)**

> **1º lugar na Galeria de Projetos de Ciência da Computação da PUCPR (2025/2)**

| Página inicial | Registro de ponto com QR Code | Chamados de suporte (admin) |
|---|---|---|
| ![Página inicial](documentacao/imagens/demo-inicio.png) | ![Tela de ponto com QR Code](documentacao/imagens/demo-ponto.png) | ![Tela de chamados do administrador](documentacao/imagens/demo-chamados.png) |

---

## O problema

O programa de voluntariado do hospital tem **mais de 400 voluntários ativos**, e o controle
de presença era todo manual:

- os voluntários assinavam listas de papel e preenchiam planilhas, com erros e letra ilegível;
- a equipe precisava digitar tudo de novo, o que atrasava os dados e sobrecarregava a coordenação;
- os crachás já existiam, mas não registravam a presença sozinhos;
- sem informação em tempo real, era difícil acompanhar a frequência de cada voluntário.

## A proposta

Grande parte dos voluntários **não é da área de tecnologia**: são pessoas de várias idades e,
em grande parte, leigas no assunto. Por isso o sistema foi pensado para ser **intuitivo,
bonito e fácil de entender**: pouca coisa por tela, textos curtos e botões claros.
As decisões foram discutidas em **reuniões com os stakeholders** do programa de voluntariado.

## Como funciona

```mermaid
flowchart LR
    A[Crachá RFID] --> B[ESP32 + leitor RC522]
    B -- MQTT --> C[Servidor Flask]
    Q[QR Code no celular] --> C
    C --> D[(MySQL)]
    D --> E[Site: voluntário e coordenação]
```

1. O voluntário aproxima o crachá do leitor RFID, ligado a uma placa **ESP32**.
2. A placa envia o número do crachá pelo Wi-Fi, usando o protocolo **MQTT**.
3. O servidor **Flask** descobre no banco de quem é o crachá e grava a entrada ou a saída.
4. O voluntário vê o próprio histórico, e a coordenação acompanha todos pelo painel.

**Se o crachá ou o leitor falhar**, o voluntário lê um **QR Code** com o celular (o link vale
por 5 minutos). E se o QR Code também não funcionar, um botão **chama o suporte**: o
administrador confirma com a pessoa e registra o ponto por ela.

## Funcionalidades

**Voluntário**
- Registro de ponto por QR Code, com alternância automática entre entrada e saída
- Histórico de registros, com a origem de cada um (QR Code, crachá ou suporte)
- Botão "Chamar suporte" com o motivo do problema, acompanhando o chamado na tela
- Painel, avisos e perfil

**Administrador**
- Tela de chamados, com o número de chamados abertos no menu
- Registro de ponto pelo voluntário, com sugestão de entrada ou saída
- Histórico de todos os voluntários
- Gestão de voluntários, atividades e do Portal da Transparência

**Público**
- Página inicial, Portal da Transparência com gráficos e formulário de cadastro

## Tecnologias

| Parte | Tecnologias |
|---|---|
| Site e back-end | Python, Flask (Blueprints), Jinja2, HTML, CSS, JavaScript |
| Serviço de apoio | Node.js, Express |
| Banco de dados | MySQL |
| Hardware | ESP32, leitor RFID RC522, MicroPython (Thonny) |
| Comunicação | MQTT (paho-mqtt no servidor, umqtt na placa) |
| Outros | qrcode, python-dotenv, werkzeug (hash de senhas) |
| Organização | Trello, Notion, MySQL Workbench |

## Estrutura do projeto

```
app.py              Inicia o site Flask
config.py           Lê as configurações do arquivo .env
db.py               Conexão com o MySQL
mqtt_rfid.py        Recebe as leituras de crachá enviadas pela ESP32
routes/             Rotas do site, separadas por área (Blueprints)
templates/          Páginas HTML (Jinja2)
static/             CSS, imagens e JavaScript
database/           Criação do banco, dados de teste e usuário do sistema
node_backend/       Serviço Node.js de registro e histórico
hardware/esp32/     Código da placa ESP32
demo/               Gera a demonstração estática (pasta docs/)
docs/               Demonstração publicada no GitHub Pages
documentacao/       Apresentação do projeto e modelo do banco
```

## Como rodar no computador

Precisa de **Python 3.10+**, **MySQL 8** e, para o serviço de apoio, **Node.js 18+**.

```bash
# 1. Instalar as dependências
python -m venv .venv
.venv\Scripts\activate          # no Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

# 2. Criar o banco, os dados de teste e o usuário do sistema
mysql -u root -p < database/schema.sql
mysql -u root -p < database/seed.sql
mysql -u root -p < database/usuario_app.sql   # troque a senha dentro do arquivo antes

# 3. Configurar
copy .env.example .env          # no Linux/Mac: cp .env.example .env
# abra o .env e preencha SECRET_KEY e DB_PASSWORD

# 4. Rodar o site
python app.py
```

O site abre em `http://localhost:5000`. Usuários de teste (senha `123456`):

| Perfil | E-mail |
|---|---|
| Administradora | `ada.lovelace@exemplo.com` |
| Voluntária | `grace.hopper@exemplo.com` |

Para ler o QR Code com o celular, coloque o IP do computador em `BASE_URL` no `.env`
(por exemplo `http://192.168.0.10:5000`) e use a mesma rede Wi-Fi.

**Serviço Node.js (opcional):**

```bash
cd node_backend
npm install
npm start
```

**Leitor de crachá (opcional):** preencha `MQTT_BROKER` no `.env` com o endereço de um broker
MQTT (por exemplo o Mosquitto) e siga as instruções no começo de
[`hardware/esp32/main.py`](hardware/esp32/main.py).

## Sobre a demonstração online

A [demonstração](https://deborah-lizardo.github.io/semente-cajuru/) usa as mesmas páginas e o
mesmo visual do sistema, mas roda só no navegador: os dados são fictícios e ficam salvos apenas
no seu navegador. O QR Code é gerado na página, e o botão "Simular leitura do QR Code" faz o papel
do celular. O leitor RFID depende do aparelho físico, então não aparece na demo.

## Hardware

O código original da ESP32 se perdeu depois da disciplina. O arquivo
[`hardware/esp32/main.py`](hardware/esp32/main.py) foi **reconstruído** a partir dos registros
da apresentação, seguindo o mesmo funcionamento: conexão Wi-Fi, conexão ao broker MQTT, leitura
da tag e publicação no tópico `hospital/rfid/leitura`. Os prints do teste original estão em
[`documentacao/`](documentacao/modelo-banco.md).

## Documentação

- [Apresentação do projeto (PDF)](documentacao/apresentacao-mvp.pdf): requisitos, arquitetura e telas
- [Modelo do banco de dados](documentacao/modelo-banco.md)

## Contexto acadêmico

Projeto da disciplina **Experiência Criativa: Criando Soluções Computacionais**, do 3º período de
Ciência da Computação da **PUCPR** (2025/2), com o professor Andrey Cabral Meira, em parceria
com o Hospital Universitário Cajuru como atividade extensionista.

## Autoras

- **Deborah Santos Lizardo**: back-end, registro de ponto por QR Code e ajustes de front-end em
  todas as páginas
- **Ana Júlia Caetano Bento**: hardware (ESP32 e RFID), montagem e testes, e parte do front-end
