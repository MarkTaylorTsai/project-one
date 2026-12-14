from datetime import date

from django.test import TestCase

from quest.models import Category, Quest


class QuestModelTests(TestCase):
    def test_defaults_and_related_name(self):
        category = Category.objects.create(title="Service")
        quest = Quest.objects.create(title="Visit Ana", category=category)
        self.assertFalse(quest.completed)
        self.assertIsNone(quest.due_date)
        self.assertEqual(quest.created_at, date.today())
        self.assertEqual(list(category.quests.all()), [quest])
        self.assertEqual(str(quest), "Visit Ana")
        self.assertEqual(str(category), "Service")

    def test_open_quests_sort_first(self):
        category = Category.objects.create(title="Study")
        done = Quest.objects.create(title="Done", category=category, completed=True)
        later = Quest.objects.create(title="Later", category=category, due_date=date(2030, 1, 2))
        sooner = Quest.objects.create(title="Sooner", category=category, due_date=date(2030, 1, 1))
        self.assertEqual(list(Quest.objects.all()), [sooner, later, done])
