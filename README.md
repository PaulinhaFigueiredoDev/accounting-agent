# AccountingAgent (`MeuAssistenteContábil`)

Projeto integrador desenvolvido ao longo do curso **Engenharia de Agentes em Produção** (Série IA para Experts — I2A2).

## Estrutura do Projeto

```text
accounting-agent/
├── pyproject.toml
├── README.md
├── LICENSE
├── .env.example
├── .gitignore
├── src/accounting_agent/
│   ├── llm/
│   ├── agents/
│   ├── tools/
│   ├── skills/
│   └── config.py
├── tests/
└── docs/
    └── experimentos.md
```

## Configuração do Ambiente

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

## Primeira Execução

Após preencher `OPENAI_API_KEY` no arquivo `.env`:

```bash
python -m accounting_agent.llm.first_call
```
