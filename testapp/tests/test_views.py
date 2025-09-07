from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate the client

    def test_get_endpoint(self):
        Calculation.objects.create(expression='2+2', result='4')
        url = reverse('calculation-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['expression'], '2+2')
        self.assertEqual(response.data[0]['result'], '4')

    def test_post_endpoint_valid_expression(self):
        url = reverse('calculation-list')
        data = {'expression': '5 + 3'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['expression'], '5 + 3')
        self.assertEqual(response.data['result'], '8')

    def test_post_endpoint_division_by_zero(self):
        url = reverse('calculation-list')
        data = {'expression': '10 / 0'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Error: Division by Zero", str(response.data))

    def test_post_endpoint_invalid_expression(self):
         url = reverse('calculation-list')
         data = {'expression': 'abc'}
         response = self.client.post(url, data, format='json')
         self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
         self.assertIn("Invalid calculation expression", str(response.data))

    def test_get_calculation_detail(self):
        calculation = Calculation.objects.create(expression='7 * 8', result='56')
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['expression'], '7 * 8')
        self.assertEqual(response.data['result'], '56')

    def test_get_calculation_detail_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})  # Non-existent pk
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_put_calculation_detail(self):
        calculation = Calculation.objects.create(expression='10 - 4', result='6')
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        data = {'expression': '12 - 2'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['expression'], '12 - 2')
        self.assertEqual(response.data['result'], '10')

    def test_put_calculation_detail_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})  # Non-existent pk
        data = {'expression': '12 - 2'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_calculation_detail(self):
        calculation = Calculation.objects.create(expression='15 / 3', result='5')
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_delete_calculation_detail_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})  # Non-existent pk
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_post_endpoint_decimal_operations(self):
        url = reverse('calculation-list')
        data = {'expression': '2.5 + 3.7'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['expression'], '2.5 + 3.7')
        self.assertEqual(response.data['result'], '6.2')

    def test_post_endpoint_large_number_calculations(self):
        url = reverse('calculation-list')
        data = {'expression': '999999 + 1'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['expression'], '999999 + 1')
        self.assertEqual(response.data['result'], '1000000')

    def test_post_endpoint_sequential_operations(self):
        url = reverse('calculation-list')
        data = {'expression': '5 + 3 - 2'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['expression'], '5 + 3 - 2')
        self.assertEqual(response.data['result'], '6')

    def test_post_endpoint_negative_number_handling(self):
        url = reverse('calculation-list')
        data = {'expression': '-5 + 3'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['expression'], '-5 + 3')
        self.assertEqual(response.data['result'], '-2')