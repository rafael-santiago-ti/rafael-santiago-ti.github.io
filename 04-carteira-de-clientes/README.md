# Carteira de clientes: o vendedor assume o cliente pelo celular

> Sistema interno de uma empresa de renovação de pneus. As telas abaixo foram
> recriadas para o portfólio, com dados fictícios: não são prints do sistema original.

## A dor

São **cerca de 90 mil clientes** no cadastro e **cerca de 200 vendedores**. Para
um vendedor passar a atender um cliente, alguém da retaguarda tinha de fazer o
vínculo no ERP.

A alternativa, dar ao vendedor acesso às telas de cadastro, era arriscada. No
sistema de propostas, o que cada usuário vê depende do nome do grupo no ERP. Um
grupo renomeado por engano poderia abrir para um vendedor a manutenção de
cadastros ou a cópia de carteiras inteiras.

## A solução

Um app de celular **propositalmente mínimo**, com **6 rotas** no total:

- **Login com o usuário do ERP**, liberado **só para vendedores ativos**.
- **Busca do cliente** por nome, nome fantasia ou CNPJ/CPF, inclusive com várias
  palavras.
- **"Atender":** o vendedor **se vincula sozinho** ao cliente, que passa a aparecer
  na carteira dele e no aplicativo de vendas.
- **Carona de canhotos:** cada vendedor vê, só para leitura, os canhotos de entrega
  pendentes dos próprios clientes, do mais urgente para o menos.
- **Tema claro por padrão**, porque o vendedor usa o celular na rua.

As telas de cadastro, preço e cópia de carteira **simplesmente não existem** neste
app. Assim, nenhum erro de configuração consegue expô-las. Qualquer rota nova
exige justificativa escrita.

## Como é a tela

![App do vendedor: busca do cliente com o botão Atender e canhotos pendentes dos próprios clientes](telas/app-do-vendedor.png)

*Telas recriadas com dados fictícios: a busca com o botão "Atender" e a carona de canhotos pendentes.*

## Resultado

- **O vendedor se vincula sozinho ao cliente**, sem depender da retaguarda.
- **Busca de 95 ms para 22 ms**, numa base de cerca de 90 mil clientes. O ganho
  veio de um pool de conexões e de ajuste no frontend; a consulta em si já era
  rápida, então não adiantava mexer em índice.
- **Tela de canhotos de cerca de 1 s para menos de 0,6 s** no pior vendedor.
- Atende **cerca de 200 vendedores**.

## Tecnologias

- **Python + FastAPI + Uvicorn**, como serviço do Windows.
- **Firebird** (banco do ERP), com pool de conexões só para leitura e conexão
  própria para cada escrita.
- **HTML e JavaScript puros, mobile-first**, com busca cancelável e cache
  controlado por ETag para o celular não ficar preso numa versão antiga.
- **Proxy reverso com HTTPS** e cabeçalhos de segurança: HSTS, CSP e
  Permissions-Policy.

## Meu papel

Fiz o projeto **sozinho**:

- **Desenho do escopo mínimo**, incluindo o que o app **não** faz.
- **Desenvolvimento** do backend, da tela e da integração com o ERP.
- **Medição e otimização** de desempenho.
- **Implantação.**
