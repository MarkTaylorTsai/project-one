"""Access rules shared by the quest GraphQL queries and mutations."""

from graphql import GraphQLError


def require_login(info):
    """Raise a GraphQL error unless the request comes from a logged-in user."""
    if not info.context.user.is_authenticated:
        raise GraphQLError("You must be logged in.")
