# Monitor da infraestrutura: servidores, banco do ERP, rede e alertas

> Sistema interno de uma empresa de renovação de pneus. As telas abaixo foram
> recriadas para o portfólio, com dados fictícios: não são prints do sistema original.

## A dor

Quedas e lentidão eram descobertas **quando os usuários reclamavam**. O caso que
motivou o projeto: o ERP foi ficando lento por dias até ser preciso parar o banco.
A causa era uma sessão aberta havia cerca de **10 dias** segurando transações, com
milhões de versões antigas de registros acumuladas.

Nenhuma ferramenta mostrava isso. A sessão culpada ficava parada, e só as vítimas
apareciam como consultas lentas.

## A solução

Um monitor central com painel web e **alertas por e-mail quando o estado muda**:

- **Servidores:** CPU, memória, uptime e **todos os discos** de cada máquina. O
  alerta diz qual disco encheu e quanto sobra.
- **Banco do ERP (Firebird):**
  - conexões e consultas lentas, com quem as executa;
  - **saúde das transações**: lixo retido, idade e dono da transação mais antiga;
  - detecção de limpeza do banco que roda mas não surte efeito.
- **Backups:** idade, tamanho comparado com os anteriores e erros da rotina
  noturna.
- **Rede:** switches, Wi-Fi, filiais e links de internet por **ping**, DNS e
  HTTPS.
- **Serviços críticos do Windows**, conferidos em cada servidor.
- **Regras sem falso alívio:** quando a medição falha, o monitor mostra "sem
  medição", nunca zero. Um zero inventado pareceria saudável justo quando a coleta
  quebrou.

## Como é a tela

![Monitor da infraestrutura: servidores e discos, saúde das transações do banco do ERP, rede e alertas](telas/painel.png)

*Tela recriada com dados fictícios: servidores e discos, saúde das transações do banco, rede e alertas recentes.*

## Resultado

- **Achou 2 discos acima de 90% já no primeiro ciclo**, que nunca tinham sido
  notados. Um deles guardava os arquivos do ERP.
- Monitora os **9 servidores** do ambiente, com aviso automático para a equipe de
  TI.
- O tipo de problema que causou o incidente original passou a ter **alerta antes
  de virar lentidão**.

## Tecnologias

- **Python + Flask**, rodando como serviço **systemd** em Linux.
- **SSH** com PowerShell nos servidores Windows e shell nos Linux.
- **Consultas às tabelas de monitoramento do próprio Firebird.**
- **SMTP** para os alertas.
- **Painel HTML/JavaScript** em arquivo único, sem dependências externas.
- **pytest** com um servidor simulado.

## Meu papel

Fiz o projeto **sozinho, do diagnóstico do incidente à implantação**:

- **Diagnóstico do incidente** que motivou o projeto: a sessão aberta segurando
  transações no banco do ERP.
- **Definição** do que medir e dos limites de alerta.
- **Desenvolvimento** da coleta, dos alertas e do painel.
- **Implantação e operação** do serviço.
