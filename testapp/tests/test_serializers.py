from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Todo
from testapp.serializers import TodoSerializer


class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.todo_data = {'title': 'Test Serializer', 'is_completed': True}
        self.todo = Todo.objects.create(title='Existing Todo', is_completed=False)

    def test_todo_serializer_valid_data(self):
        serializer = TodoSerializer(data=self.todo_data)
        self.assertTrue(serializer.is_valid())
        todo = serializer.save()
        self.assertEqual(todo.title, 'Test Serializer')
        self.assertTrue(todo.is_completed)

    def test_todo_serializer_invalid_data(self):
        invalid_data = {'title': '', 'is_completed': 'abc'}
        serializer = TodoSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

    def test_todo_serializer_update(self):
        """Test the update functionality of the serializer."""
        update_data = {'title': 'Updated Title', 'is_completed': True}
        serializer = TodoSerializer(self.todo, data=update_data)
        self.assertTrue(serializer.is_valid())
        serializer.save()

        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, 'Updated Title')
        self.assertTrue(self.todo.is_completed)

    def test_todo_serializer_read(self):
        """Test reading existing data via the serializer."""
        serializer = TodoSerializer(self.todo)
        expected_data = {
            'id': self.todo.id,
            'title': 'Existing Todo',
            'is_completed': False
        }
        self.assertEqual(serializer.data, expected_data)