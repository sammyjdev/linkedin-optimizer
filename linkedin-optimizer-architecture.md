# LinkedIn Profile Optimizer — Arquitetura Técnica

## Visão Geral

Sistema CLI + Web para análise e otimização de perfis LinkedIn usando agentes LLM com BYOK (Bring Your Own Key).

```
┌─────────────────────────────────────────────────────────────┐
│                        FLUXO COMPLETO                       │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  1. python main.py --init                                   │
│     └─► Gera questionnaire.md (pessoa preenche)             │
│                                                             │
│  2. python main.py --analyze questionnaire_filled.md        │
│     ├─► Agent OpenRouter (Perplexity): busca keywords       │
│     ├─► Agent OpenRouter (Claude): analisa perfil → JSON    │
│     └─► Salva analysis_result.json                          │
│                                                             │
│  3. python main.py --serve                                  │
│     └─► Sobe servidor local com app React                   │
│         ├─► Lê analysis_result.json                         │
│         ├─► Renderiza checklist interativo                   │
│         ├─► Pessoa marca itens + cola perfil atualizado      │
│         └─► Exporta novo .md/.txt/.json para re-análise     │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## Estrutura do Projeto

```
linkedin-optimizer/
├── main.py                          # CLI entry point (--init, --analyze, --serve)
├── config.py                        # BYOK — carrega .env
├── .env.example                     # Template de API keys
│
├── agents/
│   ├── __init__.py
│   ├── questionnaire_generator.py   # Gera questionário personalizado
│   ├── keyword_researcher.py        # Agent OpenRouter — keywords de mercado
│   └── profile_analyzer.py          # Agent OpenRouter — análise completa → JSON
│
├── prompts/
│   ├── keyword_research.py          # Prompt pro Perplexity
│   ├── profile_analysis.py          # Prompt v4.2 adaptado pra JSON output
│   └── system_prompts.py            # System prompts compartilhados
│
├── templates/
│   └── questionnaire_template.md    # Template do questionário
│
├── web/                             # App React (pré-buildado)
│   ├── index.html                   # Entry point
│   ├── app.jsx                      # Componente principal
│   ├── components/
│   │   ├── ScoreBoard.jsx           # Score atual vs projetado
│   │   ├── SectionAnalysis.jsx      # Análise por seção (✅❌🔧🧠)
│   │   ├── ChecklistItem.jsx        # Item individual com checkbox + campo de texto
│   │   ├── BooleanSimulation.jsx    # Tabela de simulação de buscas
│   │   ├── KeywordCloud.jsx         # Visualização de keywords do mercado
│   │   ├── BeforeAfter.jsx          # Comparação antes/depois por seção
│   │   ├── ExportModal.jsx          # Modal de exportação (.md/.txt/.json)
│   │   └── ProgressBar.jsx          # Barra de progresso geral
│   └── styles/
│       └── main.css                 # Estilos (Tailwind ou vanilla)
│
├── output/                          # Pasta de outputs (gitignored)
│   ├── questionnaire.md             # Gerado pelo --init
│   ├── analysis_result.json         # Gerado pelo --analyze
│   └── re-analysis_input.json       # Gerado pelo export do React
│
├── requirements.txt
└── README.md
```

---

## Schemas de Dados

### 1. Questionnaire Input (questionnaire_filled.md → parsed para JSON)

```json
{
  "context": {
    "focus": "Full Stack",
    "target_role": "Senior Software Engineer",
    "target_level": "Senior",
    "primary_stack": ["Java", "Spring Boot", "AWS"],
    "secondary_stack": ["Kubernetes", "Kafka", "PostgreSQL"],
    "physical_location": "João Pessoa, Brazil",
    "open_to_work_locations": [
      "United States",
      "Canada",
      "Brazil",
      "Latin America"
    ],
    "open_to_work_titles": [
      "Senior Software Engineer",
      "Full Stack Engineer",
      "Back End Engineer"
    ],
    "open_to_work_visibility": "Recruiters Only",
    "employment_types": ["Full-time", "Contract"],
    "start_date": "Immediately",
    "location_type": "Remote",
    "work_model": "100% remote, contractor B2B",
    "visa_sponsorship": false,
    "timezone": "BRT (UTC-3), EST-aligned",
    "profile_language": "English",
    "linkedin_premium": false,
    "connections": "500+",
    "activity_frequency": "3-4 posts/month"
  },
  "profile": {
    "headline": "Senior Software Engineer | Spring Boot | Kafka | AWS | Microservices",
    "banner_description": "Java · Backend Systems · Distributed Architecture · Cloud",
    "about": "Full about text here...",
    "experiences": [
      {
        "company": "Avangrid",
        "title": "Senior Java Backend Engineer | Spring Boot, Microservices, Cloud",
        "type": "Full-time",
        "period": "Jun 2025 - Present",
        "location": "United States · Remote",
        "description": "Full description with bullets..."
      }
    ],
    "skills": ["Java", "Spring Boot", "AWS", "Kubernetes", "Apache Kafka"],
    "featured": [
      "Post: Architecture Patterns article",
      "Post: Backend Engineers humor"
    ],
    "certifications": [
      {
        "name": "EF SET C2",
        "issuer": "EF SET",
        "date": "Feb 2025",
        "expired": false
      }
    ],
    "recommendations": [
      {
        "author": "Danilo Queiroz",
        "role": "Senior Software Engineer",
        "relationship": "studied together",
        "language": "English",
        "summary": "Mentions Java, Spring Boot, microservices, collaborative"
      }
    ],
    "education": "Bachelor's, Computer Science, Faculdade Internacional Da Paraiba, 2018-2022",
    "profile_url": "linkedin.com/in/sammyjdev",
    "has_photo": true,
    "has_blue_check": true
  },
  "reference_jds": ["Optional: paste 1-3 job descriptions of roles you want"]
}
```

### 2. Perplexity Keywords Output

```json
{
  "focus": "Full Stack",
  "target_role": "Senior Software Engineer",
  "market_keywords": {
    "high_demand": [
      "Java",
      "Spring Boot",
      "React",
      "AWS",
      "Kubernetes",
      "Microservices"
    ],
    "emerging": ["AI/ML integration", "Platform Engineering", "Event-Driven"],
    "certifications_valued": ["AWS SAA", "CKA", "Oracle Java"],
    "title_variations": [
      "Senior Software Engineer",
      "Full Stack Engineer",
      "Software Developer",
      "Full-stack Developer",
      "Staff Engineer"
    ],
    "salary_keywords": [
      "distributed systems",
      "microservices",
      "cloud architecture"
    ],
    "boolean_searches_common": [
      "\"Java\" AND \"Spring Boot\" AND \"Senior\"",
      "\"Full Stack\" AND \"React\" AND \"AWS\"",
      "\"Software Engineer\" AND \"Microservices\" AND \"Kafka\""
    ]
  },
  "competitor_analysis": {
    "avg_skills_count": 35,
    "avg_about_length": 1800,
    "common_featured_items": [
      "technical articles",
      "github repos",
      "case studies"
    ],
    "top_certifications": ["AWS SAA", "Oracle Java", "Kubernetes CKA"]
  }
}
```

### 3. Opus Analysis Output (analysis_result.json)

```json
{
  "metadata": {
    "analyzed_at": "2026-04-04T21:00:00Z",
    "prompt_version": "4.2",
    "model": "anthropic/claude-opus-4-6",
    "provider": "openrouter"
  },
  "scores": {
    "current_total": 72,
    "projected_total": 88,
    "breakdown": {
      "location_filters": { "score": 10, "max": 15, "notes": "..." },
      "headline": { "score": 12, "max": 15, "notes": "..." },
      "about": { "score": 15, "max": 20, "notes": "..." },
      "experiences": { "score": 17, "max": 25, "notes": "..." },
      "skills": { "score": 8, "max": 10, "notes": "..." },
      "trust_signals": { "score": 10, "max": 15, "notes": "..." }
    }
  },
  "sections": [
    {
      "id": "location_filters",
      "title": "Conflitos de Localização e Filtros de Recrutamento",
      "optimized": ["List of things working well"],
      "weak": ["List of problems"],
      "actions": [
        {
          "id": "action_1",
          "description": "Adicionar Brazil nas localidades do Open to Work",
          "exact_text": null,
          "config_change": "Open to Work → Locations → Add: Brazil, Latin America",
          "priority": "high",
          "time_estimate": "2 min",
          "impact": "Aparecer no filtro LATAM remote"
        }
      ],
      "algorithmic_reason": "Explanation of why this matters..."
    },
    {
      "id": "headline",
      "title": "Headline e Densidade de Palavras-Chave",
      "optimized": [],
      "weak": [],
      "actions": [
        {
          "id": "action_2",
          "description": "Trocar headline",
          "exact_text": "Senior Software Engineer | Spring Boot | Kafka | AWS | Microservices",
          "config_change": null,
          "priority": "high",
          "time_estimate": "2 min",
          "impact": "Cobrir top 5 termos mais buscados"
        }
      ],
      "algorithmic_reason": "..."
    }
  ],
  "boolean_simulation": [
    {
      "query": "\"Java\" AND \"Spring Boot\" AND \"Senior\"",
      "found": true,
      "reason": "Terms present in headline, about, skills"
    },
    {
      "query": "\"Backend Engineer\" AND \"AWS\" AND \"Kafka\"",
      "found": false,
      "reason": "\"Backend Engineer\" not in headline or title"
    }
  ],
  "top3_actions": [
    {
      "rank": 1,
      "action": "Corrigir Headline",
      "time": "2 min",
      "impact": "+8 pontos"
    },
    {
      "rank": 2,
      "action": "Reescrever About",
      "time": "10 min",
      "impact": "+5 pontos"
    },
    {
      "rank": 3,
      "action": "Reordenar Skills",
      "time": "15 min",
      "impact": "+3 pontos"
    }
  ],
  "market_keywords": {
    "present_in_profile": ["Java", "Spring Boot", "AWS"],
    "missing_high_value": ["Kafka", "Kubernetes", "PostgreSQL"],
    "recommended_additions": ["System Design", "Clean Architecture"]
  }
}
```

---

## Detalhes dos Agents

### Agent 1: OpenRouter Perplexity (Keyword Research)

**Input:** focus, target_role, primary_stack, reference_jds
**API:** OpenRouter API (modelo: perplexity/sonar-pro ou similar)
**Output:** market_keywords JSON

**Prompt resumido:**

```
Pesquise as keywords mais buscadas por recrutadores em {ano} para a posição
{target_role} com foco em {focus}. Inclua:
1. Top 20 hard skills mais demandadas
2. Variações de título de cargo que recrutadores buscam
3. Certificações mais valorizadas pelo mercado
4. 5 buscas booleanas comuns que recrutadores fariam
5. Keywords emergentes/trending
Retorne APENAS JSON, sem markdown.
```

### Agent 2: OpenRouter Claude (Profile Analysis)

**Input:** questionnaire JSON + market_keywords JSON
**API:** OpenRouter API (modelo: anthropic/claude-opus-4-6 ou similar)
**Output:** analysis_result JSON

**Prompt:** Prompt v4.2 adaptado para retornar JSON estruturado ao invés de markdown.

**System prompt inclui:**

- O schema exato do JSON esperado
- As regras do algoritmo do LinkedIn
- Os anti-padrões
- Instrução explícita de NÃO cruzar dados entre empresas
- Instrução de usar as market_keywords do Perplexity como referência

---

## App React — Componentes

### Fluxo da UI

```
┌────────────────────────────────────────────┐
│  Header: "LinkedIn Profile Optimizer"      │
│  Score: 72/100 ──────► 88/100 (projetado)  │
│  Progress: ████████░░░░ 45% completo       │
├────────────────────────────────────────────┤
│                                            │
│  [Tab: Análise] [Tab: Keywords] [Tab: Sim] │
│                                            │
│  ┌──── Seção 1: Localização ────────────┐  │
│  │ ✅ O que está otimizado:             │  │
│  │   • Item 1                           │  │
│  │   • Item 2                           │  │
│  │                                      │  │
│  │ ❌ O que está fraco:                 │  │
│  │   • Item 1                           │  │
│  │                                      │  │
│  │ 🔧 Ações:                           │  │
│  │   □ Ação 1 (2 min) [HIGH]           │  │
│  │     Texto exato: "..."               │  │
│  │     ┌─────────────────────────────┐  │  │
│  │     │ Cole aqui como ficou:       │  │  │
│  │     │ [textarea]                  │  │  │
│  │     └─────────────────────────────┘  │  │
│  │                                      │  │
│  │   ☑ Ação 2 (5 min) [MEDIUM] ✓ done │  │
│  │     Antes: "texto antigo"            │  │
│  │     Depois: "texto que colou"        │  │
│  │                                      │  │
│  │ 🧠 Razão Algorítmica:              │  │
│  │   Explicação...                      │  │
│  └──────────────────────────────────────┘  │
│                                            │
│  [Repetir para seções 2-6]                 │
│                                            │
│  ┌──── Top 3 Ações Prioritárias ────────┐  │
│  │ 1. Headline (2 min) → +8 pts        │  │
│  │ 2. About (10 min) → +5 pts          │  │
│  │ 3. Skills (15 min) → +3 pts         │  │
│  └──────────────────────────────────────┘  │
│                                            │
├────────────────────────────────────────────┤
│  [Tab: Keywords]                           │
│  ┌──────────────────────────────────────┐  │
│  │ ✅ No seu perfil: Java, Spring Boot  │  │
│  │ ❌ Faltando (alto valor): Kafka, K8s │  │
│  │ 💡 Recomendado: System Design, ...   │  │
│  └──────────────────────────────────────┘  │
│                                            │
├────────────────────────────────────────────┤
│  [Tab: Simulação de Buscas]                │
│  ┌──────────────────────────────────────┐  │
│  │ Query                    | Found?    │  │
│  │ "Java" AND "Senior"     | ✅        │  │
│  │ "Kafka" AND "Backend"   | ❌        │  │
│  └──────────────────────────────────────┘  │
│                                            │
├────────────────────────────────────────────┤
│ [Todas as caixas marcadas?]                │
│                                            │
│  ┌──────────────────────────────────────┐  │
│  │ 🔄 Gerar arquivo para re-análise    │  │
│  │                                      │  │
│  │ Formato: (•) JSON  ( ) Markdown      │  │
│  │          ( ) Text                    │  │
│  │                                      │  │
│  │ [📥 Exportar para Re-análise]        │  │
│  └──────────────────────────────────────┘  │
│                                            │
└────────────────────────────────────────────┘
```

### Export para Re-análise

Quando TODAS as checkboxes estão marcadas, o botão de export fica ativo.
O JSON exportado contém:

```json
{
  "type": "re-analysis",
  "previous_score": 72,
  "previous_analysis_date": "2026-04-04T21:00:00Z",
  "updated_profile": {
    "headline": "texto que a pessoa colou",
    "about": "texto que a pessoa colou",
    "experiences": [...],
    "skills": [...],
    "open_to_work": {...}
  },
  "changes_made": [
    {
      "action_id": "action_1",
      "section": "headline",
      "before": "texto antigo",
      "after": "texto novo que colou",
      "completed": true
    }
  ],
  "context": { /* mesmo contexto original */ }
}
```

Este arquivo pode ser passado como input no `--analyze` novamente:

```bash
python main.py --analyze output/re-analysis_input.json
```

O Opus recebe o contexto anterior + as mudanças feitas e gera uma nova análise comparativa.

---

## Tech Stack do Projeto

**Backend (Python):**

- Python 3.11+
- `httpx` — chamadas HTTP async para APIs
- `click` — CLI
- `python-dotenv` — BYOK
- `pydantic` — validação de schemas JSON
- `uvicorn` — servir o app React localmente

**Frontend (React):**

- React 18 (standalone, sem framework)
- Tailwind CSS (CDN)
- Vite ou build estático pré-compilado
- Zero dependências externas no runtime

**APIs (BYOK):**

- OpenRouter API (perplexity/sonar-pro): keyword research
- OpenRouter API (anthropic/claude-opus-4-6): análise de perfil

---

## .env.example

```bash
# OpenRouter API Key (https://openrouter.ai)
OPENROUTER_API_KEY=sk-or-xxxxxxxxxxxx

# Models via OpenRouter
KEYWORD_RESEARCH_MODEL=perplexity/sonar-pro
PROFILE_ANALYSIS_MODEL=anthropic/claude-opus-4-6

# Optional: Server port for React app
PORT=3000
```

---

## Comandos CLI

```bash
# Instalar
pip install -r requirements.txt

# 1. Gerar questionário
python main.py --init
# → Cria output/questionnaire.md

# 2. Analisar perfil preenchido
python main.py --analyze output/questionnaire_filled.md
# → Cria output/analysis_result.json

# 3. Abrir dashboard interativo
python main.py --serve
# → Abre http://localhost:3000 com o React app

# 4. Re-analisar após mudanças
python main.py --analyze output/re-analysis_input.json
# → Atualiza output/analysis_result.json com análise comparativa
```

---

## Plano de Implementação

### Grafo de Dependências

```
Fase 1 (Scaffolding)
  ├─► Fase 2 (Questionário)  ─────────────────────────────────────┐
  └─► Fase 3 (OpenRouter Client) ──┐                              │
                                    ├─► Fase 4 (Keyword Agent)     │
                                    ├─► Fase 5 (Analysis Agent) ───┤
                                    │                              │
                                    └──────────────────────────────┴─► Fase 6 (Orquestração)
                                                                          │
Fase 7 (React Dashboard) ◄───────────────────────────────────────────────┘
  └─► Fase 8 (Servidor)
        └─► Fase 9 (Re-análise)
              └─► Fase 10 (Testes + Polish)

Paralelizáveis: Fases 2∥3, Fases 4∥5
```

### Resumo das Fases

| Fase | Nome | Depende de | Arquivos Principais |
|------|------|-----------|-------------------|
| 1 | Scaffolding | — | `config.py`, `main.py`, `requirements.txt`, `.env.example`, `.gitignore` |
| 2 | Questionário | 1 | `templates/questionnaire_template.md`, `agents/questionnaire_generator.py`, `models/questionnaire.py`, `parsers/questionnaire_parser.py` |
| 3 | OpenRouter Client | 1 | `clients/openrouter.py` |
| 4 | Agent Keyword Research | 3 | `agents/keyword_researcher.py`, `models/keywords.py`, `prompts/keyword_research.py` |
| 5 | Agent Profile Analysis | 3 | `agents/profile_analyzer.py`, `models/analysis.py`, `prompts/profile_analysis.py`, `prompts/system_prompts.py` |
| 6 | Orquestração --analyze | 2, 4, 5 | `main.py` (comando analyze), `parsers/input_detector.py` |
| 7 | React Dashboard | 5 (schemas) | `web/index.html`, `web/app.jsx`, `web/components/*.jsx`, `web/styles/main.css` |
| 8 | Servidor --serve | 7 | `server/app.py`, `main.py` (comando serve) |
| 9 | Fluxo Re-análise | 6, 8 | `models/reanalysis.py`, `prompts/reanalysis_prompts.py` |
| 10 | Testes e Polish | Todas | `tests/**`, `README.md` |

---

### Fase 1: Scaffolding do Projeto

**Objetivo:** CLI funcional com `--help`, config carregando `.env`, estrutura de diretórios criada.

**Arquivos a criar:**

```
linkedin-optimizer/
├── main.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── agents/__init__.py
├── clients/__init__.py
├── models/__init__.py
├── parsers/__init__.py
├── prompts/__init__.py
├── server/__init__.py
├── templates/.gitkeep
├── output/.gitkeep
├── tests/__init__.py
└── tests/conftest.py
```

**requirements.txt:**

```
httpx>=0.27,<1.0
click>=8.1,<9.0
python-dotenv>=1.0,<2.0
pydantic>=2.6,<3.0
pydantic-settings>=2.2,<3.0
uvicorn>=0.29,<1.0
starlette>=0.37,<1.0
pytest>=8.0,<9.0
pytest-asyncio>=0.23,<1.0
respx>=0.21,<1.0
```

**.gitignore:**

```
output/
!output/.gitkeep
.env
__pycache__/
*.pyc
.venv/
.pytest_cache/
node_modules/
dist/
```

**config.py — Settings com Pydantic:**

```python
from __future__ import annotations

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openrouter_api_key: str = Field(..., min_length=10)
    keyword_research_model: str = Field(default="perplexity/sonar-pro")
    profile_analysis_model: str = Field(default="anthropic/claude-opus-4-6")
    port: int = Field(default=3000, ge=1024, le=65535)
    openrouter_base_url: str = Field(default="https://openrouter.ai/api/v1")
    request_timeout: int = Field(default=120, ge=10, le=300)
    max_retries: int = Field(default=3, ge=0, le=10)

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    @field_validator("openrouter_api_key")
    @classmethod
    def validate_api_key_format(cls, v: str) -> str:
        if not v.startswith("sk-or-"):
            raise ValueError("OpenRouter API key must start with 'sk-or-'")
        return v


def get_settings() -> Settings:
    """Load and validate settings. Raises clear error on missing/invalid config."""
    try:
        return Settings()
    except Exception as e:
        msg = str(e)
        if "sk-or-" in msg:
            msg = "Invalid API key configuration"
        raise SystemExit(f"Configuration error: {msg}")
```

**main.py — CLI skeleton com Click:**

```python
from __future__ import annotations

import asyncio
from pathlib import Path

import click

from config import get_settings


@click.group(invoke_without_command=True)
@click.pass_context
def cli(ctx: click.Context) -> None:
    """LinkedIn Profile Optimizer — Analyze and optimize your LinkedIn profile."""
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@cli.command()
def init() -> None:
    """Generate a questionnaire template for profile analysis."""
    click.echo("TODO: Implement init command")


@cli.command()
@click.argument("input_file", type=click.Path(exists=True))
def analyze(input_file: str) -> None:
    """Analyze a filled questionnaire or re-analysis input."""
    click.echo(f"TODO: Implement analyze command for {input_file}")


@cli.command()
def serve() -> None:
    """Start the interactive dashboard server."""
    click.echo("TODO: Implement serve command")


if __name__ == "__main__":
    cli()
```

**Milestone:** `python main.py --help` imprime ajuda. `python main.py init` sem `.env` imprime: `"Configuration error: OPENROUTER_API_KEY not set. Copy .env.example to .env and add your key."`

---

### Fase 2: Geração de Questionário

**Objetivo:** `python main.py init` gera `output/questionnaire.md` a partir do template.

**Arquivos a criar:**
- `templates/questionnaire_template.md`
- `agents/questionnaire_generator.py`
- `models/questionnaire.py`
- `parsers/questionnaire_parser.py`

**models/questionnaire.py — Pydantic models:**

```python
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Context(BaseModel):
    focus: str = Field(..., min_length=2, max_length=100)
    target_role: str = Field(..., min_length=2, max_length=100)
    target_level: str = Field(..., min_length=2, max_length=50)
    primary_stack: list[str] = Field(..., min_length=1, max_length=20)
    secondary_stack: list[str] = Field(default_factory=list, max_length=20)
    physical_location: str = Field(..., min_length=2, max_length=200)
    open_to_work_locations: list[str] = Field(..., min_length=1)
    open_to_work_titles: list[str] = Field(..., min_length=1)
    open_to_work_visibility: Literal["Recruiters Only", "All LinkedIn Members"]
    employment_types: list[str] = Field(..., min_length=1)
    start_date: str = Field(..., min_length=1)
    location_type: Literal["Remote", "Hybrid", "On-site"]
    work_model: str = Field(..., min_length=2)
    visa_sponsorship: bool
    timezone: str = Field(..., min_length=2)
    profile_language: str = Field(default="English")
    linkedin_premium: bool = Field(default=False)
    connections: str = Field(default="500+")
    activity_frequency: str = Field(default="")


class Experience(BaseModel):
    company: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    type: str = Field(default="Full-time")
    period: str = Field(..., min_length=1)
    location: str = Field(default="")
    description: str = Field(default="")


class Certification(BaseModel):
    name: str = Field(..., min_length=1)
    issuer: str = Field(default="")
    date: str = Field(default="")
    expired: bool = Field(default=False)


class Recommendation(BaseModel):
    author: str = Field(..., min_length=1)
    role: str = Field(default="")
    relationship: str = Field(default="")
    language: str = Field(default="English")
    summary: str = Field(default="")


class Profile(BaseModel):
    headline: str = Field(..., min_length=5, max_length=220)
    banner_description: str = Field(default="")
    about: str = Field(default="", max_length=5000)
    experiences: list[Experience] = Field(..., min_length=1)
    skills: list[str] = Field(..., min_length=1, max_length=50)
    featured: list[str] = Field(default_factory=list)
    certifications: list[Certification] = Field(default_factory=list)
    recommendations: list[Recommendation] = Field(default_factory=list)
    education: str = Field(default="")
    profile_url: str = Field(default="")
    has_photo: bool = Field(default=False)
    has_blue_check: bool = Field(default=False)


class QuestionnaireInput(BaseModel):
    context: Context
    profile: Profile
    reference_jds: list[str] = Field(default_factory=list, max_length=5)
```

**parsers/questionnaire_parser.py:**
- Detecta formato por extensão: `.md` → parse markdown, `.json` → parse JSON direto
- Para `.md`: extrai valores usando headers de seção e bullets com regex
- Para `.json`: `QuestionnaireInput.model_validate_json()`
- Se campo obrigatório estiver faltando: `"Missing required field: context.target_role"`
- Truncar `reference_jds` com aviso se > 5000 chars cada

**agents/questionnaire_generator.py:**
- Lê `templates/questionnaire_template.md`
- Cria `output/` se não existir
- Escreve `output/questionnaire.md`
- Imprime caminho do arquivo criado

**Milestone:** `python main.py init` cria `output/questionnaire.md`. Preencher manualmente e parsear produz um `QuestionnaireInput` válido.

---

### Fase 3: OpenRouter Client

**Objetivo:** Client HTTP async compartilhado com retry, rate limiting e extração de JSON.

**Arquivo a criar:** `clients/openrouter.py`

**Exceções customizadas:**

```python
class OpenRouterError(Exception):
    """Base exception for OpenRouter API errors."""

class AuthenticationError(OpenRouterError):
    """401 — API key inválida."""

class RateLimitError(OpenRouterError):
    """429 — Rate limit excedido após todas as retries."""

class ModelUnavailableError(OpenRouterError):
    """502/503 — Modelo temporariamente indisponível."""

class InsufficientCreditsError(OpenRouterError):
    """402 — Créditos insuficientes no OpenRouter."""

class InvalidResponseError(OpenRouterError):
    """Resposta do LLM não é JSON válido."""
```

**Classe principal:**

```python
class OpenRouterClient:
    BASE_URL = "https://openrouter.ai/api/v1"

    def __init__(self, settings: Settings) -> None:
        self._api_key = settings.openrouter_api_key
        self._timeout = httpx.Timeout(
            timeout=150.0,
            connect=10.0,
            read=float(settings.request_timeout),
        )
        self._max_retries = settings.max_retries
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> OpenRouterClient:
        self._client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/linkedin-optimizer",
                "X-Title": "LinkedIn Profile Optimizer",
            },
            timeout=self._timeout,
        )
        return self

    async def __aexit__(self, *args: object) -> None:
        if self._client:
            await self._client.aclose()

    async def chat_completion(
        self,
        model: str,
        messages: list[dict[str, str]],
        max_tokens: int = 4096,
        temperature: float = 0.3,
        response_format: dict | None = None,
    ) -> dict:
        """Envia request e retorna JSON parseado do content."""
        body: dict = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        if response_format:
            body["response_format"] = response_format

        response = await self._send_with_retry(body)
        content = response.json()["choices"][0]["message"]["content"]
        return self._extract_json_from_response(content)

    async def _send_with_retry(self, body: dict) -> httpx.Response:
        """Retry com backoff exponencial em erros transientes."""
        last_error: Exception | None = None

        for attempt in range(self._max_retries + 1):
            try:
                response = await self._client.post(
                    "/chat/completions", json=body
                )

                if response.status_code == 200:
                    return response

                # Erros sem retry
                if response.status_code == 401:
                    raise AuthenticationError(
                        "Invalid API key. Check OPENROUTER_API_KEY in .env"
                    )
                if response.status_code == 402:
                    raise InsufficientCreditsError(
                        "Insufficient OpenRouter credits. Add credits at openrouter.ai"
                    )
                if response.status_code == 400:
                    raise OpenRouterError(
                        f"Bad request: {response.text[:200]}"
                    )
                if response.status_code == 404:
                    raise OpenRouterError(
                        f"Model not found: {body.get('model')}"
                    )

                # Erros com retry (429, 502, 503, 504)
                if response.status_code in (429, 502, 503, 504):
                    wait = self._get_wait_time(response, attempt)
                    last_error = OpenRouterError(
                        f"HTTP {response.status_code}"
                    )
                    if attempt < self._max_retries:
                        await asyncio.sleep(wait)
                        continue

            except httpx.TimeoutException:
                last_error = OpenRouterError("Request timed out")
                if attempt < self._max_retries:
                    await asyncio.sleep(2**attempt)
                    continue

        if isinstance(last_error, OpenRouterError) and "429" in str(last_error):
            raise RateLimitError(
                "Rate limit exceeded. Wait a moment and try again."
            )
        raise ModelUnavailableError(
            f"Model temporarily unavailable after {self._max_retries} retries."
        )

    @staticmethod
    def _get_wait_time(response: httpx.Response, attempt: int) -> float:
        """Calcula tempo de espera: Retry-After header ou backoff exponencial."""
        retry_after = response.headers.get("Retry-After")
        if retry_after:
            try:
                return float(retry_after)
            except ValueError:
                pass
        return float(2**attempt)  # 1s, 2s, 4s

    @staticmethod
    def _extract_json_from_response(content: str) -> dict:
        """Extrai JSON do content, removendo code fences se necessário."""
        import json
        import re

        # Tentativa 1: JSON direto
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass

        # Tentativa 2: Strip markdown code fences
        match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", content)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        raise InvalidResponseError(
            f"Could not extract JSON from response: {content[:200]}..."
        )
```

**Token budgets (constantes):**

```python
TOKEN_BUDGETS = {
    "keyword_research": {"max_tokens": 4096, "temperature": 0.3},
    "profile_analysis": {"max_tokens": 8192, "temperature": 0.2},
}
```

**Milestone:** Teste unitário com `respx` demonstra: request ok, retry em 429 com backoff, extração de JSON de code fence.

---

### Fase 4: Agent Keyword Research

**Objetivo:** Agent que chama Perplexity via OpenRouter e retorna `KeywordResearchOutput` validado.

**Arquivos a criar:**
- `models/keywords.py`
- `prompts/keyword_research.py`
- `agents/keyword_researcher.py`

**models/keywords.py:**

```python
from __future__ import annotations

from pydantic import BaseModel, Field


class MarketKeywords(BaseModel):
    high_demand: list[str] = Field(..., min_length=5, max_length=30)
    emerging: list[str] = Field(default_factory=list, max_length=15)
    certifications_valued: list[str] = Field(default_factory=list, max_length=10)
    title_variations: list[str] = Field(..., min_length=2, max_length=15)
    salary_keywords: list[str] = Field(default_factory=list, max_length=10)
    boolean_searches_common: list[str] = Field(..., min_length=3, max_length=10)


class CompetitorAnalysis(BaseModel):
    avg_skills_count: int = Field(..., ge=0, le=100)
    avg_about_length: int = Field(..., ge=0, le=10000)
    common_featured_items: list[str] = Field(default_factory=list)
    top_certifications: list[str] = Field(default_factory=list)


class KeywordResearchOutput(BaseModel):
    focus: str
    target_role: str
    market_keywords: MarketKeywords
    competitor_analysis: CompetitorAnalysis
```

**prompts/keyword_research.py:**

```python
from datetime import datetime

KEYWORD_RESEARCH_PROMPT = """
Pesquise as keywords mais buscadas por recrutadores em {year} para a posição
"{target_role}" com foco em "{focus}".

Stack principal do candidato: {primary_stack}

{reference_jds_section}

Inclua na sua pesquisa:
1. Top 20 hard skills mais demandadas para esta posição
2. Variações de título de cargo que recrutadores usam nas buscas
3. Certificações mais valorizadas pelo mercado
4. 5-8 buscas booleanas comuns que recrutadores fariam no LinkedIn
5. Keywords emergentes/trending no mercado atual
6. Análise competitiva: média de skills, tamanho do About, items em Featured

Retorne APENAS JSON válido, sem markdown, sem explicação. Use exatamente este schema:

{{
  "focus": "string",
  "target_role": "string",
  "market_keywords": {{
    "high_demand": ["string"],
    "emerging": ["string"],
    "certifications_valued": ["string"],
    "title_variations": ["string"],
    "salary_keywords": ["string"],
    "boolean_searches_common": ["string — formato: \\"term\\" AND \\"term\\""]
  }},
  "competitor_analysis": {{
    "avg_skills_count": number,
    "avg_about_length": number,
    "common_featured_items": ["string"],
    "top_certifications": ["string"]
  }}
}}
"""


def build_keyword_research_prompt(
    focus: str,
    target_role: str,
    primary_stack: list[str],
    reference_jds: list[str] | None = None,
) -> str:
    jds_section = ""
    if reference_jds:
        jds_text = "\n\n---\n\n".join(reference_jds[:3])
        jds_section = f"Job descriptions de referência para considerar:\n{jds_text}"

    return KEYWORD_RESEARCH_PROMPT.format(
        year=datetime.now().year,
        target_role=target_role,
        focus=focus,
        primary_stack=", ".join(primary_stack),
        reference_jds_section=jds_section,
    )
```

**agents/keyword_researcher.py:**

```python
class KeywordResearcher:
    def __init__(self, client: OpenRouterClient, model: str) -> None:
        self._client = client
        self._model = model

    async def research(
        self,
        context: Context,
        reference_jds: list[str] | None = None,
    ) -> KeywordResearchOutput:
        prompt = build_keyword_research_prompt(
            focus=context.focus,
            target_role=context.target_role,
            primary_stack=context.primary_stack,
            reference_jds=reference_jds,
        )
        messages = [{"role": "user", "content": prompt}]

        raw = await self._client.chat_completion(
            model=self._model,
            messages=messages,
            max_tokens=4096,
            temperature=0.3,
        )

        try:
            return KeywordResearchOutput.model_validate(raw)
        except ValidationError as e:
            raise InvalidResponseError(
                f"Keyword research returned invalid data: {e.error_count()} errors. "
                "Please try again."
            )
```

**Guardrails:**
- Se `reference_jds` tiver itens > 5000 chars, truncar com warning no CLI
- Prompt usa double braces `{{` `}}` para escapar do `.format()`
- Perplexity não suporta `response_format`, então dependemos do prompt para JSON

**Milestone:** Teste com mock do OpenRouter confirma `KeywordResearchOutput` válido.

---

### Fase 5: Agent Profile Analysis

**Objetivo:** Agent que chama Claude via OpenRouter e retorna `AnalysisResult` validado.

**Arquivos a criar:**
- `models/analysis.py`
- `prompts/profile_analysis.py`
- `prompts/system_prompts.py`
- `agents/profile_analyzer.py`

**models/analysis.py:**

```python
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator


class Metadata(BaseModel):
    analyzed_at: str  # ISO 8601
    prompt_version: str = Field(default="4.2")
    model: str
    provider: Literal["openrouter"] = "openrouter"


class ScoreBreakdownItem(BaseModel):
    score: int = Field(..., ge=0)
    max: int = Field(..., ge=1)
    notes: str = Field(default="")

    @model_validator(mode="after")
    def score_le_max(self) -> ScoreBreakdownItem:
        if self.score > self.max:
            raise ValueError(
                f"score ({self.score}) cannot exceed max ({self.max})"
            )
        return self


class Scores(BaseModel):
    current_total: int = Field(..., ge=0, le=100)
    projected_total: int = Field(..., ge=0, le=100)
    breakdown: dict[str, ScoreBreakdownItem]

    @model_validator(mode="after")
    def projected_gte_current(self) -> Scores:
        if self.projected_total < self.current_total:
            raise ValueError(
                "projected_total must be >= current_total"
            )
        return self

    @model_validator(mode="after")
    def breakdown_sums_to_current(self) -> Scores:
        total = sum(item.score for item in self.breakdown.values())
        if total != self.current_total:
            raise ValueError(
                f"breakdown scores sum ({total}) != current_total "
                f"({self.current_total})"
            )
        return self


class Action(BaseModel):
    id: str = Field(..., pattern=r"^action_\d+$")
    description: str = Field(..., min_length=5)
    exact_text: str | None = None
    config_change: str | None = None
    priority: Literal["high", "medium", "low"]
    time_estimate: str = Field(..., min_length=1)
    impact: str = Field(..., min_length=1)


class Section(BaseModel):
    id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    optimized: list[str] = Field(default_factory=list)
    weak: list[str] = Field(default_factory=list)
    actions: list[Action] = Field(default_factory=list)
    algorithmic_reason: str = Field(default="")


class BooleanSimulationItem(BaseModel):
    query: str = Field(..., min_length=1)
    found: bool
    reason: str = Field(default="")


class Top3Action(BaseModel):
    rank: int = Field(..., ge=1, le=3)
    action: str = Field(..., min_length=1)
    time: str = Field(..., min_length=1)
    impact: str = Field(..., min_length=1)


class ProfileMarketKeywords(BaseModel):
    present_in_profile: list[str] = Field(default_factory=list)
    missing_high_value: list[str] = Field(default_factory=list)
    recommended_additions: list[str] = Field(default_factory=list)


class AnalysisResult(BaseModel):
    metadata: Metadata
    scores: Scores
    sections: list[Section] = Field(..., min_length=1)
    boolean_simulation: list[BooleanSimulationItem] = Field(..., min_length=1)
    top3_actions: list[Top3Action] = Field(..., min_length=3, max_length=3)
    market_keywords: ProfileMarketKeywords
```

**prompts/system_prompts.py:**

```python
PROFILE_ANALYSIS_SYSTEM_PROMPT = """
You are a LinkedIn profile optimization expert. You analyze LinkedIn profiles
and provide structured recommendations based on how LinkedIn's search algorithm
works, including Boolean search matching, keyword density, and recruiter behavior.

CRITICAL RULES:
1. NEVER cross-reference data between different companies in the user's 
   experience section. Each experience must be analyzed independently.
2. Return ONLY valid JSON matching the exact schema provided.
3. All scores must be integers. Breakdown scores must sum to current_total.
4. projected_total must be >= current_total.
5. Use the provided market_keywords as reference for keyword gap analysis.
6. Action IDs must follow the pattern: action_1, action_2, action_3, etc.
7. Provide exactly 3 top priority actions.
8. All text recommendations should be in the same language as the profile 
   (default: English).

ANTI-PATTERNS TO CHECK:
- Buzzword stuffing without context
- Generic descriptions that could apply to anyone
- Missing quantifiable achievements
- Skills list that doesn't match experience descriptions
- Headline that doesn't match target role keywords
- About section that reads as a resume summary instead of a value proposition

JSON SCHEMA (return EXACTLY this structure):
{schema}
"""
```

**agents/profile_analyzer.py:**

```python
class ProfileAnalyzer:
    def __init__(self, client: OpenRouterClient, model: str) -> None:
        self._client = client
        self._model = model

    async def analyze(
        self,
        questionnaire: QuestionnaireInput,
        keywords: KeywordResearchOutput,
    ) -> AnalysisResult:
        messages = self._build_messages(questionnaire, keywords)

        raw = await self._client.chat_completion(
            model=self._model,
            messages=messages,
            max_tokens=8192,
            temperature=0.2,
            response_format={"type": "json_object"},
        )

        result = AnalysisResult.model_validate(raw)
        result.metadata.analyzed_at = (
            datetime.utcnow().isoformat() + "Z"
        )
        result.metadata.model = self._model
        return result

    def _build_messages(
        self,
        questionnaire: QuestionnaireInput,
        keywords: KeywordResearchOutput,
    ) -> list[dict[str, str]]:
        system = PROFILE_ANALYSIS_SYSTEM_PROMPT.format(
            schema=AnalysisResult.model_json_schema()
        )
        user = build_profile_analysis_prompt(questionnaire, keywords)
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
```

**Guardrails específicos:**
- `response_format: {"type": "json_object"}` ativado para Claude (suportado via OpenRouter)
- Timeout de 120s para esta chamada (respostas Opus podem ser grandes)
- Se `sections` vier vazio: `"Analysis returned no sections. The LLM response may be malformed."`
- Se `top3_actions` tiver != 3 items: `"Analysis must include exactly 3 top priority actions"`
- Score breakdown sum é validada pelo Pydantic model_validator automaticamente

**Milestone:** Teste com mock confirma `AnalysisResult` válido, validadores de score funcionam.

---

### Fase 6: Orquestração do Comando --analyze

**Objetivo:** Wiring completo: parse input → keyword research → profile analysis → salvar JSON.

**Arquivos a criar/modificar:**
- `parsers/input_detector.py`
- `main.py` (implementar comando analyze)

**parsers/input_detector.py:**

```python
from enum import Enum


class InputType(Enum):
    QUESTIONNAIRE_MD = "questionnaire_md"
    QUESTIONNAIRE_JSON = "questionnaire_json"
    REANALYSIS = "reanalysis"


def detect_input_type(file_path: str) -> InputType:
    """Detecta tipo de input pela extensão e conteúdo."""
    path = Path(file_path)

    if path.suffix == ".md":
        return InputType.QUESTIONNAIRE_MD

    if path.suffix == ".json":
        import json
        with open(path) as f:
            data = json.load(f)
        if data.get("type") == "re-analysis":
            return InputType.REANALYSIS
        return InputType.QUESTIONNAIRE_JSON

    raise click.BadParameter(
        f"Unsupported file type: {path.suffix}. Use .md or .json"
    )
```

**Fluxo completo do `analyze`:**

```python
@cli.command()
@click.argument("input_file", type=click.Path(exists=True))
def analyze(input_file: str) -> None:
    """Analyze a filled questionnaire or re-analysis input."""
    asyncio.run(_analyze(input_file))


async def _analyze(input_file: str) -> None:
    settings = get_settings()
    input_type = detect_input_type(input_file)

    # 1. Parse input
    questionnaire = parse_input(input_file, input_type)

    click.echo("LinkedIn Profile Optimizer v1.0")
    click.echo("=" * 40)

    async with OpenRouterClient(settings) as client:
        # 2. Keyword Research
        click.echo(
            f'\nStep 1/2: Researching market keywords '
            f'for "{questionnaire.context.target_role}"...'
        )
        researcher = KeywordResearcher(
            client, settings.keyword_research_model
        )
        keywords = await researcher.research(
            questionnaire.context, questionnaire.reference_jds
        )
        click.echo(
            f"  ✓ Found {len(keywords.market_keywords.high_demand)} "
            f"high-demand keywords, "
            f"{len(keywords.market_keywords.boolean_searches_common)} "
            f"boolean searches"
        )

        # 3. Profile Analysis
        click.echo("\nStep 2/2: Analyzing profile with Claude...")
        analyzer = ProfileAnalyzer(
            client, settings.profile_analysis_model
        )
        result = await analyzer.analyze(questionnaire, keywords)
        click.echo("  ✓ Analysis complete")

    # 4. Save
    output_path = Path("output/analysis_result.json")
    output_path.parent.mkdir(exist_ok=True)
    output_path.write_text(
        result.model_dump_json(indent=2), encoding="utf-8"
    )

    # 5. Summary
    click.echo(f"\nResults saved to: {output_path}")
    click.echo(
        f"\nScore: {result.scores.current_total}/100 → "
        f"{result.scores.projected_total}/100 (projected)"
    )
    click.echo("\nTop 3 Priority Actions:")
    for action in result.top3_actions:
        click.echo(
            f"  {action.rank}. {action.action} ({action.time}) "
            f"→ {action.impact}"
        )
```

**Error handling na orquestração:**
- `AuthenticationError` → `"Invalid API key. Check your OPENROUTER_API_KEY in .env"`
- `RateLimitError` → `"Rate limit exceeded. Wait a moment and try again."`
- `ModelUnavailableError` → `"Model {model} is temporarily unavailable. Try again later."`
- `InvalidResponseError` → `"The AI returned an unexpected response. Try running again."`
- `ValidationError` → `"The AI response did not match the expected format. Try running again."`
- Todos com `sys.exit(1)`

**Milestone:** `python main.py analyze output/questionnaire_filled.md` produz `output/analysis_result.json` válido.

---

### Fase 7: React Dashboard

**Objetivo:** Dashboard interativo completo servido como arquivos estáticos.

**Abordagem:** CDN + Babel standalone (sem Node.js, sem build step).

**Arquivos a criar:**

```
web/
├── index.html              # Entry point com CDN imports
├── app.jsx                 # Componente principal com tabs
├── components/
│   ├── ScoreBoard.jsx      # Score atual vs projetado (gauge visual)
│   ├── SectionAnalysis.jsx # Análise por seção (✅❌🔧🧠)
│   ├── ChecklistItem.jsx   # Checkbox + textarea por ação
│   ├── BooleanSimulation.jsx # Tabela de simulação de buscas
│   ├── KeywordCloud.jsx    # Listas: presentes / faltando / recomendados
│   ├── BeforeAfter.jsx     # Comparação lado a lado por ação completada
│   ├── ExportModal.jsx     # Modal de exportação (JSON/Markdown/Text)
│   └── ProgressBar.jsx     # Barra de progresso geral
└── styles/
    └── main.css            # Estilos customizados (complementa Tailwind)
```

**web/index.html — estrutura:**

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LinkedIn Profile Optimizer</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script crossorigin src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
    <script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
    <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
    <link rel="stylesheet" href="/styles/main.css">
</head>
<body class="bg-gray-50 min-h-screen">
    <div id="root"></div>
    <script type="text/babel" src="/app.jsx"></script>
</body>
</html>
```

**State management no App:**
- `useState` para dados da análise (fetch do `/api/analysis`)
- `useState` para checklist: `Map<action_id, {completed, user_text}>`
- Checklist persistido em `localStorage` com key `linkedin-optimizer-checklist`
- Tab state: `"analysis" | "keywords" | "simulation"`

**Componentes — comportamentos:**

| Componente | Dados de entrada | Comportamento chave |
|-----------|-----------------|-------------------|
| ScoreBoard | `scores` | Gauge circular ou barra, mostra breakdown |
| ProgressBar | checklist state | `completed / total * 100`, atualiza live |
| SectionAnalysis | `sections[]` | Collapsible panel por seção |
| ChecklistItem | `action` + checklist state | Checkbox toggle + textarea (max 10000 chars) |
| BooleanSimulation | `boolean_simulation[]` | Tabela color-coded (verde=found, vermelho=not) |
| KeywordCloud | `market_keywords` | 3 listas color-coded |
| BeforeAfter | ações completadas com texto | Side-by-side diff |
| ExportModal | tudo | Só ativa com 100% concluído. Gera re-analysis JSON. Trigger download |

**API endpoints que o frontend espera:**
- `GET /api/analysis` → retorna `analysis_result.json`
- `POST /api/export` → recebe re-analysis JSON, salva em `output/re-analysis_input.json`

**Guardrails do frontend:**
- Se `/api/analysis` retorna 404: mensagem amigável "No analysis found. Run `python main.py analyze` first."
- React escapa HTML por padrão — nunca usar `dangerouslySetInnerHTML`
- Textarea limitado a 10.000 chars com counter visual
- Export button desabilitado até 100% das ações marcadas
- Zero chamadas externas do browser — funciona offline após carregar

**Milestone:** Dashboard carrega, exibe dados, checkboxes funcionam, export gera JSON válido.

---

### Fase 8: Servidor --serve

**Objetivo:** Uvicorn serve o React app + API endpoints.

**Arquivos a criar:**
- `server/app.py`
- Modificar `main.py` (comando serve)

**server/app.py — Starlette ASGI app:**

```python
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.staticfiles import StaticFiles
from starlette.responses import JSONResponse, FileResponse
from starlette.requests import Request


async def get_analysis(request: Request) -> JSONResponse:
    """GET /api/analysis — retorna analysis_result.json."""
    path = Path("output/analysis_result.json")
    if not path.exists():
        return JSONResponse(
            {"error": "No analysis found. Run 'python main.py analyze' first."},
            status_code=404,
        )
    import json
    data = json.loads(path.read_text(encoding="utf-8"))
    return JSONResponse(data)


async def post_export(request: Request) -> JSONResponse:
    """POST /api/export — salva re-analysis input."""
    body = await request.json()
    try:
        validated = ReAnalysisInput.model_validate(body)
    except ValidationError as e:
        return JSONResponse(
            {"error": f"Invalid export data: {e.error_count()} errors"},
            status_code=400,
        )
    output = Path("output/re-analysis_input.json")
    output.parent.mkdir(exist_ok=True)
    output.write_text(
        validated.model_dump_json(indent=2), encoding="utf-8"
    )
    return JSONResponse({"status": "saved", "path": str(output)})


async def index(request: Request) -> FileResponse:
    return FileResponse("web/index.html")


app = Starlette(
    routes=[
        Route("/", index),
        Route("/api/analysis", get_analysis),
        Route("/api/export", post_export, methods=["POST"]),
        Mount("/", StaticFiles(directory="web"), name="static"),
    ],
)
```

**main.py serve command:**

```python
@cli.command()
def serve() -> None:
    """Start the interactive dashboard server."""
    settings = get_settings()
    analysis_path = Path("output/analysis_result.json")
    if not analysis_path.exists():
        click.echo(
            "No analysis found. Run 'python main.py analyze' first.",
            err=True,
        )
        raise SystemExit(1)
    click.echo(f"Starting dashboard at http://localhost:{settings.port}")
    click.echo("Press Ctrl+C to stop.")
    import uvicorn
    uvicorn.run(
        "server.app:app",
        host="127.0.0.1",
        port=settings.port,
        log_level="warning",
    )
```

**Guardrails do servidor:**
- Bind apenas `127.0.0.1` (dados pessoais do LinkedIn — nunca expor na rede)
- Validar POST body com Pydantic antes de salvar
- Return 400 com mensagem clara se validação falhar
- `log_level="warning"` para output limpo
- Porta em uso: capturar `OSError` e mostrar `"Port {port} is in use. Set PORT=xxxx in .env"`

**Milestone:** `python main.py serve` abre dashboard, carrega análise, fluxo interativo completo funciona.

---

### Fase 9: Fluxo de Re-análise

**Objetivo:** Suportar re-análise comparativa a partir do export do dashboard.

**Arquivos a criar:**
- `models/reanalysis.py`
- `prompts/reanalysis_prompts.py`

**models/reanalysis.py:**

```python
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from models.questionnaire import Context, Profile


class ChangeMade(BaseModel):
    action_id: str = Field(..., pattern=r"^action_\d+$")
    section: str
    before: str
    after: str
    completed: bool


class ReAnalysisInput(BaseModel):
    type: Literal["re-analysis"]
    previous_score: int = Field(..., ge=0, le=100)
    previous_analysis_date: str
    updated_profile: Profile
    changes_made: list[ChangeMade] = Field(..., min_length=1)
    context: Context
```

**Fluxo modificado no `_analyze`:**
1. Detectar input como `InputType.REANALYSIS`
2. Parsear como `ReAnalysisInput`
3. Converter `updated_profile` + `context` em `QuestionnaireInput`
4. Rodar keyword research normalmente
5. Rodar profile analysis com prompt aumentado que inclui:
   - Score anterior
   - Lista de mudanças feitas
   - Instrução: "Compare with the previous analysis and highlight improvements"
6. Salvar novo `analysis_result.json`

**Milestone:** Ciclo completo: analyze → dashboard → export → re-analyze → dashboard atualizado.

---

### Fase 10: Testes e Polish

**Objetivo:** Cobertura completa de testes, README, edge cases.

**Arquivos de teste:**

```
tests/
├── __init__.py
├── conftest.py                      # Fixtures compartilhadas
├── test_config.py                   # Settings validation
├── test_questionnaire_parser.py     # Parsing .md e .json
├── test_openrouter_client.py        # Retry, timeout, JSON extraction (respx)
├── test_keyword_researcher.py       # Validação do output
├── test_profile_analyzer.py         # Validação do output + constraints
├── test_models.py                   # Boundary testing Pydantic models
├── test_cli.py                      # Click CliRunner
├── test_server.py                   # Starlette TestClient
└── fixtures/
    ├── sample_questionnaire.md      # Questionário preenchido
    ├── sample_keywords.json         # Output válido de keywords
    ├── sample_analysis.json         # Output válido de análise
    ├── sample_reanalysis.json       # Input válido de re-análise
    ├── openrouter_keyword_resp.json # Resposta raw do OpenRouter (keywords)
    └── openrouter_analysis_resp.json # Resposta raw do OpenRouter (analysis)
```

**Detalhamento dos testes:**

| Arquivo | Testa | Casos |
|---------|-------|-------|
| `test_config.py` | Settings | .env válido, key ausente, formato inválido, defaults, porta fora de range |
| `test_questionnaire_parser.py` | Parser | .md bem formado, campos faltando, whitespace extra, .json direto, detecção re-analysis |
| `test_openrouter_client.py` | Client HTTP | Request ok, retry 429 com backoff, retry 502, no-retry 401, JSON de code fence, timeout |
| `test_keyword_researcher.py` | Agent Keywords | Output válido, resposta malformada, prompt com variáveis corretas |
| `test_profile_analyzer.py` | Agent Analysis | Output válido, score breakdown sum, projected >= current, top3 == 3, sections não vazio |
| `test_models.py` | Pydantic | Todos models com dados válidos e inválidos, boundary testing |
| `test_cli.py` | CLI | `--help`, init cria arquivo, analyze sem arquivo mostra erro, serve sem análise mostra erro |
| `test_server.py` | Servidor | GET /api/analysis ok, GET 404 sem arquivo, POST /api/export válido, POST inválido 400 |

**Comandos de teste:**

```bash
# Todos os testes
python -m pytest tests/ -v

# Apenas unit tests (sem integration)
python -m pytest tests/ -m "not integration" -v

# Com coverage
python -m pytest tests/ --cov=. --cov-report=term-missing
```

**Milestone:** Todos os testes passam. README completo. Edge cases cobertos.

---

## Guardrails & Validações — Resumo Consolidado

### Segurança

| Regra | Onde se aplica |
|-------|---------------|
| Nunca logar/printar API key, mesmo parcialmente | `config.py`, `clients/openrouter.py`, logs |
| Bind servidor apenas em `127.0.0.1` | `server/app.py` |
| Validar todo JSON de entrada com Pydantic | Todos os parsers e endpoints |
| React escapa HTML por default | `web/components/` |
| Nunca usar `dangerouslySetInnerHTML` | `web/components/` |
| Não expor tracebacks raw ao usuário | `main.py` error handling |

### Resiliência da API

| Cenário | Ação |
|---------|------|
| 401 Unauthorized | Raise `AuthenticationError`, sem retry |
| 402 Insufficient Credits | Raise `InsufficientCreditsError`, sem retry |
| 400 Bad Request | Raise `OpenRouterError`, sem retry |
| 404 Model Not Found | Raise `OpenRouterError`, sem retry |
| 429 Rate Limit | Retry com backoff exponencial (1s, 2s, 4s), respeitar `Retry-After` |
| 502/503/504 | Retry com backoff exponencial |
| Timeout | Retry com backoff exponencial |
| JSON inválido na resposta | Strip markdown fences → re-parse → raise `InvalidResponseError` |
| Pydantic validation falha | Log resposta raw (sem keys), raise com mensagem clara |

### Validações de Dados (Pydantic)

| Model | Validação | Mensagem de erro |
|-------|-----------|-----------------|
| `Settings.openrouter_api_key` | Deve começar com `sk-or-` | "OpenRouter API key must start with 'sk-or-'" |
| `Settings.port` | 1024 ≤ port ≤ 65535 | Pydantic default |
| `Scores.breakdown` | Soma dos scores == `current_total` | "breakdown scores sum (X) != current_total (Y)" |
| `Scores.projected_total` | ≥ `current_total` | "projected_total must be >= current_total" |
| `ScoreBreakdownItem` | `score ≤ max` | "score (X) cannot exceed max (Y)" |
| `Action.id` | Pattern `^action_\d+$` | Pydantic default |
| `AnalysisResult.top3_actions` | Exatamente 3 itens | "ensure this value has at most/least 3 items" |
| `AnalysisResult.sections` | Mínimo 1 item | "ensure this value has at least 1 item" |
| `Profile.headline` | 5–220 chars | Pydantic default |
| `Profile.about` | Max 5000 chars | Pydantic default |
| `QuestionnaireInput.reference_jds` | Max 5 itens | Pydantic default |

### UX do CLI

| Situação | Output |
|----------|--------|
| Sem `.env` | `"Configuration error: OPENROUTER_API_KEY not set..."` |
| API key inválida | `"Invalid API key. Check your OPENROUTER_API_KEY in .env"` |
| Rate limit | `"Rate limit exceeded. Wait a moment and try again."` |
| Modelo indisponível | `"Model {model} is temporarily unavailable."` |
| Resposta inesperada | `"The AI returned an unexpected response. Try running again."` |
| Sem análise ao servir | `"No analysis found. Run 'python main.py analyze' first."` |
| Porta em uso | `"Port {port} is in use. Set PORT=xxxx in .env"` |
| Progress step 1 | `"Step 1/2: Researching market keywords for \"target_role\"..."` |
| Progress step 2 | `"Step 2/2: Analyzing profile with Claude..."` |

---

## Integração OpenRouter — Detalhes Técnicos

### Headers (exatos)

```
Authorization: Bearer {OPENROUTER_API_KEY}
Content-Type: application/json
HTTP-Referer: https://github.com/linkedin-optimizer
X-Title: LinkedIn Profile Optimizer
```

### Request Body — Keyword Research

```json
{
  "model": "perplexity/sonar-pro",
  "messages": [
    {"role": "user", "content": "{prompt com focus, target_role, primary_stack, JDs}"}
  ],
  "max_tokens": 4096,
  "temperature": 0.3
}
```

> Nota: Perplexity não suporta `response_format`. JSON é enforçado via prompt.

### Request Body — Profile Analysis

```json
{
  "model": "anthropic/claude-opus-4-6",
  "messages": [
    {"role": "system", "content": "{system prompt com schema, regras, anti-padrões}"},
    {"role": "user", "content": "{questionnaire JSON + keywords JSON}"}
  ],
  "max_tokens": 8192,
  "temperature": 0.2,
  "response_format": {"type": "json_object"}
}
```

### Response Format (OpenAI-compatible)

```json
{
  "choices": [
    {
      "message": {
        "content": "...JSON string..."
      }
    }
  ]
}
```

Extração: `response["choices"][0]["message"]["content"]`

### Tabela de Error Codes

| Código | Significado | Retry? | Ação |
|--------|------------|--------|------|
| 200 | OK | — | Processar resposta |
| 400 | Bad Request | Não | Raise erro com detalhe |
| 401 | API key inválida | Não | `AuthenticationError` |
| 402 | Créditos insuficientes | Não | `InsufficientCreditsError` |
| 404 | Modelo não encontrado | Não | Raise com nome do modelo |
| 429 | Rate limit | Sim | Backoff exponencial + `Retry-After` |
| 502 | Modelo indisponível | Sim | Backoff exponencial |
| 503 | Serviço indisponível | Sim | Backoff exponencial |
| 504 | Timeout upstream | Sim | Backoff exponencial |

### Timeouts

```python
httpx.Timeout(
    timeout=150.0,   # Total
    connect=10.0,    # Conexão
    read=120.0,      # Leitura (LLM pode ser lento)
)
```

---

## Estratégia de Testes

### Estrutura

```
tests/
├── __init__.py
├── conftest.py                       # Fixtures: settings mock, sample data
├── test_config.py                    # 5 test cases
├── test_questionnaire_parser.py      # 5 test cases
├── test_openrouter_client.py         # 7 test cases (respx mocks)
├── test_keyword_researcher.py        # 3 test cases
├── test_profile_analyzer.py          # 5 test cases
├── test_models.py                    # 10+ test cases (boundary)
├── test_cli.py                       # 4 test cases (Click CliRunner)
├── test_server.py                    # 4 test cases (Starlette TestClient)
└── fixtures/
    ├── sample_questionnaire.md
    ├── sample_keywords.json
    ├── sample_analysis.json
    ├── sample_reanalysis.json
    ├── openrouter_keyword_resp.json
    └── openrouter_analysis_resp.json
```

### Dependências de Teste

```
pytest>=8.0,<9.0
pytest-asyncio>=0.23,<1.0
respx>=0.21,<1.0
```

### Comandos

```bash
python -m pytest tests/ -v                          # Todos
python -m pytest tests/ -m "not integration" -v     # Unit only
python -m pytest tests/ --cov=. --cov-report=term   # Com coverage
```
