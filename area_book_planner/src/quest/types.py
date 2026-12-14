from graphene import relay
from graphene_django import DjangoObjectType

from quest.models import Category, Quest


class CategoryType(DjangoObjectType):
    class Meta:
        model = Category
        fields = ["id", "title", "quests"]
        filter_fields = {
            "title": ["exact", "icontains"],
        }
        interfaces = (relay.Node,)


class QuestType(DjangoObjectType):
    class Meta:
        model = Quest
        fields = ["id", "title", "description", "category", "completed", "due_date", "created_at"]
        filter_fields = {
            "title": ["exact", "icontains", "istartswith"],
            "description": ["exact", "icontains"],
            "category": ["exact"],
            "category__title": ["exact"],
            "completed": ["exact"],
            "due_date": ["exact", "lte", "gte"],
        }
        interfaces = (relay.Node,)
