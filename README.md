# Norte & Grão | Loja virtual de cafés especiais

Projeto acadêmico de uma loja virtual em Python, com interface Flet e armazenamento relacional em SQLite. A marca, os produtos e as ilustrações são fictícios, criados para esta demonstração. A interface utiliza tons de verde, areia e branco, sem emojis.

## Recursos

- Catálogo inicial com oito produtos, pesquisa por nome ou descrição, filtros por categoria, ordenação por preço e detalhes.
- Carrinho com controle de quantidade, remoção, validação de estoque, subtotal, frete e total.
- Checkout com nome, contato, endereço e escolha de pagamento demonstrativo.
- Pedidos persistentes com itens, preços históricos, data, status e acompanhamento.
- Gestão de produtos: cadastro, consulta, edição, desativação e reativação (exclusão lógica para preservar o histórico).
- Painel com indicadores de pedidos, valores registrados, pedidos a preparar e produtos com estoque baixo.
- Fluxo de pedidos: Recebido > Em preparo > Enviado > Entregue. Cancelamento permitido antes do envio, com devolução automática do estoque.
- SQLite inicializado automaticamente, com chaves estrangeiras, restrições e transações. Preços armazenados em centavos inteiros.

## Requisitos e instalação

Python 3.10 ou superior (recomendado: Python 3.12 ou 3.13, 64 bits). Flet 1.1.4 é a versão estável selecionada, publicada em 26/11/2026; as APIs seguem a documentação da linha 1.x. O extra `all` instala os componentes do Flet necessários para execução local. SQLite é fornecido pela biblioteca padrão do Python.

No Windows, abra o PowerShell dentro da pasta que contém `main.py`:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Para abrir no navegador local:

```powershell
.\.venv\Scripts\python.exe main.py --web
```

Em Linux/macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

Na primeira execução, a aplicação cria `data/loja.sqlite3` e cadastra o catálogo inicial uma única vez. Não é necessário executar SQL manualmente. Feche o aplicativo antes de copiar ou remover o arquivo de banco. Removê-lo reinicia a demonstração e apaga todos os dados existentes.

## Arquitetura

```text
norte_grao/
├── main.py              # entrada, navegação e sessão
├── config.py            # configurações e constantes
├── requirements.txt     # dependências fixadas
├── components/          # controles reutilizáveis e identidade visual
│   ├── theme.py
│   ├── product_card.py
│   └── order_card.py
├── modules/             # telas e fluxos da interface
│   ├── store.py
│   ├── cart.py
│   ├── orders.py
│   └── admin.py
├── services/            # regras de negócio, independentes do Flet
│   ├── catalog.py
│   ├── cart.py
│   └── orders.py
├── db/                  # acesso, esquema e dados iniciais
│   ├── database.py
│   ├── schema.sql
│   └── seed.py
├── models/              # estruturas de domínio
│   └── product.py
├── utils/               # tratamento e formatação de valores
│   └── formatting.py
├── assets/products/     # oito ilustrações locais em PNG
├── data/                # banco gerado em execução
└── tests/test_shop.py    # testes automatizados
```

Fluxo de dependência: interface (modules/components) -> serviços -> banco/modelos. A entrada `main.py` conecta as camadas. Cada operação de escrita possui uma conexão e transação próprias. A compra valida estoque e valores novamente antes de persistir; se falhar, nada é confirmado. O carrinho é mantido em memória da sessão e não persiste após fechar o aplicativo; catálogo e pedidos persistem no SQLite.

### Modelo de dados

- `products`: PK id, nome, categoria, descrição, preço em centavos, estoque, imagem e ativo.
- `orders`: PK id, cliente, contato, endereço, pagamento, valores, situação e data.
- `order_items`: PK id, FK order_id, FK product_id, nome e preço unitário históricos, quantidade.
- `metadata`: controle de inicialização dos registros de exemplo.

Relacionamentos: `orders` 1:N `order_items`; `products` 1:N `order_items`. O histórico não muda quando o preço ou nome do produto é editado.

## Testes

```bash
python -m unittest discover -v
```

Os testes usam bancos temporários e não alteram o banco real. A suíte cobre inicialização, persistência, pesquisa, edição, ativação, estoque, frete, checkout, rollback, alteração de preço, cancelamento, fluxo de entrega e valores monetários.

**Validação realizada:** 12 testes automatizados aprovados com Python 3.13.5, além de compilação sintática dos arquivos Python. A interface foi escrita com as APIs documentadas do Flet 1.x, mas não foi executada visualmente no ambiente de preparação, pois a instalação da dependência estava bloqueada por falta de rede. Execute o roteiro de verificação abaixo no seu computador antes de entregar.

### Roteiro de apresentação e verificação visual

1. Abra a loja e confira as imagens do catálogo; pesquise por Aurora, filtre Cafés e ordene por preço.
2. Abra os detalhes de um produto, adicione ao carrinho, aumente/diminua a quantidade e confira o total.
3. Finalize uma compra com dados fictícios, escolha Pix e confirme. Confira o pedido no histórico.
4. Abra Gestão e confira a diminuição do estoque. Cadastre um produto, edite-o, desative-o e reative-o.
5. Em Gerenciar pedidos, altere o status do pedido e cancele antes do envio; confira a reposição de estoque.
6. Feche e abra novamente: produtos e pedidos permanecem gravados. O carrinho inicia vazio.

## Escopo e limites

Aplicação acadêmica local, não é uma plataforma de comércio pronta para produção. O modo de gestão é acessível pela navegação e não possui login; todos os pedidos do banco local são visíveis. Pagamentos são simulados, frete é uma regra fictícia (R$ 15,00; grátis a partir de R$ 150,00), sem integração logística. Use apenas dados de teste. O modo web é destinado a localhost; não exponha publicamente sem autenticação, autorização, proteção de dados e configuração de produção. Novos produtos usam um cartão padrão sem imagem personalizada.

## Publicação no GitHub

Crie um repositório **público** vazio em https://github.com/new, por exemplo `norte-grao-flet`. Não adicione README ao criar, pois este projeto já contém um. No terminal dentro do projeto, execute:

```bash
 git init
 git add .
 git commit -m "Implementa loja virtual Norte e Grao com Flet e SQLite"
 git branch -M main
 git remote add origin https://github.com/SEU-USUARIO/norte-grao-flet.git
 git push -u origin main
```

Substitua `SEU-USUARIO` pelo seu usuário real. O `.gitignore` exclui o banco local, cache e ambiente virtual. Copie o link do repositório público e entregue na atividade. Revise o código, personalize o projeto e esteja preparado para explicar as decisões de arquitetura e as regras de negócio.

## Referências consultadas

- Flet. Installation. https://flet.dev/docs/getting-started/installation/
- Flet. Creating a new Flet app. https://flet.dev/docs/getting-started/create-flet-app/
- Flet. Migrating from Flet 0.28 to 1.0. https://flet.dev/docs/updates/migrate-to-1-0/
- Flet. Controls. https://flet.dev/docs/controls/
- Flet. Button. https://flet.dev/docs/controls/button/
- Flet. Dropdown. https://flet.dev/docs/controls/dropdown/
- Flet. Assets. https://flet.dev/docs/cookbook/assets/
- Python Software Foundation. sqlite3. https://docs.python.org/3.13/library/sqlite3.html
- PyPI. Flet 1.1.4. https://pypi.org/project/flet/1.1.4/

Consulta: 01/12/2026.
