
from django.contrib import admin
from django.urls import path, include
from portfolio.views import optimize_portfolio_view

urlpatterns = [
    path('admin/', admin.site.urls),

    # Main endpoint requested by Fintual
    path(
        'optimize-portfolio/',
        optimize_portfolio_view,
        name='optimize-portfolio'
    ),

    # Existing API routes
    path('api/', include('portfolio.urls')),
]

