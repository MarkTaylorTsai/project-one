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
            "mutation($id: ID!) { updateQuest(id: $id, input: {completed: true}) { quest { title completed } } }",
            variables={"id": quest_id},
        )
        self.assertResponseNoErrors(response)
        quest.refresh_from_db()
        self.assertTrue(quest.completed)
        self.assertEqual(quest.title, "Visit Ana")

        response = self.query("mutation($id: ID!) { deleteQuest(id: $id) { ok } }", variables={"id": quest_id})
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

    def test_queries_require_login(self):
        Quest.objects.create(title="Secret plan", category=self.category)
        response = self.query("{ allQuests { edges { node { title } } } }")
        self.assertResponseHasErrors(response)
        self.assertNotIn("Secret plan", response.content.decode())

        response = self.query(
            "query($id: ID!) { quest(id: $id) { title } }",
            variables={"id": to_global_id("QuestType", Quest.objects.get().pk)},
        )
        self.assertNotIn("Secret plan", response.content.decode())

    def test_query_filters(self):
        self.login()
        Quest.objects.create(title="Open", category=self.category)
        Quest.objects.create(title="Closed", category=self.category, completed=True)
        response = self.query("{ allQuests(completed: false) { edges { node { title } } } }")
        self.assertResponseNoErrors(response)
        titles = [e["node"]["title"] for e in json.loads(response.content)["data"]["allQuests"]["edges"]]
        self.assertEqual(titles, ["Open"])


class QuestGraphQLErrorTests(GraphQLTestCase):
    GRAPHQL_URL = "/graphql/"

    def setUp(self):
        user = get_user_model().objects.create_user("mark", "mark@example.com", "a-long-test-password")
        self.client.force_login(user)
        self.category = Category.objects.create(title="Service")

    def error_message(self, response):
        self.assertResponseHasErrors(response)
        return json.loads(response.content)["errors"][0]["message"]

    def test_bad_and_missing_ids(self):
        response = self.query('mutation { deleteQuest(id: "not-an-id") { ok } }')
        self.assertIn("Invalid QuestType id", self.error_message(response))

        wrong_type = to_global_id("CategoryType", self.category.pk)
        response = self.query("mutation($id: ID!) { deleteQuest(id: $id) { ok } }", variables={"id": wrong_type})
        self.assertIn("Invalid QuestType id", self.error_message(response))

        response = self.query('mutation { deleteCategory(id: "999") { ok } }')
        self.assertIn("Category not found", self.error_message(response))

    def test_title_validation(self):
        response = self.query('mutation { createCategory(title: "   ") { category { id } } }')
        self.assertIn("cannot be empty", self.error_message(response))

        long_title = "x" * 151
        response = self.query(
            "mutation($t: String!) { createCategory(title: $t) { category { id } } }", variables={"t": long_title}
        )
        self.assertIn("at most 150", self.error_message(response))

    def test_create_quest_needs_title_and_category(self):
        response = self.query('mutation { createQuest(input: {title: "Lonely"}) { quest { id } } }')
        self.assertIn("required", self.error_message(response))
        self.assertFalse(Quest.objects.exists())

    def test_delete_category_removes_its_quests(self):
        Quest.objects.create(title="Visit", category=self.category)
        response = self.query(f'mutation {{ deleteCategory(id: "{self.category.pk}") {{ ok }} }}')
        self.assertResponseNoErrors(response)
        self.assertFalse(Quest.objects.exists())
