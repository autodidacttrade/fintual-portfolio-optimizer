
import os

import django
import pytest

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

django.setup()

from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    return APIClient()
