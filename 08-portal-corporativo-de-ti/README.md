# Portal corporativo de TI: sistemas, contratos e documentos num só lugar

> Sistema interno de uma empresa de renovação de pneus. As telas abaixo foram
> recriadas para o portfólio, com dados fictícios: não são prints do sistema original.

## A dor

A TI mantinha cerca de vinte sistemas, além de contratos com fornecedores e de
documentos internos. O conhecimento estava **espalhado** em arquivos soltos e na
cabeça de poucas pessoas:

- não havia um lugar para responder "o que este sistema faz, onde roda e quem usa";
- **vencimentos de contrato** só eram lembrados em cima da hora;
- documentos tinham várias versões sem controle.

## A solução

Um portal único de **governança de TI**:

- **Catálogo de todos os sistemas**, com documentação técnica e executiva:
  objetivo, funcionalidades, arquitetura, integrações, regras de negócio,
  segurança e roadmap. O histórico é salvo a cada edição.
- **Contratos com alerta de vencimento** por faixa (vencido, urgente, atenção, em
  dia), configurável por número de dias, e histórico de renovações.
- **Documentos com versões:** upload, versionamento e download, organizados por
  setor e categoria.
- **Três níveis de acesso:** administrador, editor e leitor.
- **Auditoria:** cada login, criação, edição, exclusão e download fica registrado.
- **Busca global** em sistemas e documentos.
- **Painel executivo** com sistemas ativos, contratos vencendo e documentos.

## Como é a tela

![Portal de TI: painel executivo com contratos por faixa de vencimento e catálogo de sistemas](telas/painel-executivo.png)

*Tela recriada com dados fictícios: contratos com alerta de vencimento e o catálogo de sistemas.*

## Resultado

- **19 sistemas documentados num lugar só**, mais as políticas de segurança, de
  backup e de acesso, e um FAQ para a diretoria.
- **Os contratos com fornecedores ganharam alerta de vencimento**, em vez de serem
  lembrados em cima da hora.

## Tecnologias

- **Python + FastAPI + Uvicorn**
- **SQLite**, separado do banco do ERP, para o portal não pesar no ERP.
- **Login pelo usuário do ERP**, com limite de tentativas e sessão com expiração.
- **HTML e JavaScript puros.**
- **HTTPS.**

## Meu papel

Fiz o projeto **sozinho**:

- **Concepção** do portal.
- **Desenvolvimento.**
- **Redação da documentação** dos sistemas e das políticas de TI.
