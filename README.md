# Site da Agile Brazil

Este repositório publica o site [agilebrazil.com](https://www.agilebrazil.com) pelo GitHub Pages:
a página inicial e o site de cada edição anterior, guardado como HTML estático.

Enquanto o domínio não aponta para cá, o site fica em
<https://agile-alliance-brazil.github.io/>.

## Como está organizado

```
/
├── index.html               página inicial: logo, aviso da edição 2027 e cards das edições
├── edicoes-anteriores/      a mesma lista de cards, em página própria
├── 2015/ … 2026/            site de cada edição, congelado (uma pasta por ano)
├── assets/                  logo, fontes, CSS e imagens dos cards
├── 404.html                 página de endereço não encontrado
└── .github/workflows/       publicação no Pages
```

Não há build nem gerador: o que está no repositório é o que vai ao ar.
Cada push na `main` publica o site.

## Edições anteriores

A home lista as edições de 2010 a 2026. De 2015 a 2026 o conteúdo veio do servidor de
origem; 2016 estava vazia lá e foi recuperada do Wayback Machine, assim como as edições
de 2010 a 2014 e páginas que faltavam em 2017 e 2018. Edição cujo site não foi possível recuperar
aparece na home sem link, com o selo "Site indisponível". Não há meio-termo: o
card só ganha link quando o site abre com o visual original. Se vierem as páginas
mas não a folha de estilo, elas ficam na pasta da edição e o card segue sem link
até o estilo ser recuperado. Foi o caso de 2010 e 2014, que só ficaram completas
numa segunda execução com um período maior de capturas. Hoje todas as edições têm link.

Cada edição mora em `/<ano>/`, o mesmo endereço que sempre teve em
`agilebrazil.com/<ano>/`. O conteúdo da pasta é o HTML já gerado, copiado do
servidor: os caminhos `/<ano>/...` estão embutidos nas páginas. Ele só é alterado para
corrigir link quebrado ou para funcionar no Pages, sempre em commit próprio que diz o
que mudou.

O site publicado tem de caber em 1 GB. Por isso as imagens muito grandes de 2012 e de
2023 a 2026 (fotos de câmera com até 17 MB cada) foram reduzidas para 1920 px no lado
maior, com JPEG em qualidade 82; os originais continuam no histórico do git. Depois de
acrescentar uma edição, veja o que seria reduzido com
`python3 .github/scripts/reduz_imagens.py <ano>` e aplique com `--aplicar`.

Links para outros sites abrem sempre em nova aba. Depois de acrescentar uma edição, rode
`python3 .github/scripts/links_externos.py <ano>`, que põe o `target="_blank"` onde
faltar. Na recuperação pelo Wayback Machine isso já é feito pelo workflow.

Toda página de edição mostra, no canto inferior esquerdo, um cartão com o logo, o ano e
o link "Ver todas as edições", que leva de volta ao site principal. O cartão é desenhado
por `assets/js/cartao-edicoes.js`: para mudar texto, cor ou posição, edite só esse
arquivo. Cada página o carrega com uma linha, posta por
`python3 .github/scripts/cartao_edicoes.py <ano>`; rode depois de acrescentar uma edição
(o workflow do Wayback já faz isso).

Para acrescentar uma edição:

1. Copie o site gerado para a pasta `/<ano>/`, sem o `.htaccess`: o Pages não lê esse
   arquivo. Rotas e redirecionamentos que dependiam dele precisam virar páginas `.html`.
2. Acrescente o card no começo da lista em `index.html` **e** em
   `edicoes-anteriores/index.html` (a lista se repete nos dois arquivos), com uma
   imagem quadrada em `assets/img/edicoes/`. Todos os cards têm o mesmo tamanho:
   três por linha em telas largas e dois no celular.
3. Abra um pull request e confira as páginas no endereço publicado.

## Ao mudar o CSS

O Pages deixa o navegador guardar o CSS por alguns minutos. Sempre que alterar
`assets/css/site.css`, aumente o número em `site.css?v=N` nos três HTMLs
(`index.html`, `edicoes-anteriores/index.html` e `404.html`), para ninguém ver a página
nova com o estilo antigo.

## Ver o site no seu computador

As páginas usam caminhos a partir da raiz (`/assets/...`), então abra por um servidor local:

```
python3 -m http.server 8000
```

e acesse <http://localhost:8000/>.

## Recuperar uma edição pelo Wayback Machine

Algumas edições antigas vieram incompletas do servidor. O workflow **Recuperar edição do
Wayback Machine** busca o que falta nas capturas do Wayback Machine; foi assim que 2016
inteira e partes de 2017 e 2018 voltaram:

1. Em *Actions*, escolha o workflow, clique em *Run workflow* e informe o ano. Para
   vários anos, escreva todos no mesmo campo (`2011 2012 2014`): eles rodam um depois
   do outro.
2. Ele consulta as capturas de `agilebrazil.com/<ano>/`, baixa o conteúdo original da
   mais recente de cada endereço e grava só o que ainda não existe no repositório.
3. Troca os links absolutos para o próprio site por caminhos da raiz
   (`.github/scripts/normalizar_links.py`), para o CSS não ser bloqueado em HTTPS.
   Se o site era em PHP, as páginas viram `.html` e o endereço antigo passa a
   redirecionar (`.github/scripts/ajustar_php.py`), porque o Pages entrega `.php`
   como download. Por fim, os links para outros sites passam a abrir em nova aba
   (`.github/scripts/links_externos.py`) e as páginas ganham o cartão "Ver todas as
   edições" (`.github/scripts/cartao_edicoes.py`).
4. O resultado vai para o branch `wayback/<ano>`, com um resumo do que veio. Nada vai
   para a `main` nem ao ar sem revisão.

O workflow roda um ano de cada vez, porque com execuções ao mesmo tempo o Wayback
Machine passa a responder devagar. Não peça três execuções separadas em seguida: o
GitHub só mantém uma na fila e cancela as outras. Use a lista de anos no mesmo campo.
O download de cada ano para sozinho depois de duas horas e meia e envia o que já
veio (estilo e scripts primeiro, depois as páginas, depois as imagens); o resumo diz
quantos arquivos ficaram faltando. Para continuar, rode de novo o mesmo ano: ele parte
do que já está no branch e só baixa o que falta.

Se as páginas vierem sem a folha de estilo, rode de novo com uma data mais tarde no
campo "até": o padrão só olha capturas até 30/06 do ano seguinte, e às vezes o estilo
só foi capturado anos depois (foi o caso de 2010).

O script fica em `.github/scripts/recuperar_wayback.py` e também roda no computador:
`python3 .github/scripts/recuperar_wayback.py 2016`.

## Imagens dos cards

Ficam em `assets/img/edicoes/`, uma por edição. São ilustrações em traço, em SVG, feitas
para esta página: um marco da cidade (ou do formato, nas edições online) sobre um
degradê de cor. A de 2023 é a exceção: é o traço dos prédios de São Paulo do banner
daquela edição, realçado.

Para manter o conjunto ao acrescentar uma edição: traço claro de 5 px, uma cor de fundo
que ainda não foi usada e um único elemento preenchido (o sol, a lua). O texto do card
fica sobre a base da imagem, então o desenho deve ocupar a metade de cima.

## Fontes

Bricolage Grotesque e Instrument Sans (ambas SIL Open Font License) estão em
`assets/fonts/`, com as licenças ao lado.
