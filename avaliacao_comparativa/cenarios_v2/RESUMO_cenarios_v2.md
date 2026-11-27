# Cenários sistemáticos v2: resultados

**Execução:** 24/11/2026, depois do registro dos hashes (20:42 UTC). Protocolo, código, testes e entradas conferiram antes da execução.
**Volume:** 94 domínios (90 DEV-S e 4 de campo), 6 perfis, 3 geradores e 100 sorteios por combinação, num total de 122.200 sorteios.

## 1. Controle

Sob G0 (uniforme na área), o posto médio do modelo foi 12,51, e o da distância, 12,63. O esperado era 12,5. O cálculo passou no controle.

## 2. Resultado principal

| Indicador (perfis somados) | G1: distância do perfil | G2: feição e distância |
|---|---|---|
| Sorteios fora do domínio (falha de cobertura) | 43,9% | não se aplica (condicionado ao domínio) |
| Posto médio, modelo (BASE) | 12,5 | 12,9 |
| Posto médio, distância | 7,0 | 10,8 |
| Posto médio, Koester | 7,0 | 10,8 |
| Posto médio, sem preferência | 12,5 | 12,5 |
| Alcançadas em 25% da área, modelo | 21,9% | 22,1% |
| Alcançadas em 25% da área, distância | 57,9% | 34,3% |
| Alcançadas em 25% da área, Koester | 58,0% | 35,0% |
| Alcançadas em 25% da área, sem preferência | 25,0% | 25,0% |
| Saldo modelo × distância (IC 95%) | −47,7 [−51,1; −44,2] | −18,6 [−21,3; −15,9] |
| Saldo modelo × Koester (IC 95%) | −47,3 [−50,6; −43,6] | −17,6 [−19,9; −15,6] |
| Critério pré-registrado | modelo fica atrás | modelo fica atrás |

- Nos dois geradores, o modelo **ficou atrás** da distância ao ponto inicial e de Koester, pelo critério fixado antes do sorteio.
- Seu desempenho ficou no nível de uma ordem sem preferência.
- O resultado se repete em **todos** os estratos com mais de um domínio:
  - cada um dos 6 perfis;
  - os 4 ambientes do DEV-S;
  - as 3 faixas de tempo;
  - os conjuntos DEV-S e campo;
  - o estado REVISAR.
- Os estratos de um só domínio também foram desfavoráveis, sem intervalo. São eles o ambiente urbano (URBE-01) e cada caso de campo.

**Domínios PRIORIZADO** (2, só descritivo). Até 25% da área, o modelo alcançou 9,0% das posições no G1 e 14,1% no G2, abaixo dos domínios em REVISAR (22,2% e 22,3%). O estado PRIORIZADO indica estabilidade da ordenação, não maior chance de conter a posição.

## 3. Cobertura do domínio (G1)

| Tempo decorrido | Sorteios fora do domínio |
|---|---|
| Até 30 min | 71,2% |
| 31 a 90 min | 39,2% |
| Acima de 90 min | 21,5% |
| Casos de campo | 33,8% |

Com as distâncias de Koester, os domínios de tempo curto são pequenos em relação ao deslocamento típico dos perfis. É a mesma falha observada no RURAL-01.

## 4. Leitura exploratória (não prevista no protocolo)

Para entender o resultado, calculei a correlação de Spearman, dentro de cada domínio, entre o posto BASE e os atributos do setor. Os valores são medianas entre domínios. Correlação negativa significa que o atributo melhora o posto.

| Atributo do setor | Correlação mediana com o posto BASE |
|---|---|
| Densidade de vias e trilhas | −0,65 |
| Proporção de campo, gramínea ou área construída | −0,53 |
| Densidade de hidrografia | +0,67 |
| Proporção de água ou área úmida | +0,40 |

- **O que o BASE ordena:** acessibilidade e transitabilidade. Vias e área aberta sobem o setor; água e hidrografia o rebaixam, como barreira.
- **O que as estatísticas de comportamento indicam:** onde as pessoas são encontradas. Drenagem e água estão entre as feições que mais atraem (SAREnv: 0,12 e 0,08, acima da mata, com 0,07).
- **Consequência:** as duas lógicas divergem justamente na água, como já se viu no URBE-01. Por isso, o G2 não favoreceu o BASE. O viés circular declarado no protocolo não se confirmou.

## 5. O que isto significa para a dissertação

1. **Resultado para a avaliação de desempenho.** Nos cenários sistemáticos, a ordenação BASE não antecipou a inclusão da posição simulada em relação à distância nem a Koester, e ficou no nível de uma ordem sem preferência. Entra assim, sem atenuar, junto com os resultados desfavoráveis dos casos.
2. **O resultado reforça a distinção que o texto já faz entre prioridade territorial e probabilidade de presença** (Seções 3.11 e 6.7). Agora, a distinção vem medida, e não apenas declarada.
3. **A contribuição verificável é a estrutura simbólica interpretável:**
   - escores reconstruíveis;
   - estados com código de motivo;
   - abstenção quando falta dado;
   - reprodutibilidade por hash.
4. **Os pesos não são reajustados agora.** Ajustá-los depois de ver estes resultados, contra os mesmos geradores, seria circular. A integração de atração por água conforme o perfil, e a calibração com ocorrências brasileiras, ficam como trabalho futuro declarado.

## 6. Arquivos

- `sorteios.csv`: 122.200 linhas, uma por sorteio.
- `resumo_estratos.csv`: todos os estratos, com intervalo e critério.
- `figura_curvas_v2.png`: posições alcançadas × área examinada.
- `REGISTRO_HASHES_v2.txt`: hashes anteriores e posteriores à execução.
