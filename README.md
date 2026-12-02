## Conteúdo da entrega


O codigo que foi executado no Neander esta na pasta entrega com os arquivos programa1.mem e programa2.mem, foram os dois arquivos que foram gerados com a execução do programa mostrado no video do youtube que esta no arquivo link_do_video.txt com as intruções para acessar o video do youtube

Alem disso dentro da pasta entrega tem os arquivos programa1.asm e programa2.asm que sao os arquivos de codigo fonte que foram utilizados para gerar os arquivos .mem, e tambem o arquivo Relatorio_Neander.pdf que contem o codigo comentado e a explicacao do funcionamento do mesmo.

- `entrega/programa1.mem`: conta quantos dos três valores (endereços 128 a 130) são zero e grava o resultado no endereço 135.
- `entrega/programa2.mem`: divisão inteira de A (128) por B (129), com o quociente no endereço 131.
- `Relatorio_Neander.pdf`: código comentado e explicação.
- `link_do_video.txt`: vídeo de demonstração ([YouTube](https://youtu.be/1iKSD_0HirU)). O áudio está baixo, então ative as legendas.

## Como executar

Com Python 3 e Tkinter instalados, na pasta do projeto:

```bash
python neander.py
```

Use **Abrir** (<kbd>Ctrl</kbd>+<kbd>O</kbd>) para carregar um `.mem` e <kbd>F5</kbd> para executar. Os resultados aparecem na tabela **Dados**.

| Arquivo | Entradas | Resultado |
| --- | --- | --- |
| `programa1.mem` | 128 a 130 = `0`, `7`, `0` | `2` no endereço 135 |
| `programa2.mem` | 128 = `25`, 129 = `4` | `6` no endereço 131 |

## Atalhos

| Tecla | Ação |
| --- | --- |
| <kbd>F5</kbd> | Executar até o `HLT` |
| <kbd>F8</kbd> | Executar uma instrução |
| <kbd>F6</kbd> | Parar |
| <kbd>F9</kbd> | Reiniciar (zera PC e AC, mantém a memória) |
| <kbd>Ctrl</kbd>+<kbd>S</kbd> | Salvar memória em `.mem` |

Para editar a memória, dê duplo clique em uma linha e digite um valor (`32`) ou uma instrução (`LDA 128`).

## Instruções

Memória de 256 endereços de 8 bits. Instruções com `end` ocupam 2 posições.

| Instrução | Código | Operação |
| --- | ---: | --- |
| `NOP` | 0 | Não faz nada |
| `STA end` | 16 | Grava o AC em `end` |
| `LDA end` | 32 | Carrega `end` no AC |
| `ADD end` | 48 | AC = AC + `end` |
| `OR end` | 64 | AC = AC OU `end` |
| `AND end` | 80 | AC = AC E `end` |
| `NOT` | 96 | Inverte os bits do AC |
| `JMP end` | 128 | Salta para `end` |
| `JN end` | 144 | Salta se AC < 0 |
| `JZ end` | 160 | Salta se AC = 0 |
| `HLT` | 240 | Encerra |
