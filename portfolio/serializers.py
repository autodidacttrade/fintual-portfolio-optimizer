from rest_framework import serializers


class PortfolioOptimizationSerializer(serializers.Serializer):
    file = serializers.FileField()

    risk_level = serializers.FloatField(
        min_value=0.000001
    )

    max_weight = serializers.FloatField(
        min_value=0.000001,
        max_value=1.0
    )

    def validate_file(self, value):
        if not value.name.lower().endswith(".csv"):
            raise serializers.ValidationError(
                "Only CSV files are supported."
            )

        return value