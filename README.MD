# Sistema de Levantamento de Terreno

## Instalar as bibliotecas (uma vez)

    pip install flask mysql-connector-python --user

## Rodar

1. Ligue o **WAMP** (ícone verde). O sistema usa o MySQL 8 do WAMP em `localhost:3306`, usuário `root` sem senha
   — o mesmo servidor que você abre no **MySQL Workbench**.
   Se o seu root tiver senha, rode antes no PowerShell: `$env:DB_SENHA = "suaSenha"`
2. Na pasta do projeto:

       python BACK/CODE_PY/app.py

3. Abra http://127.0.0.1:8000 (a porta 5000 é usada por um serviço do Windows; para trocar: `$env:PORTA = "8080"`).

O banco `sistema_terreno` e as tabelas são criados sozinhos ao iniciar.
O script está em `DB/schema.sql` caso queira rodar/ver no Workbench.

## Estrutura

- `BACK/CODE_PY/app.py` — servidor Flask: páginas e API dos terrenos
- `BACK/CODE_PY/login.py` — login, cadastro e logout
- `DB/API/apiPonte.py` — conexão com o MySQL
- `DB/schema.sql` — tabelas `usuarios` e `terrenos`
- `TPL/` — HTML, CSS e JS das telas

## API dos terrenos (precisa estar logado)

| Método | Rota | O que faz |
|---|---|---|
| GET | `/api/terrenos` | lista os terrenos do usuário |
| GET | `/api/terrenos/<id>` | um terreno, com `verticesConstrucao` (trajeto da área a marcar, em metros) |
| POST | `/api/terrenos` | salva um cálculo |
| DELETE | `/api/terrenos/<id>` | exclui |

## Robô EV3

O código do robô está na pasta `ROBO/` — veja `ROBO/LEIA-ME.md`.
No Histórico, o botão **Baixar p/ robô** gera o `trajeto.json` que o robô usa.
