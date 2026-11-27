import os

from google import genai
from google.genai import types
from pydantic import BaseModel


class PlanStep(BaseModel):
    step: str
    description: str
    time: str


class Plan(BaseModel):
    title: str
    summary: str
    complexity: str
    totalTime: str
    technologies: list[str]
    steps: list[PlanStep]


def generate_plan(idea: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("La variable GEMINI_API_KEY no está configurada.")

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=(
            "Crea un plan de desarrollo de software basado en esta idea:\n"
            f"{idea}"
        ),
        config=types.GenerateContentConfig(
            system_instruction=(
                "Eres un asistente especializado en planificación de software. "
                "Responde en español y adapta el plan a la idea del usuario. "
                "Propón entre 4 y 6 pasos claros. Incluye análisis, diseño, "
                "desarrollo y pruebas cuando corresponda. Estima el tiempo "
                "por paso y el tiempo total. Recomienda tecnologías apropiadas. "
                "Las estimaciones deben ser realistas y aproximadas."
            ),
            response_mime_type="application/json",
            response_schema=Plan,
            temperature=0.4,
        ),
    )

    if not response.text:
        raise ValueError("Gemini no devolvió una respuesta.")

    plan = Plan.model_validate_json(response.text)

    return plan.model_dump()