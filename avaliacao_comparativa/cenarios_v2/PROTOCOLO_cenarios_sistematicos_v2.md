# Protocolo dos cenários sistemáticos

**Versão:** 2 · **Data:** 24/11/2026 · **Aprovação:** autor, 24/11/2026
**Situação:** este arquivo, o código (`cenarios_v2.py`), os testes e os arquivos de entrada são registrados com SHA-256 **antes** do primeiro sorteio (`REGISTRO_HASHES_v2.txt`). Qualquer mudança posterior exige nova versão datada; a anterior permanece.

## 1. Finalidade

Medir a **distribuição dos postos** do setor que contém uma posição simulada sorteada, para o modelo e para as linhas de base, variando de forma sistemática:
- o perfil;
- o ambiente;
- o tempo decorrido;
- a posição sorteada.

Responde à exigência de ampliar os cenários e apresentar a distribuição dos postos. Complementa o registro retrospectivo dos cinco casos (v1).

## 2. O que fica congelado

- **Modelo:** ordenação BASE já gravada para cada domínio. Pesos (0,30; 0,25; 0,20; 0,25) e limiares (margem 0,05; estabilidade 0,80) **não mudam**, nem antes nem depois dos sorteios.
- **Domínios:** nenhum é reprocessado nem excluído depois do sorteio.

| Conjunto | Domínios | Fonte da ordenação | Estados registrados |
|---|---|---|---|
| DEV-S | 90 (30 cenários × 3 candidatos) | `work/ext_espacial_setores_v1_1/results/sector_ranking_dev.csv` | 2 PRIORIZADO, 88 REVISAR |
| Campo | URBE-01, RURAL-01, MATA-02, MATA-03 | `ranking_base_original.csv`, `ranking_base_rural01.csv` e os dois `ranking_BASE.csv` | 4 REVISAR |

- MATA-01 não entra, porque não tem ordenação BASE completa (ABSTIDO). A abstenção é relatada no texto.
- **Atributos de cada setor:** os registrados nas mesmas saídas: extensão de vias e trilhas, extensão de hidrografia, contagens de classes do ESA WorldCover e área.

## 3. Fatores variados

| Fator | Níveis | Origem |
|---|---|---|
| **Perfil** | Gatherer, Hunter, Angler, Hiker, Dementia e Despondent | Percentis de distância de Koester (2008), em milhas, transcritos no IGT4SAR (Ferguson, commit 5c7af4dd). Tabela temperada plana, indicada pelo autor para domínio tropical (p. 91); tabela urbana no URBE-01 quando existe. Worker fica fora, por falta da tabela |
| **Ambiente** | MATA (62), ÁREA ALAGADA (13), RURAL/ABERTO (9) e MISTO (6) no DEV-S; URBANO no URBE-01; RURAL/ABERTO no RURAL-01; MATA no MATA-02 e no MATA-03 | Classe registrada na entrada do módulo de buffer (`buffer_results_dev.csv`) |
| **Tempo decorrido** | Até 30 min; 31 a 90 min; acima de 90 min. Os casos de campo formam um estrato próprio | Idade da informação (`information_age_min`, 5 a 166 min). O raio do buffer é r0 · f_q · f_e · f_s · f_t(idade da informação), e a correlação entre idade e raio é 0,92 nos 90 domínios |
| **Posição sorteada** | 100 sorteios por domínio, categoria e gerador | Seção 4 |

## 4. Geradores

**Unidade de sorteio.** O posto depende só do setor que contém a posição. Por isso, cada sorteio escolhe diretamente um setor, ou "fora do domínio", com a probabilidade exata que o gerador dá a esse setor. Isso equivale a sortear um ponto e localizar o setor.

| Código | Gerador | Para que serve | Viés declarado |
|---|---|---|---|
| **G0** | Uniforme na área | Controle: o posto médio esperado é exatamente 12,5 para qualquer ordem. Verifica o cálculo; não compara métodos | Nenhum |
| **G1** | Distância pela categoria (modelo de anéis: 25/25/25/20% até o p95; 5% além) | Testa o modelo quando a localização depende só da distância | Favorece R1 e R4 por construção: R4 é a ordem ótima sob G1 |
| **G2** | Feição × distância, segundo o SAREnv (Grøntved et al., 2025; código MIT, commit 0f2d344d), com 20% uniforme na área | Testa o modelo quando a localização segue as feições do terreno | Parcialmente circular: o BASE usa vias e hidrografia, que também pesam no sorteio. Não é validação independente |

**G1.** A probabilidade do setor é a do anel ÷ 8. A massa além do raio do domínio é sorteada como **fora do domínio** (falha de cobertura).

**G2.** Peso do setor = (Σ probabilidade da feição × área da feição no setor) × média, ponderada pela área do anel, da densidade log-normal da distância. A distribuição final é 80% desse peso e 20% uniforme na área.

- **Probabilidades por feição:** as do SAREnv (`FEATURE_PROBABILITIES`).
- **Feições lineares** (vias, trilhas e hidrografia) entram como faixas de 30 m de largura.
  - Vias e trilhas valem como "via".
  - Hidrografia vale como "drenagem".
- **Classes do WorldCover:**

  | Classes | Feição |
  |---|---|
  | 10 e 95 | mata |
  | 20 | arbusto |
  | 30 | gramínea |
  | 40 | campo |
  | 50 | estrutura |
  | 60 | rocha |
  | 80 e 90 | água |

- **Ausente:** não há feição "linear" (cercas e muros) no lote, e o peso dela não se aplica.
- **Log-normal:** ajustada aos percentis da categoria por mínimos quadrados em log, como no SAREnv.
- **Fora do domínio:** o G2 é condicionado ao domínio, porque não há atributos de feição fora dele. A taxa de falha de cobertura vem só do G1.
- **Parcela uniforme:** segue o artigo do SAREnv (uniforme na área). O código dele sorteia uma feição ao acaso; a diferença fica declarada.

**Sementes.**
- Sorteios: `numpy.random.default_rng([20261126, índice do domínio, índice da categoria, índice do gerador])`.
- *Bootstrap*: `[20261126, 999]`.

## 5. Ordens comparadas

| Ordem | Regra |
|---|---|
| M | Posto BASE gravado |
| R1 | Distância: anel 1 (1–8), anel 2 (9–16), anel 3 (17–24) |
| R2 | Sem preferência (1–24; posto esperado 12,5; P(posto ≤ k) = k/24) |
| R4 | Koester da mesma categoria do sorteio, pelo modelo de anéis, com empate dentro do anel |

## 6. Métricas

**Por sorteio:**
- setor ou "fora do domínio";
- posto M;
- faixas R1 e R4;
- leitura M × R1 e M × R4: adiantou, atrasou ou sem diferença decidível.

**Por estrato** (gerador × categoria × estrato: geral, conjunto, ambiente, tempo, estado e cada caso de campo; também com as categorias somadas):
- percentual fora do domínio;
- média, mediana e quartis do posto M;
- média do ponto médio das faixas R1 e R4;
- percentual alcançado até os setores 3, 6 e 12 (12,5%, 25% e 50% da área) para M, R1, R2 e R4. Nas faixas empatadas, vale a chance com desempate ao acaso;
- percentual de M até o setor k contando os sorteios fora como não alcançados;
- percentuais de adiantou e atrasou e o **saldo** (adiantou − atrasou).

**Incerteza:** intervalo de 95% do saldo por *bootstrap* (2.000 réplicas), reamostrando **domínios**.

## 7. Critérios fixados antes do sorteio

- **M supera a referência** no estrato se o intervalo de 95% do saldo ficar inteiro acima de zero.
- **M fica atrás** se ficar inteiro abaixo de zero.
- **Sem diferença** nos demais casos.
- Estratos com um só domínio não recebem intervalo e são descritivos. O estrato PRIORIZADO (2 domínios) também é só descritivo.
- Todos os estratos são relatados, inclusive os desfavoráveis ao modelo. Nenhum é escolhido depois dos resultados.
- **Controle G0:** o posto médio esperado de M e de R1 é 12,5 em todos os domínios, e isso foi verificado em teste antes do registro. A média dos sorteios deve ficar próxima de 12,5. Se não ficar, há erro, e a análise para.

## 8. Saídas

Em `avaliacao_comparativa/cenarios_v2/`:
- `REGISTRO_HASHES_v2.txt`;
- `sorteios.csv`, com uma linha por sorteio;
- `resumo_estratos.csv`;
- figura da distribuição dos postos;
- página-resumo.

## 9. Limites declarados

- As posições são sintéticas. Não são casos reais.
- Os geradores derivam de estatísticas de outras regiões (fontes T4). Servem para comparar ordens, não para calibrar o Amapá.
- O G2 é parcialmente circular em relação ao BASE e usa atributos agregados por setor, com amostragem do WorldCover.
- O DEV-S não tem domínio urbano, e o lote não tem feições lineares.
- Os domínios DEV-S são de desenvolvimento. Seus centros não vêm de ocorrências reais.

## Referências

- Grøntved, K. A. R., Jarabo-Peñas, A., Reid, S., Rolland, E. G. A., Watson, M., Richards, A., Bullock, S., & Christensen, A. L. (2025). SAREnv: An open-source dataset and benchmark tool for informed wilderness search and rescue using UAVs. *Drones, 9*(9), Article 628. https://doi.org/10.3390/drones9090628
- Koester, R. J. (2008). *Lost person behavior: A search and rescue guide on where to look — for land, air and water*. dbS Productions.
- Sava, E., Twardy, C., Koester, R., & Sonwalkar, M. (2016). Evaluating lost person behavior models. *Transactions in GIS, 20*(1), 38–53. https://doi.org/10.1111/tgis.12143
