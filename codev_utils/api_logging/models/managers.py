from django.db.models.manager import Manager
from lib.models.managers import QueryManager, from_queryset, LargeTableQuerySet


class BaseOptionManager(Manager):
    def from_value(self, value):
        instance, _ = self.get_or_create(value=value)

        return instance


class APICallQuerySet(LargeTableQuerySet):
    pass


class APICallManager(from_queryset(APICallQuerySet)):
    pass
