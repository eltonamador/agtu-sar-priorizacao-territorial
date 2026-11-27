# Registro da comparação dos cinco casos com linhas de base simples

**Versão:** 1, revisão documental de 27/11/2026 · **Comparação executada em:** 24/11/2026 · **Natureza:** retrospectiva e descritiva

## 1. O que este registro é

- Compara, nos cinco casos concluídos, a ordem congelada do modelo com três ordens de referência: distância ao ponto inicial, setores sem preferência e distribuição de distância por perfil da pessoa perdida (Koester).
- Para cada caso, mostra o posto do setor que contém a posição simulada e a fração acumulada da área do domínio até incluí-lo.
- É **retrospectiva**: as regras foram escritas no mesmo dia em que parte dos números já era conhecida. Não é pré-registro. O pré-registro vale para a etapa seguinte, de cenários sistemáticos (protocolo v2).
- Nenhum caso foi reprocessado. O cálculo só leu as saídas congeladas. Os sete hashes do Apêndice C conferiram antes da leitura.

## 2. Unidade espacial e leitura

- 24 setores de igual área por domínio: 3 anéis, com raios r_i = R·√(i/3), e 8 direções. Examinar *k* setores equivale a examinar *k*/24 da área.
- Empates viram faixa de postos [melhor, pior].
- **M adiantou:** o posto do modelo é menor que o melhor posto da referência. **M atrasou:** é maior que o pior posto da referência. **Sem diferença decidível:** as faixas se sobrepõem.
- A medida é a ordem territorial. Não é tempo de busca, área varrida em campo nem probabilidade de encontro.

## 3. Ordens comparadas

| Código | Ordem | Como é formada |
|---|---|---|
| M | Modelo BASE congelado | Posto oficial da saída de cada caso |
| R1 | Distância ao ponto inicial | Anel 1 (postos 1–8), anel 2 (9–16), anel 3 (17–24) |
| R2 | Sem preferência | Os 24 setores empatam: 1º–24º, ou 4,2–100% da área. Com desempate aleatório uniforme, a expectativa seria 12,5 setores (52,1% da área); não é um posto observado. |
| R4 | Koester por perfil | Modelo de anéis de Sava et al. (2016): 25% da probabilidade até o percentil 25, 25% até o 50, 25% até o 75 e 20% até o 95, com densidade constante em cada faixa. Os anéis do domínio são ordenados pela probabilidade que recebem |

**Fonte de R4.**
- Para as categorias com R4 calculado, usaram-se os percentis de distância horizontal de Koester (2008), em milhas, conforme transcritos no script IGT4SAR de D. Ferguson (repositório MapSAR_Ex, commit 5c7af4dd; arquivo com SHA-256 `c64b3837…1f99`). Para *Worker*, ver a conferência documental na seção 4.
- A transcrição foi conferida contra a tabela de demência publicada pela dbS Productions (p. 164): os 20 valores coincidem.
- Para domínio tropical, o próprio Koester (2008, p. 91) indica a tabela temperada como a melhor aproximação.
- Pela matriz de transferibilidade do módulo de perfil, Koester é fonte T4: serve à comparação, não à calibração para o Amapá.
- Para as categorias com R4 calculado, a conversão arredondada em quilômetros não muda as faixas de postos.

**Categoria de cada caso.** Foi extraída dos fatos registrados **antes** da abertura da posição.

| Caso | Fatos congelados | Categoria Koester |
|---|---|---|
| URBE-01 | 60 anos; possível desorientação ou comprometimento de memória, sem diagnóstico confirmado; histórico de pesca; a pé | Duas hipóteses para análise, não categorias confirmadas: **Dementia (Urban)** e **Angler** (sem coluna urbana; usa-se a temperada plana). O histórico de pesca não confirma a atividade no episódio. |
| RURAL-01 | Verificação de cercas | Worker |
| MATA-01 | Contexto de roçado | Worker |
| MATA-02 | Extrativista que saiu para verificar área de coleta | **Gatherer** (temperada) |
| MATA-03 | Inspeção de propriedade, cercas e áreas de trabalho | **Worker, terreno não montanhoso**: a atividade sustenta o perfil. No estrato temperado usado como aproximação, só há mediana utilizável; ela não basta para ordenar os setores pelo método R4. |

## 4. Resultados

Cada célula numérica mostra o posto entre 24 e a fração acumulada da área. Em R2 (sem preferência), a mesma faixa de 1º–24º / 4,2–100% vale para todos os casos com posição interna conhecida.

| Caso · estado | Posição simulada | M (BASE) | R1 distância | R2 sem preferência | R4 Koester |
|---|---|---|---|---|---|
| URBE-01 · REVISAR | R02-S, a 1.519 m (raio 2.500 m) | **18º / 75,0%** | 9º–16º / 37,5–66,7% → **M atrasou** | 1º–24º → sem diferença decidível | Dementia: 9º–24º / 37,5–100% → sem diferença decidível. Angler: 9º–16º / 37,5–66,7% → **M atrasou** |
| RURAL-01 · REVISAR | A 3.992 m, fora do raio de 1.500 m (η = 2,66) | **Falha de cobertura** | Falha de cobertura | Falha de cobertura | Falha de cobertura |
| MATA-01 · ABSTIDO | Não há posição simulada no acervo | Sem ordenação BASE completa (GEO-03 indisponível) | Sem posto | Sem posto | Sem posto |
| MATA-02 · REVISAR | R02-W, a 4.113 m (raio 6.000 m) | **22º / 91,7%** | 9º–16º / 37,5–66,7% → **M atrasou** | 1º–24º → sem diferença decidível | Gatherer: 9º–24º / 37,5–100% → sem diferença decidível |
| MATA-03 · REVISAR | Ponto A, R03-NE, a 6.100 m (raio 7.000 m) | **2º / 8,3%** | 17º–24º / 70,8–100% → **M adiantou** | 1º–24º → sem diferença decidível | **Worker: sem posto e sem fração de área em R4.** No estrato aplicável faltam P25, P75 e P95. |

**Falha de cobertura (RURAL-01).** Mesmo examinando 100% do domínio, nenhuma ordem alcança a posição. A falha é do raio informado, que antecede qualquer ordenação. O caso entra na avaliação de desempenho como resultado desfavorável do sistema, não como exclusão.

**Por que não há posto de Koester no MATA-03.** A inspeção das cercas consta das [premissas anteriores à abertura](../outputs/campo_mata03_km21/premissas_congeladas.json). As [declividades médias dos 24 setores](../outputs/campo_mata03_km21/atributos_setores.csv) variam de 2,2° a 4,8°; não há fundamento para substituir o terreno não montanhoso pelo montanhoso. Koester (2008, p. 77) informa que, com menos de 14 casos de distância horizontal, apresenta apenas a mediana ou nenhum valor. A [transcrição do estrato *Worker / Temperate / Flat*](https://github.com/rvillanueva/sarmapper/blob/343678885d3ccb332091815f09615eabf280c5ff/src/data/behaviors.ts#L1358-L1378) indica 11 casos e apenas P50 utilizável. Os zeros nas outras posições não são raios observados. Sem P25, P75 e P95, não é possível distribuir as massas de probabilidade entre os anéis pelo método adotado.

As reproduções também divergem na unidade de P50: o [gráfico de Morris, p. 20](https://aa3sd.net/talks/sar_core_2011May12.pdf#page=20) indica aproximadamente 0,4 milha (0,64 km); o [SAR Mapper exibe o valor de 0,4 em quilômetros](https://github.com/rvillanueva/sarmapper/blob/343678885d3ccb332091815f09615eabf280c5ff/src/components/BehaviorStats.tsx#L32-L52). Não foi confirmada a célula numérica da tabela original da p. 290 do livro. O [ponto A, a 6,10 km](../outputs/campo_mata03_km21/comparacao_referencia_A_20261103/comparacao_referencia_A.json), fica além das duas leituras. Isso não determina seu posto, e resolver a unidade da mediana não supriria os demais percentis.

**Probabilidade por anel em R4:**

| Caso · categoria | Anel 1 | Anel 2 | Anel 3 |
|---|---|---|---|
| URBE-01 · Dementia (Urban) | 0,522 | 0,057 | 0,057 |
| URBE-01 · Angler | 0,435 | 0,080 | 0,019 |
| MATA-02 · Gatherer | 0,513 | 0,097 | 0,097 |

Nos empates, os anéis 2 e 3 ficam inteiros na mesma faixa de percentis e têm a mesma área; por isso recebem a mesma probabilidade.

## 5. Síntese

- **Contra a distância:** o modelo adiantou em um caso (MATA-03) e atrasou em dois (URBE-01 e MATA-02). No RURAL-01, o domínio não continha a posição. No MATA-01, o modelo se absteve, e não havia posição para medir.
- **Contra Koester:** o BASE atrasou no URBE-01 sob a hipótese *Angler*; sob a hipótese *Dementia* (URBE-01) e sob *Gatherer* (MATA-02), o posto BASE caiu na faixa empatada. No MATA-03, *Worker* é aplicável, mas R4 não é calculável com os percentis disponíveis. Seu 2º lugar é favorável frente à distância simples, não demonstra vantagem sobre Koester.
- **Contra a ausência de preferência:** nenhuma diferença é decidível caso a caso. Frente ao posto esperado de 12,5, o modelo ficou atrás no URBE-01 e no MATA-02 e à frente no MATA-03.
- **Conclusão:** nestes casos, o modelo não mostrou vantagem consistente sobre as linhas de base simples. O módulo de perfil integrado não altera esse quadro (URBE-01: 19º; MATA-02: 21º e 22º).
- Três casos têm posto BASE e referência interna para confronto com a distância e os setores sem preferência. Desses três, dois admitem cálculo por perfil, condicionado às categorias indicadas. Não se obtém uma taxa de acerto nem demonstração de eficácia operacional. Os cenários sistemáticos constituem etapa separada.

## 6. Por que cada caso terminou em REVISAR ou ABSTIDO

| Caso | Margem 1º–2º (limiar 0,05) | Estabilidade (limiar 0,80) | Vitórias isoladas (mínimo 4 de 5) | Outros registros |
|---|---|---|---|---|
| URBE-01 | 0,000484 | 0,20 | 1 | Revisão do módulo de domínio; barreira hídrica potencial no setor líder |
| RURAL-01 | 0,013675 | 0,20 | 1 | Revisão do módulo de domínio |
| MATA-02 | 0,009812 | 0,60 | 3 | Revisão do módulo de domínio; barreira potencial (vegetação densa) no setor líder |
| MATA-03 | 0,001181 | 0,60 | 3 | Revisão do módulo de domínio |
| MATA-01 | — | — | — | GEO-03 não calculável em todo o domínio: ABSTIDO |

- Nos quatro casos com ordenação, o módulo de domínio já havia pedido revisão. Só isso bloqueia o estado PRIORIZADO.
- Nenhum líder atingiu a margem de 0,05, a estabilidade de 0,80 ou quatro vitórias isoladas.
- Os estados foram emitidos antes da abertura das posições e não mudam com esta comparação.

## 7. Limites

- Leitura descritiva dos cinco casos; o número de postos efetivamente comparáveis depende do critério (seção 5).
- As posições simuladas foram definidas pelo autor. MATA-01 e MATA-02 são espacialmente próximos.
- Koester descreve outras regiões e é usado só como referência de comparação. A tabela temperada é aproximação indicada pelo próprio autor para domínios tropicais.
- No URBE-01, a categoria não é única. As duas hipóteses sustentadas pelos fatos congelados foram relatadas, sem escolha entre elas. Outras categorias, como Despondent, não entram porque nenhum fato registrado antes da abertura as sustenta.

## 8. Arquivos

- `koester_aneis.py`: cálculo de R4. É só leitura e não acessa `outputs/` nem `work/`.
- Este registro.
- Para o MATA-03, a limitação da distribuição *Worker* está documentada na seção 4. Não se imputou nenhum percentil nem se alterou o cálculo de R4.

## Referências

- Koester, R. J. (2008). *Lost person behavior: A search and rescue guide on where to look — for land, air and water*. dbS Productions. Ver p. 77 (amostra e distância), p. 91 (domínio tropical), pp. 289–290 (*Worker*). [Sumário da editora](https://www.dbs-sar.com/LPB/Table%20of%20Contents.pdf) e [orientação sobre domínio geográfico](https://dbs-sar.com/LPB/8SubjectCategories.pdf).
- Sava, E., Twardy, C., Koester, R., & Sonwalkar, M. (2016). Evaluating lost person behavior models. *Transactions in GIS, 20*(1), 38–53. https://doi.org/10.1111/tgis.12143
- Ferguson, D. (2012). *IGT4SAR_IPP_EuclideanDistance2.py* [Código-fonte, GPL-3.0]. Repositório MapSAR_Ex, commit 5c7af4dd. https://github.com/dferguso/MapSAR_Ex
