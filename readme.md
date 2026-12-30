# 💡 Raio-X da Luz

Descubra quanto da sua conta de energia é consumo, tarifa, bandeira e imposto,
e por que ela mudou em relação aos meses anteriores.

## O problema

A conta de luz chega cheia de siglas. Quando ela sobe, é difícil saber se foi o
consumo, um ciclo mais longo, a tarifa, a bandeira ou uma cobrança avulsa.
Este projeto transforma a fatura em uma explicação simples, com números.

## O que o app faz

- Abre uma demonstração com 12 faturas fictícias.
- Aceita uma conta digitada ou um PDF com texto selecionável.
- Pede para a pessoa conferir os campos lidos antes de analisar.
- Separa a conta em energia, rede, bandeira, tributos e outros valores.
- Mostra em um gráfico de cascata por que o valor mudou.
- Gera alertas com o número observado e uma explicação que não é erro.
- Compara a tarifa com a base oficial da ANEEL.
- Escreve um texto pronto para pedir esclarecimento à distribuidora.

## Como rodar

Precisa do Python 3.12.

```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Mac/Linux
pip install -r requirements.txt
python -m streamlit run app.py
```

## Como atualizar a base da ANEEL

```
python -m scripts.baixar_tarifas_aneel --atualizar
```

Se o download falhar, o app continua funcionando sem a comparação oficial.

## Como a variação é calculada

O app parte da conta anterior e troca um fator por vez pelo valor atual,
anotando quanto o total muda:

| Troca | Conta | Efeito |
|---|---|---|
| Início | 5 kWh/dia × 30 dias × R$ 0,80 = R$ 120,00 | |
| Consumo por dia | 6 × 30 × 0,80 = R$ 144,00 | + R$ 24,00 |
| Dias do ciclo | 6 × 32 × 0,80 = R$ 153,60 | + R$ 9,60 |
| Bandeira | 6 × 32 × 0,82 = R$ 157,44 | + R$ 3,84 |

Depois entram tributos, iluminação pública e outros lançamentos. O que sobra
aparece como "Sem explicação", em vez de ser escondido. A ordem das trocas
influencia um pouco cada parte.

## Testes e validação

```
python -m pytest
python -m scripts.validar_cenarios
```

São 46 testes automatizados, com valores esperados calculados à mão. Em 10
cenários fictícios com problemas plantados, o app acertou 7 alertas, não
percebeu 1 problema e deu 1 falso alerta:

- **Não percebido:** consumo 20% maior. O alerta só dispara acima de 30%.
- **Falso alerta:** duas bandeiras no mesmo ciclo, com cobrança correta.

São cenários criados por mim, não uma medida de precisão com faturas reais.

## Fonte dos dados

[Tarifas de aplicação das distribuidoras de energia elétrica](https://dadosabertos.aneel.gov.br/pt_BR/dataset/tarifas-distribuidoras-energia-eletrica),
Portal de Dados Abertos da ANEEL, licença Open Data Commons Open Database
License (ODbL). A data do download está em `data/tarifas_aneel_fonte.json`.

| Coluna da ANEEL | Uso |
|---|---|
| `SigAgente` | Distribuidora |
| `DatInicioVigencia`, `DatFimVigencia` | Período em que a tarifa vale |
| `DscBaseTarifaria` | Só "Tarifa de Aplicação" |
| `DscSubGrupo`, `DscModalidadeTarifaria` | Só B1 convencional |
| `DscClasse`, `DscSubClasse` | Só residencial comum |
| `DscDetalhe`, `NomPostoTarifario`, `SigAgenteAcessante` | Só "Não se aplica" |
| `DscUnidadeTerciaria` | Só MWh, convertido para kWh (÷ 1.000) |
| `VlrTE`, `VlrTUSD` | Preço da energia e do uso da rede |
| `DscREH` | Resolução que definiu a tarifa |

## Limitações

- Só contas residenciais com tarifa convencional.
- Não lê foto nem PDF escaneado.
- O formato da fatura varia por distribuidora, e alguns campos podem não ser
  encontrados no PDF.
- A tarifa da ANEEL não inclui impostos, e a da fatura pode incluir.
- Uma diferença não prova erro: é um ponto para esclarecer.

## Privacidade

O app não pede CPF nem endereço, não salva o que é digitado e lê o PDF só na
memória. Todas as faturas deste repositório são fictícias.

Projeto educativo. Não substitui a memória de cálculo da distribuidora nem
orientação jurídica.

## O que aprendi

- Dado ausente não é zero, e tratar os dois igual gera conclusão errada.
- A documentação e o arquivo real podem ter nomes de colunas diferentes.
- Mostrar o que o app não sabe explicar é melhor do que inventar precisão.

## Próximos passos

- Digitar mais de um mês de histórico.
- Avisar quando o ciclo passa por duas bandeiras.
- Melhorar a leitura de PDF para mais distribuidoras.