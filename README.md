# Ideias validadas

Uma skill para o Claude achar ideias de vídeo a partir do que já passou do normal em canais de verdade. Em português, grátis.

Ela mede quais vídeos fizeram 3 vezes ou mais o normal do próprio canal, separa o tema da estrutura do título, cruza temas do seu nicho com estruturas de fora dele e confere se o título já existe.

## Escolha o seu caminho

| Você usa | O que fazer |
|---|---|
| Claude no site ou no app | [instalar a skill com o zip](#no-site-ou-no-app) e mandar prints dos canais |
| Claude Code | [copiar a pasta](#no-claude-code), e ele lê os canais sozinho |
| Não quer instalar nada | copiar os textos de [PEDIDOS.md](PEDIDOS.md) |

## No site ou no app

1. Baixe o [ideias-validadas.zip](https://github.com/lumeanimado/ideias-validadas/raw/main/ideias-validadas.zip). Não precisa descompactar.
2. No Claude, abra as Configurações e ligue a execução de código.
3. Vá em Personalizar > Skills, clique em +, escolha enviar uma skill e mande o zip.
4. Escreva: `Quero ideias de vídeo para um canal de [seu nicho]` e mande os prints.

O print é da aba Vídeos de cada canal, na ordem "Mais recentes", com títulos e visualizações visíveis. Uns 15 vídeos por canal. Com menos de 9, não dá para calcular a nota.

## No Claude Code

Abra o [Claude Code](https://claude.com/claude-code) na pasta do seu projeto e cole:

```
Baixe https://github.com/lumeanimado/ideias-validadas e copie a pasta ideias-validadas para .claude/skills/ deste projeto. Leia o SKILL.md. Veja se o meu computador tem Python e yt-dlp. O que faltar, me explique e só instale com a minha permissão. Depois me pergunte qual é o meu nicho.
```

Também dá para rodar os scripts sem o Claude:

```
python ideias-validadas/scripts/fora_da_curva.py @canal1 @canal2
python ideias-validadas/scripts/ja_existe.py "um título" "outro título"
```

## Como a nota funciona

Nota = visualizações do vídeo ÷ mediana dos vizinhos dele no mesmo canal (até 10 antes e 10 depois). De 3x para cima, o vídeo está fora da curva.

Comparar com os vizinhos evita dois enganos: o canal que cresceu e o vídeo antigo, que teve anos para juntar visualizações.

## Antes de confiar na lista

Abra um dos primeiros vídeos e compare o número com a página. A minha primeira lista saiu errada porque o programa lia "953 mil" como 953. Isso está corrigido aqui, mas conferir um número leva dez segundos.

## O que ela não faz

- Não prova por que um vídeo passou do normal, nem garante visualização.
- Não copia roteiro, imagem nem thumb de ninguém. Tema e estrutura são livres, o resto não.
- Só lê páginas públicas, sem login. O YouTube tem regras contra coleta automática: use com poucos canais por vez, ou fique no modo por print.

## Licença

[MIT](LICENSE). Pode usar, mudar e compartilhar. Feito por [Lume Animado](https://www.youtube.com/@lumeanimado), sem ligação com o YouTube nem com a Anthropic, dona do Claude.
