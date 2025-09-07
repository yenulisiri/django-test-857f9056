from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.valid_data = {'expression': '2+2'}
        self.invalid_data = {'expression': '10 / 0'}

    def test_serializer_valid_data(self):
        serializer = CalculationSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid())

    def test_serializer_invalid_data_division_by_zero(self):
        serializer = CalculationSerializer(data={'expression': '10 / 0'})
        self.assertFalse(serializer.is_valid())
        self.assertIn("Error: Division by Zero", serializer.errors['expression'])

    def test_serializer_invalid_data_malformed_expression(self):
        serializer = CalculationSerializer(data={'expression': '2++2'})
        self.assertFalse(serializer.is_valid())
        self.assertIn("Malformed expression: Consecutive operators not allowed.", serializer.errors['expression'])

    def test_serializer_invalid_data_overflow(self):
        serializer = CalculationSerializer(data={'expression': '1e13'})  # Large number
        self.assertFalse(serializer.is_valid())
        self.assertIn("Overflow Error", serializer.errors['expression'])

    def test_serializer_invalid_data_general_error(self):
        serializer = CalculationSerializer(data={'expression': 'abc'})
        self.assertFalse(serializer.is_valid())
        self.assertIn("Invalid expression:", serializer.errors['expression'][0])