from django.db import models
from django.utils.translation import gettext_lazy as _


class ProtectedForeignKey(models.ForeignKey):
    def __init__(self, *args, **kwargs):
        kwargs['on_delete'] = models.PROTECT

        super().__init__(
            *args, **kwargs
        )


class SourceForeignKey(ProtectedForeignKey):
    def __init__(self, *args, **kwargs):
        kwargs['verbose_name'] = _("Source")

        super().__init__(*args, **kwargs)


class DestinationForeignKey(ProtectedForeignKey):
    def __init__(self, *args, **kwargs):
        kwargs['verbose_name'] = _("Destination")

        super().__init__(*args, **kwargs)


class URLForeignKey(ProtectedForeignKey):
    def __init__(self, *args, **kwargs):
        kwargs['verbose_name'] = _("URL")

        super().__init__(*args, **kwargs)


class CallTypeForeignKey(ProtectedForeignKey):
    def __init__(self, *args, **kwargs):
        kwargs['verbose_name'] = _("Call type")

        super().__init__(*args, **kwargs)


class StatusCodeForeignKey(ProtectedForeignKey):
    def __init__(self, *args, **kwargs):
        kwargs['verbose_name'] = _("StatusCode")

        super().__init__(*args, **kwargs)
