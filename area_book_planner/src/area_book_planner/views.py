from django.shortcuts import render

from people.models import Person
from quest.models import Quest


def home_view(request):
    context = {}
    if request.user.is_authenticated:
        open_quests = Quest.objects.filter(completed=False).select_related("category")
        context = {
            "people_count": Person.objects.count(),
            "recent_people": Person.objects.order_by("-created_at")[:5],
            "open_quest_count": open_quests.count(),
            "done_quest_count": Quest.objects.filter(completed=True).count(),
            "open_quests": open_quests[:10],
        }
    return render(request, "home.html", context)
