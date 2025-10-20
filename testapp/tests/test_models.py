from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Todo


class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_todo_creation(self):
        """Test creating a Todo instance."""
        todo = Todo.objects.create(title="Test Todo")
        self.assertEqual(todo.title, "Test Todo")
        self.assertFalse(todo.is_completed)
        self.assertEqual(str(todo), "Test Todo")

    def test_todo_title_max_length(self):
        """Test Todo title exceeding maximum length."""
        with self.assertRaises(ValidationError):
            todo = Todo(title="A" * 201)
            todo.full_clean()  # Trigger validation

    def test_todo_is_completed_default(self):
        """Test the default value of the is_completed field."""
        todo = Todo.objects.create(title="Another Todo")
        self.assertFalse(todo.is_completed)