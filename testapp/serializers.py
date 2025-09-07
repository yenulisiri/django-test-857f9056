from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = ['id', 'expression', 'result', 'created_at']
        read_only_fields = ['id', 'result', 'created_at']

    def validate_expression(self, value):
        """
        Validate the expression to prevent malformed expressions and division by zero.
        """
        try:
            if any(op1 + op2 in value for op1 in '+-*/' for op2 in '+-*/'):
                raise serializers.ValidationError("Malformed expression: Consecutive operators not allowed.")

            if "/ 0" in value:
                 raise serializers.ValidationError("Error: Division by Zero")


            result = eval(value)
            if abs(result) > 1e12:
                raise serializers.ValidationError("Overflow Error")

            return value
        except ZeroDivisionError:
            raise serializers.ValidationError("Error: Division by Zero")
        except OverflowError:
            raise serializers.ValidationError("Overflow Error")
        except Exception as e: # Catch other potential exceptions during expression evaluation
             raise serializers.ValidationError(f"Invalid expression: {str(e)}")