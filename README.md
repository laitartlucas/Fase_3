# Trabalho Feito por:
André Luiz Hlatchuk, Bruno Trevizan Strapazzon, Lucas Matheus Laitart.

# Sistema de Gestão da Colônia Inteligente

Sistema em Python para organização, decisão, previsão e análise de energia de uma colônia autônoma. Desenvolvido com conceitos básicos de Python, sem dependências externas.

## Funcionalidades

- **Organização de dados**: armazena leituras de geração, consumo, vento e temperatura em estruturas chave-valor e listas; representa os sistemas energéticos de forma hierárquica (`energia → solar / eólico`).
- **Lógica de decisão**: aplica regras simples e combinadas para gerar alertas e ações automáticas, respeitando prioridade dos sistemas.
- **Previsão por regressão linear**: estima energia eólica futura com base na velocidade do vento, implementada manualmente sem bibliotecas externas.
- **Análise energética**: compara geração, consumo e reserva e classifica a situação da colônia.

## Como executar

```bash
python colonia_inteligente.py
```

Nenhuma instalação adicional é necessária. O sistema usa apenas Python padrão.

## Exemplo de entrada e saída

**Entrada** — energia baixa e consumo alto:

```
registrar_leitura(geracao=40, consumo=70, ...)
```

**Saída:**

```
> ALERTA CRITICO: Energia baixa e consumo alto -> ativar modo economia
> ACAO: Sistema 'pesquisa' desligado para economizar energia
> INFO: Deficit de 30 coberto pela reserva. Reserva restante: 0
```

---

**Entrada** — previsão eólica:

```
prever_energia_eolica(vento_futuro=11)
```

**Saída:**

```
27.57 unidades
```

## Estrutura do projeto

```
colonia_inteligente.py   — código principal (dados, decisão, previsão, análise)
README.md                — documentação e exemplos
colonia_output.txt       — saída completa das simulações
```

## Organização do código

| Seção           | Função principal                                    |
|-----------------|-----------------------------------------------------|
| DADOS           | `dados_colonia` — dicionário hierárquico            |
| ORGANIZAÇÃO     | `registrar_leitura()`                               |
| DECISÃO         | `tomar_decisao()`, `_desligar_proximo_nao_essencial()` |
| PREVISÃO        | `prever_energia_eolica()`, `_regressao_linear()`    |
| ANÁLISE         | `analisar_energia()`                                |
