# Conferência de canhotos de entrega com OCR

> Projeto de portfólio. Esta demo **recria do zero** um sistema de controle de
> canhotos que **fiz sozinho** na empresa em que trabalhava. O original
> **acabou com a mensalidade de uma plataforma paga**.
> Nenhum código ou dado de lá foi copiado. A empresa (Rota Exemplo Distribuidora), os clientes, as notas
> e os canhotos são **fictícios**.

## O problema

Toda entrega com nota fiscal volta com um **canhoto assinado à mão** pelo cliente.
É ele que prova que a mercadoria chegou: sem o canhoto, a empresa fica sem defesa
quando o cliente diz que não recebeu, ou quando a cobrança é contestada.

Numa empresa pequena, esse controle costuma ficar num maço de papel e numa
planilha, e dá trabalho em duas pontas:

- **Conferir** cada canhoto que chega: achar a nota, ver se a data faz sentido,
  ver se alguém de fato assinou.
- **Cobrar os que não voltaram**: saber quais notas estão sem canhoto e há quantos
  dias, para cobrar o motorista ou a transportadora antes que o comprovante se perca.

## A solução

Um sistema web simples em que alguém **tira uma foto do canhoto e envia**:

1. O **OCR** (Tesseract) lê a imagem e o sistema extrai o **número da nota**, a
   **data de recebimento** e **quem recebeu**.
2. O canhoto é **cruzado com o cadastro de notas** e entra na lista como
   *pendente*, com os alertas do que não bate.
3. Quem confere vê **a foto ao lado dos campos lidos**, corrige o que o OCR errou
   e marca como **conferido** ou **divergente**.
4. Uma lista de **cobrança** mostra as notas que ainda **não têm canhoto**, há
   quantos dias foram emitidas e quais já passaram do prazo de devolução.

O OCR ajuda, mas não decide sozinho: todo campo é editável, e o sistema funciona
mesmo sem o Tesseract instalado (os campos são digitados).

## Os alertas

| Alerta | Quando aparece |
|---|---|
| Nota não encontrada no cadastro | o número lido não corresponde a nenhuma nota emitida |
| Recebimento anterior à emissão da nota | a data do canhoto é anterior à emissão (erro de leitura ou fraude) |
| Data de recebimento no futuro | data impossível |
| Número da nota / data / recebedor não identificado | o OCR não conseguiu ler o campo |
| Nota **atrasada** na cobrança | passaram mais de 7 dias da emissão e o canhoto não voltou |

Um canhoto marcado como **divergente** não conta como devolvido: a nota continua
na cobrança até chegar um canhoto válido.

## Prints

**Lista de canhotos pendentes e cobrança das notas sem canhoto**

![Lista de canhotos pendentes e cobrança](docs/prints/01-lista-pendentes.png)

**Canhoto aberto, com os campos lidos pelo OCR e sem alertas**

![Canhoto lido pelo OCR](docs/prints/02-canhoto-lido-pelo-ocr.png)

**Canhoto com alerta: recebimento anterior à emissão da nota**

![Canhoto com alerta](docs/prints/03-canhoto-com-alerta.png)

## Tecnologias

- **Python + FastAPI**: API e entrega da tela.
- **SQLite**: notas, canhotos e situação da conferência.
- **Tesseract OCR + pytesseract**, com pré-processamento no **Pillow**: rotação
  da foto do celular, tons de cinza, ampliação e contraste.
- **Extração por regras** (`app/extract.py`), separada do OCR e testada sozinha.
  Tolera erros comuns de OCR: "Nº" lido como "N2", acentos perdidos, ponto
  separado por espaço, ano com dois dígitos e linhas em branco entre os campos.
- **HTML, CSS e JavaScript puros**: sem framework e sem etapa de build. Todo
  texto vindo da API entra na página por `textContent`.
- **pytest**: 26 testes, incluindo um com a saída real do Tesseract sobre um
  canhoto de exemplo.

## Como rodar (Windows)

1. **Python 3.12 ou mais novo.** `winget install Python.Python.3.12`
2. **Ambiente virtual e dependências**, na pasta do projeto:
   ```powershell
   python -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements-dev.txt
   ```
3. **Tesseract** (opcional, liga o OCR): `winget install UB-Mannheim.TesseractOCR`.
   O sistema procura o Tesseract no `PATH` e em `C:\Program Files\Tesseract-OCR\`.
   Se estiver em outro lugar, defina a variável `TESSERACT_CMD`. Usa o idioma
   português se estiver instalado e o inglês se não estiver; os dois leem bem os
   campos do canhoto.
4. **Iniciar.** Rode `run.bat` e abra <http://127.0.0.1:8000>.
5. **Canhotos de exemplo para enviar.** Rode
   `.venv\Scripts\python.exe scripts\gerar_exemplos.py`. Ele cria 5 imagens em
   `exemplos/`: 3 corretas, 1 com nota inexistente e 1 com recebimento antes da
   emissão.

Para abrir a tela já filtrada e com um canhoto aberto, use o endereço, por
exemplo `/?filtro=pendente&canhoto=4`.

Para rodar os testes: `.venv\Scripts\python.exe -m pytest`. Os testes da API
trocam o OCR por um texto fixo, então rodam sem o Tesseract.

Na primeira execução o banco `data/canhotos.db` é criado com 14 notas e 3
canhotos de exemplo. Para recomeçar do zero, pare o servidor e apague a pasta
`data/`.

## API

| Método | Rota | O que faz |
|---|---|---|
| GET | `/api/status` | empresa e situação do OCR |
| GET | `/api/notas` | cadastro de notas fiscais |
| GET | `/api/cobranca` | notas sem canhoto, dias desde a emissão e atraso |
| GET | `/api/canhotos?status=` | lista (`pendente`, `conferido`, `divergente`) |
| GET | `/api/canhotos/{id}` | um canhoto, com a nota e os alertas |
| POST | `/api/canhotos` | envia uma imagem (campo `arquivo`, multipart) |
| PATCH | `/api/canhotos/{id}` | corrige campos ou muda a situação |
| POST | `/api/canhotos/{id}/reprocessar` | roda o OCR de novo |
| GET | `/api/canhotos/{id}/imagem` | a imagem enviada |
| DELETE | `/api/canhotos/{id}` | exclui o canhoto e a imagem |

Documentação interativa: <http://127.0.0.1:8000/docs>.

## Estrutura

```
app/
  main.py          rotas da API e entrega da tela
  extract.py       texto do OCR -> nota, data, recebedor
  ocr.py           localização do Tesseract e pré-processamento
  conferencia.py   alertas e situação de cobrança
  db.py, seed.py   SQLite e dados fictícios
  static/          index.html, app.js, style.css
scripts/gerar_exemplos.py
tests/
docs/prints/
```

## Meu papel

- **No sistema original, na empresa:** fiz sozinho. Ele **acabou com a
  mensalidade de uma plataforma paga**.
- **Nesta demo:** recriei a ideia do zero, com código novo e dados fictícios,
  para poder mostrar o código e as telas sem expor nada da empresa.

## Limitações (é uma demonstração)

- **Sem login.** É para rodar localmente, não para ficar exposto na internet.
- **Letra cursiva.** O OCR lê bem texto impresso e letra de forma; assinatura e
  letra cursiva costumam falhar. Por isso a conferência humana continua no fluxo.
- **Exemplos limpos.** As imagens de exemplo são geradas pelo próprio projeto.
  Fotos reais, com luz ruim ou papel amassado, leem pior.
- **Layout do canhoto.** As regras foram pensadas no canhoto do DANFE. Um layout
  muito diferente pode precisar de regras novas em `app/extract.py`.
- **OCR no envio.** O OCR roda durante o envio, o que serve para poucas imagens
  por vez. Para volume maior, o caminho seria uma fila de processamento.
