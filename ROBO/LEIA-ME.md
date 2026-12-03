# Robô EV3 — marcar a área construível com caneta

## Do que precisa (uma vez só)

1. **Cartão microSD com o EV3 MicroPython** (o firmware normal da LEGO não roda Python).
   - Baixe a imagem "EV3 MicroPython" no site da LEGO Education (procure por *EV3 MicroPython*).
   - Grave no cartão (4 GB a 32 GB) com o programa **balenaEtcher**.
   - Com o EV3 desligado, coloque o cartão e ligue. O primeiro boot demora alguns minutos.
   - Para voltar ao firmware normal da LEGO é só tirar o cartão.
2. **VS Code com a extensão "LEGO MINDSTORMS EV3 MicroPython"**: já instalada neste computador.
3. **Montagem do robô**
   - Motor das rodas: esquerdo na porta **B**, direito na porta **C**.
   - Caneta presa **no meio entre as duas rodas** (no eixo). Assim ela não sai do lugar quando o robô gira.
   - Opcional: motor médio na porta **A** para subir/descer a caneta. Sem ele, o robô para e pede
     na tela para você abaixar/levantar a caneta à mão (apertando o botão do meio).

## Primeiro: testar as portas

1. Abra a pasta **ROBO** no VS Code e conecte no EV3 (passos 3 a 5 abaixo).
2. Aperte **Ctrl+Shift+D**, escolha **Testar portas** no menu de cima e aperte **F5**.
3. O EV3 mostra o que está ligado em cada porta e gira um motor de cada vez, dizendo
   o que ele deveria ser (roda esquerda, direita, caneta). Vá apertando o botão do meio.
4. No fim ele anda 10 cm para frente e gira 90° para a esquerda.
   - Ligou em outra porta? Mude `PORTA_MOTOR_...` no **config.py**.
   - Andou para trás? `MOTORES_INVERTIDOS = True` no **config.py**.
   - Girou para a direita? Troque as portas das rodas no **config.py**.
5. Volte para **Download and Run** no menu para rodar o programa de verdade.

## Passo a passo para marcar a área

1. No sistema, vá em **Histórico** e clique em **Baixar p/ robô** no terreno desejado.
2. Salve o arquivo `trajeto.json` **dentro desta pasta ROBO**, substituindo o que está aqui
   (o que veio é um exemplo de terreno em L, já dá para testar com ele).
3. No VS Code: **Arquivo > Abrir Pasta** e escolha a pasta **ROBO** (só ela, não o projeto todo).
4. Ligue o EV3 com o cabo USB no computador.
5. Na barra lateral do VS Code, em **EV3DEV DEVICE BROWSER**, clique em
   *Click here to connect to a device* e escolha o seu EV3.
6. Aperte **F5**: envia os arquivos e roda o programa.
7. Coloque o robô com o centro (onde está a caneta) em cima do ponto **P1** do terreno,
   **virado na direção do ponto P2**. Aperte o **botão do meio** do EV3.
8. Para parar no meio: segure o **botão da esquerda** (a caneta é levantada).

## Ajustes (no `config.py`)

| Configuração | Para que serve |
|---|---|
| `PORTA_MOTOR_ESQUERDO` / `DIREITO` / `CANETA` | em qual porta está cada motor |
| `MOTORES_INVERTIDOS` | `True` se o robô andar para trás quando deveria ir para frente |
| `DIAMETRO_RODA_MM` | diâmetro da roda. Se o desenho sair **maior ou menor** que o esperado, ajuste aqui |
| `DISTANCIA_ENTRE_RODAS_MM` | distância entre as rodas. Se os **cantos não fecharem** (giro de mais ou de menos), ajuste aqui |
| `TAMANHO_MAXIMO_CM` | tamanho do maior lado do terreno no chão (padrão 60 cm) |
| `DESENHAR_TERRENO` | `True` desenha também o contorno do terreno, além da área construível |
| `ANGULO_CANETA` | quanto o motor da caneta gira para abaixar. Se girar ao contrário, use número negativo |
| `VELOCIDADE_RETA` / `VELOCIDADE_GIRO` | mais devagar = mais preciso |

**Calibrar rápido:** marque uma linha de 50 cm no chão. Se o robô andar 48 cm, multiplique
`DIAMETRO_RODA_MM` por 50/48. Depois peça para ele girar 360°: se passar do ponto, aumente
`DISTANCIA_ENTRE_RODAS_MM`; se faltar, diminua.

## Testar sem o robô

No computador, nesta pasta:

    python teste_trajeto.py

Simula todos os movimentos e confere se o desenho sai igual à área salva no sistema.
