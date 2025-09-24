from django.test import TestCase

# Create your tests here.
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from .models import Employee

class EmployeeAPITestCase(APITestCase):

    def setUp(self):
        # Create a test employee
        self.employee = Employee.objects.create(
            name="John Doe",
            email="john@example.com",
            department="IT",
            salary=75000.00
        )
        self.list_url = reverse('employee-list')  # From DefaultRouter
        self.detail_url = lambda id: reverse('employee-detail', args=[id])

    # Test GET all employees
    def test_get_employees_list(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], "John Doe")

    # Test GET single employee
    def test_get_single_employee(self):
        response = self.client.get(self.detail_url(self.employee.id))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], "john@example.com")

    # Test POST (create employee)
    def test_create_employee(self):
        data = {
            "name": "Jane Smith",
            "email": "jane@example.com",
            "department": "HR",
            "salary": 65000.00
        }
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Employee.objects.count(), 2)
        self.assertEqual(Employee.objects.get(id=response.data['id']).name, "Jane Smith")

    # Test PUT (update employee)
    def test_update_employee(self):
        data = {
            "name": "John Updated",
            "email": "john@example.com",
            "department": "IT",
            "salary": 80000.00
        }
        response = self.client.put(self.detail_url(self.employee.id), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.name, "John Updated")
        self.assertEqual(float(self.employee.salary), 80000.00)

    # Test PATCH (partial update)
    def test_partial_update_employee(self):
        data = {"salary": 90000.00}
        response = self.client.patch(self.detail_url(self.employee.id), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.employee.refresh_from_db()
        self.assertEqual(float(self.employee.salary), 90000.00)

    # Test DELETE employee
    def test_delete_employee(self):
        response = self.client.delete(self.detail_url(self.employee.id))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Employee.objects.count(), 0)

    # Test validation (duplicate email)
    def test_create_employee_duplicate_email(self):
        data = {
            "name": "Another John",
            "email": "john@example.com",  # Duplicate
            "department": "Finance",
            "salary": 70000.00
        }
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
