"""
AI analysis service using OpenAI GPT-4o-mini via LangChain.
Performs: match score, gap analysis, keyword extraction, bullet rewrites.
"""
import json
import re
from typing import Any, Dict

import structlog
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import ResponseSchema, StructuredOutputParser

from app.core.config import settings

logger = structlog.get_logger(__name__)

_llm = None


def _get_llm() -> ChatOpenAI:
    global _llm
    if _llm is None:
        _llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.3,
            api_key=settings.OPENAI_API_KEY,
            max_tokens=2000,
        )
    return _llm


ANALYSIS_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an expert resume coach and ATS optimization specialist.
Analyze the provided resume against the job description.
Return ONLY valid JSON matching exactly this structure:
{{
  "match_score": <0-100 float>,
  "missing_skills": ["skill1", "skill2", ...],
  "keyword_gaps": ["keyword1", "keyword2", ...],
  "suggestions": [
    {{"area": "string", "issue": "string", "recommendation": "string"}}
  ],
  "rewritten_bullets": [
    {{"original": "string", "rewritten": "string", "reason": "string"}}
  ],
  "summary": "2-3 sentence overall assessment"
}}"""),
    ("human", """RESUME:
{resume_text}

JOB TITLE: {job_title}
COMPANY: {company_name}

JOB DESCRIPTION:
{job_description}

Provide your analysis as valid JSON only:"""),
])


async def analyze_resume(
    resume_text: str,
    job_description: str,
    job_title: str = "",
    company_name: str = "",
) -> Dict[str, Any]:
    """
    Run AI-powered resume analysis against a job description.
    Returns structured analysis results.
    """
    if not settings.OPENAI_API_KEY or settings.OPENAI_API_KEY.startswith("sk-your"):
        logger.warning("openai_key_not_set", msg="Using mock analysis response")
        return _mock_analysis(resume_text, job_description)

    try:
        llm = _get_llm()
        chain = ANALYSIS_PROMPT | llm
        response = await chain.ainvoke({
            "resume_text": resume_text[:8000],
            "job_description": job_description[:4000],
            "job_title": job_title or "Not specified",
            "company_name": company_name or "Not specified",
        })

        # Parse JSON from response
        content = response.content.strip()
        # Extract JSON block if wrapped in markdown
        json_match = re.search(r"```(?:json)?\s*([\s\S]+?)\s*```", content)
        if json_match:
            content = json_match.group(1)

        result = json.loads(content)
        logger.info("analysis_complete", match_score=result.get("match_score"))
        return result

    except json.JSONDecodeError as e:
        logger.error("analysis_json_parse_error", error=str(e))
        return _mock_analysis(resume_text, job_description)
    except Exception as e:
        logger.error("analysis_error", error=str(e))
        raise


def _mock_analysis(resume_text: str, job_description: str) -> Dict[str, Any]:
    """Return a realistic mock analysis when OpenAI is not configured."""
    return {
        "match_score": 67.5,
        "missing_skills": ["Kubernetes", "Terraform", "GraphQL"],
        "keyword_gaps": ["microservices", "CI/CD", "distributed systems"],
        "suggestions": [
            {
                "area": "Experience section",
                "issue": "Bullet points are too vague",
                "recommendation": "Add specific metrics (%, $, users impacted) to quantify achievements",
            },
            {
                "area": "Skills section",
                "issue": "Missing cloud infrastructure keywords",
                "recommendation": "Add AWS/GCP/Azure certifications or experience",
            },
        ],
        "rewritten_bullets": [
            {
                "original": "Worked on improving application performance",
                "rewritten": "Reduced API response time by 40% through query optimization and Redis caching, serving 50K daily active users",
                "reason": "Added specific metrics and technical details",
            }
        ],
        "summary": (
            "Your resume shows strong backend experience but lacks cloud infrastructure keywords "
            "critical for this role. Adding quantified achievements and cloud-native tools will "
            "significantly improve your ATS match score."
        ),
    }
