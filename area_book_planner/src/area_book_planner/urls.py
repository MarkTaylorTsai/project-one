"""URL configuration for area_book_planner."""

from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from django.views.generic import RedirectView
from graphene_django.views import GraphQLView

from area_book_planner.views import health_view, home_view

urlpatterns = [
    path("", home_view, name="home"),
    path("healthz", health_view, name="health"),
    path("people/", include("people.urls")),
    # Old address of the "add person" form.
    path("create", RedirectView.as_view(pattern_name="people:create", permanent=True)),
    path("accounts/login/", auth_views.LoginView.as_view(), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("admin/", admin.site.urls),
    # The GraphiQL explorer is only shown in debug mode. CSRF stays enabled:
    # API clients must send the csrftoken cookie value in the X-CSRFToken header.
    path("graphql/", GraphQLView.as_view(graphiql=settings.DEBUG)),
]

if settings.DEBUG:
    from django.contrib.staticfiles.urls import staticfiles_urlpatterns

    urlpatterns += staticfiles_urlpatterns()

if getattr(settings, "USE_DEBUG_TOOLBAR", False):
    urlpatterns = [path("__debug__/", include("debug_toolbar.urls")), *urlpatterns]
