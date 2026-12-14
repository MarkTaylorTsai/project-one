"""GraphQL mutations for categories and quests.

IDs may be given either as the relay global IDs returned by the queries
(e.g. "UXVlc3RUeXBlOjE=") or as plain database IDs ("1"). All mutations
require a logged-in user.
"""
import graphene
from graphql import GraphQLError
from graphql_relay import from_global_id

from quest.models import Category, Quest
from quest.types import CategoryType, QuestType


def to_pk(value, type_name):
    """Accept a plain database id or a relay global id for `type_name`."""
    value = str(value)
    if value.isdigit():
        return int(value)
    try:
        decoded_type, pk = from_global_id(value)
    except Exception:
        decoded_type, pk = None, None
    if decoded_type != type_name or not str(pk).isdigit():
        raise GraphQLError(f"Invalid {type_name} id: {value}")
    return int(pk)


def get_or_error(model, value, type_name):
    try:
        return model.objects.get(pk=to_pk(value, type_name))
    except model.DoesNotExist:
        raise GraphQLError(f"{model.__name__} not found: {value}") from None


def require_login(info):
    if not info.context.user.is_authenticated:
        raise GraphQLError("You must be logged in.")


def clean_title(title):
    title = (title or "").strip()
    if not title:
        raise GraphQLError("Title cannot be empty.")
    if len(title) > 150:
        raise GraphQLError("Title must be at most 150 characters.")
    return title


class CreateCategory(graphene.Mutation):
    class Arguments:
        title = graphene.String(required=True)

    category = graphene.Field(CategoryType)

    @classmethod
    def mutate(cls, root, info, title):
        require_login(info)
        title = clean_title(title)
        if Category.objects.filter(title__iexact=title).exists():
            raise GraphQLError(f'Category "{title}" already exists.')
        return CreateCategory(category=Category.objects.create(title=title))


class UpdateCategory(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        title = graphene.String(required=True)

    category = graphene.Field(CategoryType)

    @classmethod
    def mutate(cls, root, info, id, title):
        require_login(info)
        category = get_or_error(Category, id, "CategoryType")
        title = clean_title(title)
        if Category.objects.filter(title__iexact=title).exclude(pk=category.pk).exists():
            raise GraphQLError(f'Category "{title}" already exists.')
        category.title = title
        category.save()
        return UpdateCategory(category=category)


class DeleteCategory(graphene.Mutation):
    """Deletes the category and every quest in it."""

    class Arguments:
        id = graphene.ID(required=True)

    ok = graphene.Boolean()

    @classmethod
    def mutate(cls, root, info, id):
        require_login(info)
        get_or_error(Category, id, "CategoryType").delete()
        return DeleteCategory(ok=True)


class QuestInput(graphene.InputObjectType):
    title = graphene.String()
    description = graphene.String()
    category = graphene.ID(description="Category id (relay or database id)")
    completed = graphene.Boolean()
    due_date = graphene.Date()


def apply_quest_input(quest, data):
    """Copy the fields present in `data` onto `quest`."""
    if "title" in data:
        quest.title = clean_title(data["title"])
    if "description" in data:
        quest.description = data["description"] or ""
    if "category" in data:
        if data["category"] is None:
            raise GraphQLError("Category cannot be empty.")
        quest.category = get_or_error(Category, data["category"], "CategoryType")
    if "completed" in data and data["completed"] is not None:
        quest.completed = data["completed"]
    if "due_date" in data:
        quest.due_date = data["due_date"]


class CreateQuest(graphene.Mutation):
    class Arguments:
        input = QuestInput(required=True)

    quest = graphene.Field(QuestType)

    @classmethod
    def mutate(cls, root, info, input):
        require_login(info)
        if not input.get("title") or not input.get("category"):
            raise GraphQLError("title and category are required.")
        quest = Quest()
        apply_quest_input(quest, input)
        quest.save()
        return CreateQuest(quest=quest)


class UpdateQuest(graphene.Mutation):
    """Updates only the fields that are given."""

    class Arguments:
        id = graphene.ID(required=True)
        input = QuestInput(required=True)

    quest = graphene.Field(QuestType)

    @classmethod
    def mutate(cls, root, info, id, input):
        require_login(info)
        quest = get_or_error(Quest, id, "QuestType")
        apply_quest_input(quest, input)
        quest.save()
        return UpdateQuest(quest=quest)


class DeleteQuest(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    ok = graphene.Boolean()

    @classmethod
    def mutate(cls, root, info, id):
        require_login(info)
        get_or_error(Quest, id, "QuestType").delete()
        return DeleteQuest(ok=True)


class Mutation(graphene.ObjectType):
    create_category = CreateCategory.Field()
    update_category = UpdateCategory.Field()
    delete_category = DeleteCategory.Field()
    create_quest = CreateQuest.Field()
    update_quest = UpdateQuest.Field()
    delete_quest = DeleteQuest.Field()
