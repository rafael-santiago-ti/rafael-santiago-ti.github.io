# Estoque de recapados: do caderno de papel para um mapa de blocos e vagas

> Sistema interno de uma empresa de renovação de pneus. As telas abaixo foram
> recriadas para o portfólio, com dados fictícios: não são prints do sistema original. **Situação: em implantação quando saí da empresa.**

## A dor

Os clientes deixam pneus no centro de serviços, e o controle desses pneus ficava
num **caderno de papel** usado pelos **três balconistas**. O caderno não respondia
às duas perguntas que aparecem todo dia:

- "O pneu do fulano já voltou?"
- "Em que bloco ele está?"

Também não servia de **prova** de quem recebeu cada pneu e de quem o retirou.

## A solução

Um sistema de **custódia** dos pneus:

- **Mapa do estoque:** blocos e vagas, com a ocupação e as vagas livres de cada
  bloco, e **alerta de pneu parado** há muito tempo.
- **Entrada:** o pneu é registrado numa vaga, com a **foto do termo assinado**
  pelo cliente guardada junto do registro.
- **Retirada controlada:** quem retirou, quando e o que aconteceu com cada pneu.
- **Login com o mesmo usuário e senha** dos outros sistemas da empresa.

O termo em papel continua valendo e guarda os detalhes técnicos do pneu. O
sistema guarda onde o pneu está, desde quando e o histórico dele, e o número do
termo liga os dois.

## Como é a tela

![Estoque de recapados: mapa de 17 blocos de 10 vagas e detalhe da vaga com a foto do termo](telas/mapa-do-estoque.png)

*Tela recriada com dados fictícios: o mapa de blocos e vagas e o detalhe de uma vaga, com a foto do termo assinado.*

## Resultado

- **Estava em implantação quando saí da empresa**, com o plano de uma semana de uso
  pelos três balconistas antes de deixar o caderno.
- O mapa cobre **17 blocos de 10 vagas** (170 vagas), e **cada pneu tem registro de
  quem recebeu e de quem retirou**, com a foto do termo assinado.

## Tecnologias

- **Python + FastAPI + Uvicorn**
- **SQLite** para o estoque e as fotos dos termos.
- **Login validado no banco do ERP.**
- **HTML e JavaScript puros.**
- **pytest** para os testes automatizados.

## Meu papel

**A ideia veio dos balconistas**, que sentiam no dia a dia os limites do caderno.
**Eu desenvolvi o sistema**:

- **Levantamento** com eles.
- **Desenho da solução**: o que fica no sistema e o que continua no papel.
- **Desenvolvimento e testes.**
- **Condução da implantação.**
