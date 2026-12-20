# Central do Cliente: autoatendimento de boletos e notas fiscais

> Sistema interno de uma empresa de renovação de pneus. As telas abaixo foram
> recriadas para o portfólio, com dados fictícios: não são prints do sistema original.

## A dor

Os clientes, em sua maioria transportadoras e frotistas, precisavam de segunda via
de boleto, da nota fiscal em PDF ou do XML. Para isso **pediam o reenvio à
retaguarda** (faturamento e financeiro) por telefone ou e-mail. Era trabalho
repetitivo para a equipe interna e espera para o cliente, que só conseguia o
documento no horário de atendimento.

## A solução

Um portal de autoatendimento em que o **próprio cliente cria a senha e baixa o que
precisa**, a qualquer hora:

- **Primeiro acesso:** a senha é criada pelo cliente a partir de um e-mail de
  definição. A equipe não conhece nem digita a senha de ninguém.
- **Faturamento:** notas fiscais em **PDF** e em **XML**.
- **Financeiro:** títulos em aberto e **2ª via do boleto**. A tela só foi aberta
  aos clientes depois de o primeiro boleto de produção ser conferido no papel,
  contra o original.
- **Segurança e privacidade:** sessão com expiração, registro de cada acesso e
  aviso de privacidade (LGPD).
- **Serviço administrativo interno**, separado do portal público, para a equipe
  gerenciar os acessos.
- **Escopo decidido com o negócio:** situação de coletas e de pedidos ficou fora
  do portal de propósito. Não aparece como "em breve" para não criar uma promessa
  que não seria cumprida.

## Como é a tela

![Central do Cliente: notas fiscais em PDF e XML e títulos em aberto com segunda via do boleto](telas/central-do-cliente.png)

*Tela recriada com dados fictícios: o cliente vê as notas, baixa PDF e XML e tira a segunda via do boleto.*

## Resultado

- O cliente **baixa boleto, nota e XML sozinho, sem pedir reenvio à retaguarda**.
- Entregue em fases: fundação de identidade e acesso, depois faturamento, depois
  financeiro.
- **Lançamento sem tropeços:** o sistema entrou no ar e funcionou sem falhas desde
  o primeiro dia. Um cliente **elogiou espontaneamente**, dizendo que "ficou muito
  bom".
- **Ainda sem número de impacto:** o portal tinha acabado de entrar no ar quando
  saí da empresa, então não houve tempo de medir quanto caíram os pedidos de
  reenvio à retaguarda.

## Tecnologias

- **Python + FastAPI + Uvicorn**, com dois serviços: o portal público e o
  administrativo interno.
- **SQLite** para identidade, sessão e registro de acesso do portal.
- **Firebird** (banco do ERP), lido para notas, títulos e boletos.
- **HTML e JavaScript puros** no frontend.
- **HTTPS** com certificado automático, atrás de um proxy reverso.
- **pytest** para os testes automatizados.

## Meu papel

Fiz o projeto **sozinho, do levantamento ao lançamento**:

- **Análise da dor** com a retaguarda (faturamento e financeiro), que recebia os
  pedidos de reenvio.
- **Desenho da solução** e da entrega em fases.
- **Desenvolvimento** do backend e da tela.
- **Integração com o ERP**, para notas, XML, títulos e boletos.
- **Testes, implantação e lançamento** para os clientes.
