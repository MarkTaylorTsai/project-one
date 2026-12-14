import json

from django.contrib.auth import get_user_model
from graphene_django.utils.testing import GraphQLTestCase
from graphql_relay import to_global_id

from quest.models import Category, Quest


class QuestGraphQLTests(GraphQLTestCase):
    GRAPHQL_URL = "/graphql/"

    def setUp(self):
        self.user = get_user_model().objects.create_user("mark", "mark@example.com", "a-long-test-password")
        self.category = Category.objects.create(title="Service")

    def login(self):
        self.client.force_login(self.user)

    def test_mutations_require_login(self):
        response = self.query('mutation { createCategory(title: "Study") { category { title } } }')
        self.assertResponseHasErrors(response)
        self.assertFalse(Category.objects.filter(title="Study").exists())

    def test_create_update_and_delete_quest(self):
        self.login()
        response = self.query(
            """
            mutation($input: QuestInput!) {
              createQuest(input: $input) { quest { id title completed category { title } } }
            }
            """,
            variables={"input": {"title": "Visit Ana", "category": str(self.category.pk), "dueDate": "2030-01-01"}},
        )
        self.assertResponseNoErrors(response)
        quest_id = json.loads(response.content)["data"]["createQuest"]["quest"]["id"]
        quest = Quest.objects.get()
        self.assertEqual(quest.due_date.isoformat(), "2030-01-01")

        # Partial update with the relay id: only `completed` changes.
        response = self.query(
            'mutation($id: ID!) { updateQuest(id: $id, input: {completed: true}) { quest { title completed } } }',
            variables={"id": quest_id},
        )
        self.assertResponseNoErrors(response)
        quest.refresh_from_db()
        self.assertTrue(quest.completed)
        self.assertEqual(quest.title, "Visit Ana")

        response = self.query(
            "mutation($id: ID!) { deleteQuest(id: $id) { ok } }", variables={"id": quest_id}
        )
        self.assertResponseNoErrors(response)
        self.assertFalse(Quest.objects.exists())

    def test_category_rules(self):
        self.login()
        response = self.query('mutation { createCategory(title: "service") { category { id } } }')
        self.assertResponseHasErrors(response)  # duplicate, ignoring case
        response = self.query(
            'mutation($id: ID!) { updateCategory(id: $id, title: "Teaching") { category { title } } }',
            variables={"id": to_global_id("CategoryType", self.category.pk)},
        )
        self.assertResponseNoErrors(response)
        self.category.refresh_from_db()
        self.assertEqual(self.category.title, "Teaching")

    def test_query_filters(self):
        Quest.objects.create(title="Open", category=self.category)
        Quest.objects.create(title="Closed", category=self.category, completed=True)
        response = self.query("{ allQuests(completed: false) { edges { node { title } } } }")
        self.assertResponseNoErrors(response)
        titles = [e["node"]["title"] for e in json.loads(response.content)["data"]["allQuests"]["edges"]]
        self.assertEqual(titles, ["Open"])
