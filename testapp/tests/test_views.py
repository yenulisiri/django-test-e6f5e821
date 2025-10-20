from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Todo
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        self.list_url = reverse('todolistapi')
        self.detail_url = lambda pk: reverse('tododetailapi', args=[pk])
        self.todo = Todo.objects.create(title='Initial Todo', is_completed=False)

    def test_todo_list_get_endpoint(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Initial Todo')

    def test_todo_list_post_endpoint_valid_data(self):
        data = {'title': 'New Todo', 'is_completed': True}
        response = self.client.post(self.list_url, data=data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 2)
        self.assertEqual(Todo.objects.last().title, 'New Todo')

    def test_todo_list_post_endpoint_invalid_data(self):
        data = {'title': '', 'is_completed': 'abc'}
        response = self.client.post(self.list_url, data=data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Todo.objects.count(), 1)

    def test_todo_detail_get_endpoint_existing_todo(self):
        response = self.client.get(self.detail_url(self.todo.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Initial Todo')

    def test_todo_detail_get_endpoint_non_existing_todo(self):
        response = self.client.get(self.detail_url(999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_todo_detail_put_endpoint_valid_data(self):
        data = {'title': 'Updated Todo', 'is_completed': True}
        response = self.client.put(self.detail_url(self.todo.pk), data=data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, 'Updated Todo')
        self.assertTrue(self.todo.is_completed)

    def test_todo_detail_put_endpoint_invalid_data(self):
        data = {'title': '', 'is_completed': 'abc'}
        response = self.client.put(self.detail_url(self.todo.pk), data=data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, 'Initial Todo')  # Check not updated

    def test_todo_detail_delete_endpoint(self):
        response = self.client.delete(self.detail_url(self.todo.pk))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Todo.objects.count(), 0)

    def test_todo_list_post_special_characters(self):
        """TC002: Task title containing permitted special characters are accepted"""
        data = {'title': 'Todo with !@#$%^&*()_+', 'is_completed': False}
        response = self.client.post(self.list_url, data=data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 2)  # Including initial todo
        todo = Todo.objects.last()
        self.assertEqual(todo.title, 'Todo with !@#$%^&*()_+')
        detail_response = self.client.get(self.detail_url(todo.pk))
        self.assertEqual(detail_response.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_response.data['title'], 'Todo with !@#$%^&*()_+')

    def test_todo_list_post_empty_title(self):
        """TC003: Reject task creation without title"""
        data = {'title': '', 'is_completed': False}
        response = self.client.post(self.list_url, data=data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
        self.assertEqual(Todo.objects.count(), 1)

    def test_todo_list_post_title_exceeds_max_length(self):
        """TC004: Reject task title exceeding maximum length"""
        long_title = 'A' * 201
        data = {'title': long_title, 'is_completed': False}
        response = self.client.post(self.list_url, data=data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
        self.assertEqual(Todo.objects.count(), 1)

    def test_todo_list_get_empty(self):
        """TC002: Retrieve All Todo Items - Empty List"""
        Todo.objects.all().delete()
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_todo_toggle_completion_valid(self):
         self.client.force_authenticate(user=self.user)
         url = self.detail_url(self.todo.pk)
         response = self.client.get(url)
         self.assertEqual(response.status_code, status.HTTP_200_OK)
         is_completed = response.data["is_completed"]

         data = {'title': self.todo.title, 'is_completed': not is_completed}
         response = self.client.put(url, data=data, format='json')
         self.assertEqual(response.status_code, status.HTTP_200_OK)

         response = self.client.get(url)
         self.assertEqual(response.status_code, status.HTTP_200_OK)
         self.assertEqual(response.data["is_completed"], not is_completed)

    def test_todo_toggle_completion_invalid(self):
        self.client.force_authenticate(user=self.user)
        url = self.detail_url(self.todo.pk)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        is_completed = response.data["is_completed"]

        data = {'title': self.todo.title, 'is_completed': "ABC"}
        response = self.client.put(url, data=data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["is_completed"], is_completed) #Should not have changed

    def test_remove_task(self):
         self.client.force_authenticate(user=self.user)
         url = self.detail_url(self.todo.pk)
         response = self.client.delete(url)
         self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
         self.assertEqual(Todo.objects.count(), 0)

    def test_remove_nonexistent_task(self):
        self.client.force_authenticate(user=self.user)
        url = self.detail_url(9999)
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND) # Should get a not found
        self.assertEqual(Todo.objects.count(), 1) # Should still be one there