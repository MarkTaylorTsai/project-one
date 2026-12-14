from graphene import relay
from graphene_django import DjangoObjectType

from quest.models import Category, Quest
from quest.permissions import require_login


class LoginRequiredMixin:
    """Only logged-in users can read categories and quests, by id or in lists."""

    @classmethod
    def get_queryset(cls, queryset, info):
        require_login(info)
        return queryset


class CategoryType(LoginRequiredMixin, DjangoObjectType):
    class Meta:
        model = Category
        fields = ["id", "title", "quests"]
        filter_fields = {
            "title": ["exact", "icontains"],
        }
        interfaces = (relay.Node,)


class QuestType(LoginRequiredMixin, DjangoObjectType):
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
