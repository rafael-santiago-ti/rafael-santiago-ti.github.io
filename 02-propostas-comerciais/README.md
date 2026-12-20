# Propostas comerciais com aprovação do setor de preços

> Sistema interno de uma empresa de renovação de pneus. As telas abaixo foram
> recriadas para o portfólio, com dados fictícios: não são prints do sistema original.

## A dor

A tabela de preço de cada cliente era montada à mão. Não havia um passo formal de
revisão: um preço digitado errado podia ir direto para o ERP e para o faturamento.
A proposta enviada ao cliente também não tinha um padrão de apresentação.

## A solução

São dois sistemas que trabalham juntos.

**Propostas** (para vendedores, supervisores e gerentes):

- **Montagem da proposta:** clientes (um ou vários de uma vez), itens, preços,
  condições de pagamento e região comercial.
- **Descontos:** em massa ou por item, em **valor redondo**, com **regra de
  arredondamento**.
- **Busca de itens tolerante a grafias diferentes:** o mesmo produto é encontrado
  como "BTLA", "BTL-A" ou "BTL/A".
- **Imagem do produto** e dados técnicos do pneu em cada item.
- **PDF da proposta** com vendedor, gerente, texto de introdução e de conclusão,
  pronto para enviar ao cliente.
- **Reajuste em massa por região** (gerentes) e exportação para Excel.
- **Acesso em quatro níveis** (admin, gerente, supervisor e vendedor), tirado da
  hierarquia de grupos do próprio ERP. Cada um vê só a sua carteira.

**Controle do setor de preços** (o "price"):

- Toda proposta nasce **"em análise"**. Ela **só entra no ERP depois de aprovada**
  pelo setor de preços.
- **Revisão:** preço item a item, região, condições de pagamento e itens da tabela
  ativa.
- **Aprovação numa transação única no ERP:** grava as cinco tabelas envolvidas ou,
  se algo falhar, não grava nada (sem gravação pela metade).

## Como é a tela

![Montagem da proposta: clientes, região, desconto em massa com arredondamento, itens e texto do PDF](telas/montagem-da-proposta.png)

*Tela recriada com dados fictícios: o gerente monta a proposta e envia para o setor de preços.*

## Como é a proposta em PDF

[![Proposta comercial de exemplo em PDF](exemplo/proposta-exemplo.png)](exemplo/proposta-exemplo.pdf)

*Proposta recriada com dados fictícios. [Abrir o PDF de exemplo](exemplo/proposta-exemplo.pdf).*

## Resultado

- **Nenhum preço entra no ERP sem passar pelo setor de preços.** Antes, um preço
  digitado errado podia ir direto para o faturamento.
- **O gerente monta a proposta a partir da tabela da região**, em vez de montar a
  tabela de cada cliente à mão.
- **As propostas saem padronizadas, em PDF**, prontas para enviar ao cliente.

## Tecnologias

- **Python + FastAPI + Uvicorn**
- **Firebird** (banco do ERP), com leitura e escrita em transação. Os gatilhos de
  auditoria do ERP são tratados para não travar operações em massa.
- **ReportLab** para o PDF e **openpyxl** para o Excel.
- **HTML e JavaScript puros**, um arquivo por tela.
- **HTTPS** e login pelo usuário do ERP, com limite de tentativas e sessão com
  expiração.

## Meu papel

Desenvolvi os dois sistemas **com o apoio dos gerentes comerciais**, que ajudaram
a definir as regras de desconto, arredondamento, alçada e apresentação da
proposta. Ficaram comigo:

- **Desenho** do fluxo de aprovação.
- **Desenvolvimento** dos dois sistemas e da integração com o ERP.
- **Testes e implantação.**
