# Portfólio: sistemas internos, dados e infraestrutura

Sistemas que desenvolvi e implantei numa empresa de renovação de pneus. Eles
cobrem vendas, preços, liberações, atendimento ao cliente, BI e a infraestrutura
que sustenta tudo, sempre integrados ao ERP da empresa, sem substituí-lo.

Cada página segue a mesma ordem: **a dor, a solução, o resultado, as tecnologias
e o meu papel.**

> **Sobre os dados.** Os sistemas abaixo pertencem à empresa. Por isso as páginas
> não têm prints do sistema original, nome da empresa ou de clientes, endereços de
> servidores, senhas ou valores financeiros da empresa. As telas da Central do
> Cliente, da liberação de preços e do BI, e a proposta em PDF, foram recriadas com
> dados fictícios. Os resultados aparecem em percentuais, sem
> valores da empresa. O projeto de canhotos foi refeito do zero, com dados
> fictícios, justamente para poder mostrar o código e as telas.

## Projeto aberto, com código e prints

| Projeto | Em uma linha |
|---|---|
| [Conferência de canhotos com OCR](canhotos/README.md) | Recriação do zero, com dados fictícios, de um sistema que fiz sozinho na empresa. O original acabou com a mensalidade de uma plataforma paga. Foto do canhoto assinado → OCR lê nota, data e recebedor → conferência com alertas e cobrança dos canhotos atrasados. Python, FastAPI, SQLite e Tesseract. |

## Sistemas da empresa

| # | Projeto | Resultado em destaque |
|---|---|---|
| 1 | [Central do Cliente](01-central-do-cliente/README.md) | O cliente cria a senha e baixa boleto, nota e XML sozinho, sem pedir reenvio à retaguarda. Lançamento sem falhas e elogio espontâneo de cliente; entrou no ar pouco antes da minha saída, então ainda sem número de impacto. |
| 2 | [Propostas comerciais e aprovação de preços](02-propostas-comerciais/README.md) | Nenhum preço entra no ERP sem aprovação do setor de preços. Proposta montada a partir da tabela da região, em PDF padronizado. |
| 3 | [Liberação de preços e laudos de campanha](03-liberacao-de-precos/README.md) | Robô de RPA substituído, liberação de 30 s para menos de 1 s e 2 pessoas da retaguarda liberadas. |
| 4 | [Carteira de clientes](04-carteira-de-clientes/README.md) | 200 vendedores se vinculam sozinhos a 90 mil clientes. Busca de 95 ms para 22 ms. |
| 5 | [Portais de BI](05-portais-de-bi/README.md) | Power BI migrado com IA para Metabase e data warehouse: mais de 90% das licenças de Power BI cortadas, plataforma nova com licença a R$ 0, divergência zero. |
| 6 | [Monitor da infraestrutura](06-monitor-de-infraestrutura/README.md) | Banco do ERP, servidores, switches, Wi-Fi e links com alertas. Achou 2 discos acima de 90% no primeiro ciclo. |
| 7 | [Estoque de recapados](07-estoque-de-recapados/README.md) | Caderno de papel trocado por mapa de 17 blocos de 10 vagas, com registro de quem recebeu e de quem retirou cada pneu e foto do termo assinado. Em implantação quando saí da empresa. |
| 8 | [Portal corporativo de TI](08-portal-corporativo-de-ti/README.md) | 19 sistemas documentados num lugar só, com políticas de TI e FAQ para a diretoria. Contratos com alerta de vencimento. |
| 9 | [Migração de e-mail](09-migracao-de-email/README.md) | Plano ia dobrar de preço: cerca de 100 vendedores foram para um serviço de e-mail mais barato e o administrativo ficou na suíte de escritório que a empresa já usava. Custo de e-mail 54% menor. |
| 10 | [Economias em TI](10-economias-em-ti/README.md) | Antivírus com custo anual 73% menor; Windows 11 funcionando em cerca de 85% dos PCs dados como incompatíveis, só os demais trocados; cobranças indevidas de 24 meses estornadas pela operadora; conta mensal dos links das filiais caiu mais da metade; dados de 2000 a 2012 recuperados internamente por cerca de 1% da menor cotação. |

## Outros sistemas

- **Supply:** cotações com vários fornecedores, comparação de preços e geração do
  pedido de compra no ERP.
- **PCP da recapagem:** acompanhamento das coletas por etapa da produção,
  conferência de carregamento e cotas de urgentes.
- **Visitas comerciais:** registro e agenda das visitas da equipe de vendas, com
  painéis para supervisores e gerentes.
- **Impressão em lote:** gera num único PDF os documentos que antes eram impressos
  um a um no ERP.

## Tecnologias que aparecem em vários projetos

- **Python, FastAPI, Flask:** backends.
- **Firebird, PostgreSQL, SQLite:** bancos de dados.
- **HTML, CSS e JavaScript puros:** telas.
- **Metabase, Docker, ETL em Python:** BI.
- **Linux e Windows Server, systemd e serviços do Windows, proxy reverso com
  HTTPS:** infraestrutura.
- **pytest:** testes automatizados.
- **IA como assistente de desenvolvimento**, inclusive na migração do Power BI.
