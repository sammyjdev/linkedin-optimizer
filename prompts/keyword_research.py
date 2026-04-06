from __future__ import annotations

from datetime import datetime

KEYWORD_RESEARCH_PROMPT = """\
Pesquise as keywords mais buscadas por recrutadores em {year} para a posição
"{target_role}" com foco em "{focus}".

Stack principal do candidato: {primary_stack}

{reference_jds_section}

Inclua na sua pesquisa:
1. Top 20 hard skills mais demandadas para esta posição
2. Variações de título de cargo que recrutadores usam nas buscas no LinkedIn
3. Certificações mais valorizadas pelo mercado para esta posição
4. 5-8 buscas booleanas comuns que recrutadores fariam no LinkedIn para esta vaga
5. Keywords emergentes/trending no mercado atual para esta posição
6. Análise competitiva: média de skills listadas, tamanho médio do About e certificações mais comuns

Retorne APENAS JSON válido, sem markdown, sem explicação. Use EXATAMENTE este schema:

{{
  "focus": "string",
  "target_role": "string",
  "market_keywords": {{
    "high_demand": ["skill1", "skill2"],
    "title_variations": ["Title Variation 1", "Title Variation 2"],
    "certifications": ["Cert 1", "Cert 2"],
    "boolean_searches_common": [
      "\\"Python\\" AND \\"Senior\\" AND \\"Backend\\"",
      "\\"React\\" AND \\"Full Stack\\""
    ],
    "trending": ["emerging_keyword1", "emerging_keyword2"]
  }},
  "competitor_analysis": {{
    "avg_skills_count": 25,
    "avg_about_length": 1200,
    "top_certifications": ["AWS", "Google Cloud"]
  }}
}}
"""


def build_keyword_research_prompt(
    focus: str,
    target_role: str,
    primary_stack: str,
    reference_jds: list[str] | None = None,
) -> str:
    """Build the keyword research prompt with the given context.

    Args:
        focus: Technical focus area.
        target_role: Desired job title.
        primary_stack: Main technologies used.
        reference_jds: Optional job descriptions to inform keyword research.

    Returns:
        Formatted prompt string ready to send to the LLM.
    """
    year = datetime.now().year

    if reference_jds:
        jds_text = "\n\n---JD---\n".join(reference_jds)
        reference_jds_section = (
            f"Job Descriptions de referência (use para extrair keywords prioritárias):\n"
            f"```\n{jds_text}\n```"
        )
    else:
        reference_jds_section = ""

    return KEYWORD_RESEARCH_PROMPT.format(
        year=year,
        target_role=target_role,
        focus=focus,
        primary_stack=primary_stack,
        reference_jds_section=reference_jds_section,
    )
