from django.urls import path
from .views import health_check, optimize_portfolio_view

urlpatterns = [
    path("health/", health_check, name="health-check"),

    path(
        "optimize-portfolio/",
        optimize_portfolio_view,
        name="optimize-portfolio"
    ),
]