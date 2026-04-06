# CLAUDE.md -- LinkedIn Profile Optimizer

## Project Overview

Sistema CLI + Web que analisa perfis LinkedIn e gera recomendacoes de otimizacao usando agentes LLM via OpenRouter API. O fluxo tem tres etapas: (1) gerar questionario, (2) analisar o questionario preenchido chamando Perplexity para keyword research e Claude para analise de perfil, (3) servir um dashboard React com checklist interativo, scores, visualizacao de keywords e simulacao de buscas booleanas. Todas as chamadas LLM passam pelo OpenRouter com uma unica API key.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Editar .env e adicionar sua OpenRouter API key
```

## Key Commands

```bash
python main.py init                                    # Gerar questionnaire.md em output/
python main.py analyze output/questionnaire_filled.md  # Rodar pipeline de analise
python main.py analyze output/re-analysis_input.json   # Re-analisar apos mudancas
python main.py serve                                   # Servir dashboard em localhost:3000
python -m pytest tests/                                # Rodar todos os testes
python -m pytest tests/ -m "not integration"           # Apenas unit tests
```

## Architecture Decisions

- **Single OpenRouter client**: Um unico `httpx.AsyncClient` compartilhado entre agents, configurado com base URL, auth header, timeouts e retry logic. Sem chamadas diretas para APIs da Anthropic ou Perplexity.
- **Pydantic em todas as fronteiras de dados**: Todo JSON input/output tem um Pydantic model. Parsing e strict (`model_validate`), nunca permissivo.
- **Separacao prompt/codigo**: Todos os prompts LLM ficam em `prompts/` como constantes Python, nunca inline na logica dos agents.
- **React via CDN**: O frontend usa React 18 + Tailwind CSS via CDN links no `index.html`. Sem `node_modules`, sem build step, sem npm. JSX transpilado pelo Babel standalone no browser.
- **Diretorio output/**: Todos os arquivos gerados vao para `output/`, que e gitignored. Nunca escrever arquivos gerados fora deste diretorio.
- **Dados pessoais — localhost only**: A analise contem dados pessoais do perfil LinkedIn. O servidor faz bind apenas em `127.0.0.1`, nunca em `0.0.0.0`.

## Code Conventions

- **Naming**: snake_case para arquivos Python, funcoes e variaveis. PascalCase para Pydantic models e componentes React. UPPER_SNAKE_CASE para constantes.
- **Error handling**: Erros user-facing vao por `click.echo` com `err=True` e `sys.exit(1)`. Nunca expor tracebacks raw ou API keys ao usuario.
- **Async pattern**: Metodos dos agents sao async. O CLI usa `asyncio.run()` para fazer ponte entre comandos sync do Click e chamadas async.
- **Imports**: Standard library primeiro, third-party segundo, local terceiro. Uma linha em branco entre grupos.
- **Type hints**: Todas as assinaturas de funcao devem ter type hints. Usar `from __future__ import annotations` no topo de cada arquivo Python.
- **Docstrings**: Google-style em todas as funcoes e classes publicas.

## Important Constraints

- **Nunca logar API key**: Nunca printar ou logar a OpenRouter API key, mesmo parcialmente. Se um erro contiver a key, sanitizar antes de exibir.
- **Nunca cross-reference entre empresas**: O agent de analise NUNCA deve cruzar dados entre diferentes empresas na secao de experiencia. Cada experiencia e analisada independentemente.
- **Validar todos os outputs LLM**: Toda resposta de LLM deve ser validada contra Pydantic models antes de uso. Se a validacao falhar, mostrar mensagem clara e pedir retry.
- **Output dir deve existir**: Criar `output/` com `mkdir(exist_ok=True)` antes de escrever qualquer arquivo.
- **React offline**: O app React deve funcionar totalmente offline apos carregar o `analysis_result.json`. Zero chamadas externas do browser.
- **Strip markdown fences**: Respostas LLM podem vir com code fences markdown. Sempre tentar strip antes de parsear JSON.
- **Retry com backoff**: Retry automatico em erros transientes (429, 502, 503, 504) com backoff exponencial. Nunca retry em 401, 400, 404.
- **Porta segura**: Porta do servidor entre 1024-65535, default 3000. Tratar porta em uso gracefully.

## Project Structure

```
linkedin-optimizer/
├── main.py                 # CLI entry point (init, analyze, serve)
├── config.py               # Settings com Pydantic (carrega .env)
├── clients/
│   └── openrouter.py       # Client HTTP async compartilhado
├── agents/
│   ├── questionnaire_generator.py
│   ├── keyword_researcher.py
│   └── profile_analyzer.py
├── models/
│   ├── questionnaire.py    # QuestionnaireInput, Context, Profile, etc.
│   ├── keywords.py         # KeywordResearchOutput, MarketKeywords
│   ├── analysis.py         # AnalysisResult, Scores, Section, Action
│   └── reanalysis.py       # ReAnalysisInput, ChangeMade
├── parsers/
│   ├── questionnaire_parser.py
│   └── input_detector.py
├── prompts/
│   ├── keyword_research.py
│   ├── profile_analysis.py
│   ├── reanalysis_prompts.py
│   └── system_prompts.py
├── server/
│   └── app.py              # Starlette ASGI app
├── templates/
│   └── questionnaire_template.md
├── web/                    # React app (CDN, sem build)
│   ├── index.html
│   ├── app.jsx
│   ├── components/
│   └── styles/
├── tests/
│   ├── fixtures/
│   └── test_*.py
└── output/                 # Gitignored — arquivos gerados
```
