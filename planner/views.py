
import logging

from google.genai.errors import APIError

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.throttling import AnonRateThrottle
from rest_framework.decorators import throttle_classes

from planner.services.gemini_service import generate_plan



logger = logging.getLogger(__name__)


class PlannerRateThrottle(AnonRateThrottle):
    scope = 'planner'

@api_view(['POST'])
@throttle_classes([PlannerRateThrottle])
def generate_plan_view(request):
    idea = request.data.get('idea', '')

    if not isinstance(idea, str) or not idea.strip():
        return Response(
            {'error': 'La idea es obligatoria.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    idea = idea.strip()

    if len(idea) > 1000:
        return Response(
            {'error': 'La idea no puede superar los 1000 caracteres.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        plan = generate_plan(idea)

        return Response(plan, status=status.HTTP_200_OK)

    except ValueError:
        logger.exception("Error de validación al generar el plan.")

        return Response(
            {'error': 'No se pudo generar un plan válido.'},
            status=status.HTTP_502_BAD_GATEWAY
        )

    except APIError as error:
        logger.error(
            "Error de Gemini. Código: %s",
            error.code
        )

        if error.code == 429:
            return Response(
                {
                    'error': 'Se alcanzó el límite de solicitudes de IA. Inténtalo más tarde.'
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )

        return Response(
            {
                'error': 'El servicio de inteligencia artificial no está disponible.'
            },
            status=status.HTTP_502_BAD_GATEWAY
        )

    except Exception:
        logger.exception("Error inesperado al generar el plan.")

        return Response(
            {
                'error': 'Ocurrió un error interno. Inténtalo nuevamente.'
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
