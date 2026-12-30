---
name: ideias-validadas
description: Acha ideias de vídeo para o YouTube a partir do que já funcionou de verdade. Mede quais vídeos passaram do normal do próprio canal, separa o tema da estrutura, cruza temas do nicho com estruturas de fora dele e confere se o título já existe. Use quando a pessoa pedir ideia de vídeo, título, pauta, "o que eu gravo", "sobre o que eu posto", pesquisa de concorrente, vídeo fora da curva (outlier) ou grade de conteúdo. Funciona com nomes de canais, prints ou lista colada.
---

# Ideias validadas

Tema é a massa: vem de dentro do nicho. Estrutura é a forma: vem de fora dele. Quem copia os dois
entra na fila atrás do vídeo original. Quem troca um dos dois faz outro vídeo.

## Antes de começar

Pergunte só o que faltar, tudo de uma vez: qual é o nicho, para quem é o canal, e se a pessoa já tem
canais em mente. Se ela não souber canais, sugira de 5 a 8 do nicho e de 3 a 5 de fora, e diga que é
sugestão sua, para ela conferir se existem.

## Dois jeitos de trabalhar

- **Com os scripts** (Claude Code, com Python e yt-dlp). Se faltar o yt-dlp, explique e peça licença
  antes de instalar.
- **Só na conversa** (site ou celular). Peça prints da aba Vídeos dos canais, com título e
  visualizações visíveis, na ordem "Mais recentes", uns 15 vídeos por canal (menos de 9 não dá nota).
  Copie o número inteiro, com "mil" ou "mi". Transcreva em tabela, mostre a tabela para a
  pessoa conferir, e só então calcule. Se o código estiver ligado, grave um CSV `canal,titulo,views`
  e rode o mesmo script. Nunca complete um número que não dá para ler no print.

## Passo 1: a massa (temas de dentro do nicho)

```bash
python scripts/fora_da_curva.py @canal1 @canal2 @canal3
```

A nota é visualizações dividido pela mediana dos vizinhos. 3x ou mais é fora da curva.

**Pare e confira antes de seguir.** Abra um dos primeiros da lista e compare as visualizações com a
página. Um número errado aqui estraga tudo, e a lista errada parece tão boa quanto a certa.

De cada vídeo que passou, anote só o TEMA, em até 6 palavras, sem a frase do título. Junte os iguais.
Vale mais o tema que passou em dois ou mais canais. Canal com normal abaixo de umas 500 visualizações
dá nota alta com pouca gente: avise.

## Passo 2: a forma (estruturas de fora do nicho)

Escolha nichos diferentes que falam com a pessoa do mesmo jeito: se o canal ensina, procure outros que
ensinam; se conta história, outros que contam. Rode o mesmo script neles.

De cada vídeo que passou, anote só a ESTRUTURA, com o assunto trocado por colchetes:
"Assim que [momento], [verbo] essas [N] coisas". Não é a frase: é o que ela faz com a cabeça de quem lê.

Depois procure a mesma estrutura em outros canais e veja a nota de cada um. Uma estrutura que só
funcionou uma vez pode ter sido o canal, e não a frase. Mostre também onde ela falhou.

## Passo 3: cruzar

Faça 10 títulos: um tema do passo 1 em uma estrutura do passo 2. Para cada um:

- o vídeo que ele promete precisa existir. Diga em uma frase o que a pessoa vai ensinar ali;
- se a frase ficou forçada no tema, jogue fora. Encaixe ruim é sinal de cruzamento ruim;
- até 60 letras, em português do jeito que se fala;
- não prometa ganho, cura nem resultado garantido.

Então confira os melhores:

```bash
python scripts/ja_existe.py "título 1" "título 2" "título 3"
```

Sem script, peça para a pessoa pesquisar o título no YouTube e mandar o print.

## O que entregar

Uma tabela, do melhor para o pior: título, tema (de qual vídeo, com a nota), estrutura (de qual vídeo,
com a nota), o que o vídeo entrega, e se já existe. Diga qual você gravaria primeiro e por quê.

Termine com o que NÃO dá para saber: a nota mostra que o vídeo passou do normal, não por que passou.
Ideia validada melhora a aposta. Não garante visualização.

## Regras

- Tema e estrutura são livres. Roteiro, imagem, thumb e jeito de falar dos outros, não: nunca copie.
- Número sempre com a origem. Se não mediu, escreva "não medi".
- Só página pública, sem login, poucos canais por vez.
