from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_model_creation(self):
        calculation = Calculation.objects.create(expression='2+2', result='4')
        self.assertEqual(calculation.expression, '2+2')
        self.assertEqual(calculation.result, '4')

    def test_model_str_representation(self):
        calculation = Calculation.objects.create(expression='5*5', result='25')
        self.assertEqual(str(calculation), '5*5 = 25')