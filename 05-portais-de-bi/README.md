# Portais de BI: Power BI migrado para Metabase e data warehouse próprio

> Sistema interno de uma empresa de renovação de pneus. As telas abaixo foram
> recriadas para o portfólio, com dados fictícios: não são prints do sistema original.

## A dor

As análises de pricing, vendas, crédito e custos ficavam no **Power BI**, com
**custo de licença por usuário**. Os relatórios dependiam de arquivos `.pbix`
mantidos por poucas pessoas, e algumas consultas ficavam "congeladas" no tempo,
sem histórico da evolução da carteira.

## A solução

Uma plataforma de BI própria, migrada **com ajuda de IA**:

- **Data warehouse em PostgreSQL**, alimentado por um **ETL em Python** que lê o
  banco do ERP **só para leitura**. Os painéis nunca consultam o ERP.
- **Metabase** para quem quer montar a própria pergunta.
- **Quatro painéis próprios por área**, mais um simulador de precificação:
  - **Comercial:** rankings por gerente, supervisor e vendedor, clientes por RFM,
    cross-sell, regiões, propostas e bloqueios.
  - **Financeiro:** contas a receber, faixas de atraso e lista de cobrança com
    mensagem pronta de WhatsApp e e-mail.
  - **Pricing:** faturamento, margem e previsão de fechamento do mês.
  - **Custos:** gasto por conta, fornecedor e filial contra o orçamento.
- **Migração com IA:** os arquivos `.pbix` foram inventariados com IA. As medidas
  DAX e os passos de Power Query viraram views SQL, e cada relatório foi conferido
  lado a lado com o original.
- **Permissão por usuário no servidor:** cada gerente vê só a própria equipe, e
  dados pessoais de clientes ficam fora da camada de consumo.
- **Atualização automática:** vendas com no máximo 20 minutos de atraso e uma foto
  diária das contas a receber, para ver a evolução da carteira.

## Como é a tela

![Portal comercial: indicadores do mês, ranking por vendedor, faturamento contra a meta e clientes por RFM](telas/portal-comercial.png)

*Tela recriada com dados fictícios: o portal comercial de um gerente, com ranking, previsão de fechamento e oportunidades por RFM.*

## Resultado

- **Mais de 90% das licenças de Power BI cortadas.**
- **Licença da plataforma: R$ 0.** PostgreSQL, Metabase, Docker e Python são
  livres para uso comercial.
- **Divergência zero** contra o Power BI original em cada relatório migrado. Essa
  foi a regra de aceite.
- **Restauração do backup testada** de verdade, com contagens e valores conferidos.

## Tecnologias

- **PostgreSQL 16** (data warehouse) e **Metabase**, em **Docker**, numa VM
  **Linux**.
- **Python** para o ETL e **FastAPI + Uvicorn** para os painéis próprios.
- **SQL**: views de consumo, controle de acesso por linha e percentil acumulado
  no RFM.
- **cron** para os agendamentos e **pg_dump** para os backups.
- **IA (assistente de código)** na leitura dos `.pbix` e na tradução de DAX para
  SQL.

## Meu papel

Fiz o projeto **sozinho, da migração do Power BI com IA até os painéis de cada
setor**:

- **Arquitetura** do data warehouse e do ETL.
- **Migração dos relatórios com IA**, com a tradução de DAX para SQL.
- **Validação número a número** contra o Power BI original.
- **Desenvolvimento** dos painéis Comercial, Financeiro, Pricing e Custos.
- **Implantação.**
