# Liberação de preços e laudos de campanha

> Sistema interno de uma empresa de renovação de pneus. As telas abaixo foram
> recriadas para o portfólio, com dados fictícios: não são prints do sistema original.

## A dor

O ERP **bloqueia** pedidos, coletas de recapagem e notas fiscais quando o desconto
passa da alçada de quem vendeu ou quando o crédito do cliente estoura. **O próprio
ERP já tinha uma tela de liberação**, mas ela não atendia ao que a operação
precisava, e **o fornecedor do ERP ia demorar** para entregar as melhorias. O
processo tinha três problemas:

- **Decisão sem contexto:** quem liberava não via, na mesma tela, o motivo do
  bloqueio, o desconto aplicado, a alçada e a comissão envolvida.
- **Lentidão:** cada liberação levava cerca de **30 segundos**.
- **Robô frágil nos laudos:** os laudos de desconto das campanhas de vendas eram
  gerados por um **robô de RPA** que automatizava uma tela do ERP. Ele **falhava em
  cerca de 20% das execuções** e gravava todo laudo com o mesmo usuário, o que
  apagava quem de fato tinha feito o quê. A retaguarda precisava acompanhar e
  refazer o que o robô deixava pela metade.

## A solução

Em vez de esperar o fornecedor, fiz uma **versão própria da liberação**, já com as
melhorias, gravando direto no banco do ERP.

**Tela de liberação**

- **Fila por cliente:** pedidos, coletas e notas bloqueados, cada um com motivo,
  desconto, condição de pagamento e comissão total à vista.
- **Alçadas:** vendedor, supervisor, gerente e setor de preços.
- **Etapas comercial e financeira independentes:** liberar uma não libera a outra.
- **Justificativa obrigatória** em toda liberação.
- **Liberação em lote**, por coleta completa ou por todos os pedidos de um cliente.
  Cada documento é avaliado pela própria situação, então um item que não cabe na
  regra não derruba o resto.
- **Aviso de "análise em andamento"** quando outra pessoa já está olhando o mesmo
  documento.
- **Proteção contra liberação simultânea:** a gravação confere se o bloqueio ainda
  é o mesmo que foi lido.

**Aba de laudos de campanha**, que substituiu o robô

- O laudo é **criado direto no ERP**, numa transação única.
- **"Confira antes de gerar":** uma prévia mostra quantidade, valor, faixa e
  desconto. Qualquer mudança em algum campo invalida a prévia.
- **Régua de desconto como configuração, não como código:** campanha nova não
  exige programar.
- **Acompanhamento** de laudos usados em nota, ainda sem nota e cancelados.

## Como é a tela

![Liberação de preços: fila por cliente, motivo do bloqueio, alçadas, margem e justificativa](telas/liberacao-de-precos.png)

*Tela recriada com dados fictícios: fila por cliente, motivo do bloqueio, desconto contra a alçada, margem e justificativa obrigatória.*

## Resultado

- **Robô de RPA desligado.** Ele falhava em cerca de 20% das execuções.
- **Liberação de 30 s para menos de 1 s.** A demora vinha de uma gravação de
  auditoria externa feita a cada operação, e foi resolvida na integração com o
  banco.
- **2 pessoas da retaguarda liberadas** com a aba de laudos de campanha.
- **Cada laudo registra quem de fato o criou.**
- **Cerca de 970 casos de teste automatizados**, além de uma versão simulada da
  tela para revisar a interface sem acesso ao ERP.

## Tecnologias

- **Python + FastAPI + Uvicorn**, rodando como serviço do Windows.
- **Firebird** (banco do ERP), em transações com controle de concorrência.
- **Configuração de campanhas em JSON**, com histórico de alterações só de
  acréscimo.
- **HTML e JavaScript puros.**
- **Testes automatizados em Python.**

## Meu papel

O ERP já tinha a liberação, mas precisávamos de melhorias, e o fornecedor ia
demorar. **Fiz sozinho uma versão própria, com as melhorias:**

- **Levantamento** das regras de bloqueio e de alçada com o comercial, o
  financeiro e o setor de preços.
- **Desenho da solução** e do substituto do robô de RPA.
- **Desenvolvimento** e **diagnóstico da lentidão**.
- **Testes e implantação** em produção.
