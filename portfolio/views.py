from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status

from .serializers import PortfolioOptimizationSerializer
from .data_processor import load_returns_csv
from .optimizer import optimize_portfolio


@api_view(["GET"])
def health_check(request):
    return Response({
        "status": "success",
        "message": "Portfolio Optimizer API is running"
    })


@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def optimize_portfolio_view(request):

    serializer = PortfolioOptimizationSerializer(
        data=request.data
    )

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        uploaded_file = serializer.validated_data["file"]
        risk_level = serializer.validated_data["risk_level"]
        max_weight = serializer.validated_data["max_weight"]

        # Process historical returns
        returns = load_returns_csv(uploaded_file)

        # Optimize portfolio
        optimal_portfolio = optimize_portfolio(
            returns=returns,
            risk_level=risk_level,
            max_weight=max_weight
        )

        return Response({
            "optimal_portfolio": optimal_portfolio
        })

    except ValueError as exc:
        return Response(
            {"error": str(exc)},
            status=status.HTTP_400_BAD_REQUEST
        )

    except Exception:
        return Response(
            {"error": "An unexpected error occurred."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
