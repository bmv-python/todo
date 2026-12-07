from django.test import TestCase
from django.urls import reverse

from todo.forms import TaskForm
from todo.models import Tag, Task


class TodoTests(TestCase):
    def test_tag_str(self):
        tag = Tag.objects.create(name="work")
        self.assertEqual(str(tag), "work")

    def test_task_str(self):
        task = Task.objects.create(content="Buy milk")
        self.assertEqual(str(task), "Buy milk")

    def test_content_is_required(self):
        form = TaskForm(data={"content": ""})
        self.assertFalse(form.is_valid())
        self.assertIn("content", form.errors)

    def test_create_tag(self):
        response = self.client.post(reverse("todo:tag-create"), {"name": "work"})
        self.assertRedirects(response, reverse("todo:tag-list"))
        self.assertTrue(Tag.objects.filter(name="work").exists())

    def test_update_tag(self):
        tag = Tag.objects.create(name="old")
        response = self.client.post(
            reverse("todo:tag-update", args=[tag.pk]), {"name": "new"}
        )
        self.assertRedirects(response, reverse("todo:tag-list"))
        tag.refresh_from_db()
        self.assertEqual(tag.name, "new")

    def test_delete_tag(self):
        tag = Tag.objects.create(name="temp")
        response = self.client.post(reverse("todo:tag-delete", args=[tag.pk]))
        self.assertRedirects(response, reverse("todo:tag-list"))
        self.assertFalse(Tag.objects.filter(pk=tag.pk).exists())

    def test_create_task(self):
        tag = Tag.objects.create(name="work")
        response = self.client.post(
            reverse("todo:task-create"),
            {"content": "New task", "tags": [tag.pk]},
        )
        self.assertRedirects(response, reverse("todo:task-list"))
        task = Task.objects.get(content="New task")
        self.assertEqual(list(task.tags.all()), [tag])

    def test_update_task(self):
        task = Task.objects.create(content="Old")
        response = self.client.post(
            reverse("todo:task-update", args=[task.pk]),
            {"content": "Updated"},
        )
        self.assertRedirects(response, reverse("todo:task-list"))
        task.refresh_from_db()
        self.assertEqual(task.content, "Updated")

    def test_delete_task(self):
        task = Task.objects.create(content="To delete")
        response = self.client.post(reverse("todo:task-delete", args=[task.pk]))
        self.assertRedirects(response, reverse("todo:task-list"))
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())
