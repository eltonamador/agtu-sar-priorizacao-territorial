# Verificação da hipótese de interpretabilidade

O verificador reescreve as fórmulas e as regras a partir da especificação, sem importar o código dos módulos, e confere seis critérios em 100% das unidades:

| Critério | O que confere | Unidade |
|---|---|---|
| C1 | Componentes GEO-02, GEO-03 e GEO-05 recalculados a partir dos atributos registrados | setor |
| C2 | Escore final das cinco configurações de pesos | setor |
| C3 | Posto (ranking de competição) | setor |
| C4 | Estado e lista de códigos de motivo pelas regras declaradas | domínio |
| C5 | Todo REVISAR com código bloqueante; nenhum PRIORIZADO com código bloqueante | domínio |
| C6 | SHA-256 das saídas igual ao do manifesto de execução | arquivo |

O GEO-04 (relevo) não se reconstrói a partir dos atributos gravados, porque é a média de uma função não linear calculada amostra a amostra. Sua reprodutibilidade é verificada pela reexecução completa do módulo (`results/determinism_report.json`).

Execução, a partir da raiz do repositório (somente biblioteca padrão):

```
python3 avaliacao_comparativa/verificacao_hipotese/verificar_hipotese_interpretabilidade.py \
  work/ext_espacial_setores_v1_1/results/sector_ranking_dev.csv \
  outputs/campo_urbe01/processamento_cego_v1/ranking_base_original.csv \
  outputs/campo_rural01/processamento_cego_v1/ranking_base_rural01.csv \
  outputs/campo_mata02_mzg2/ensaio_complementar_v2_249/ranking_BASE.csv \
  outputs/campo_mata03_km21/ranking_BASE.csv \
  --manifesto work/ext_espacial_setores_v1_1/results/manifest_setorizacao_dev.json \
  --raiz-saidas work/ext_espacial_setores_v1_1/results
```

Resultado registrado em `resultado_verificacao.json`: 8/8 critérios aprovados (2.256 setores, 94 domínios). Os testes em `test_verificar_hipotese.py` confirmam que o verificador reprova dados adulterados.
