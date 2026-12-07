import datetime

from django.db import models
from django.utils.translation import gettext_lazy as _
from lib.models import nullable

from codev_utils.api_logging import choices, managers


class BaseOption(models.Model):
    class Meta:
        ordering = ['value']
        abstract = True

    value = models.CharField(_("Value"), max_length=32, unique=True)

    objects = managers.BaseOptionManager()

    def __str__(self):
        return self.value


class SmallTableBaseOption(BaseOption):
    """Option with less than 32K choices"""

    class Meta:
        abstract = True

    id = models.SmallAutoField(primary_key=True)


class Source(SmallTableBaseOption):
    class Meta:
        verbose_name = _("Source")
        verbose_name_plural = _("Sources")

        abstract = True


class Destination(SmallTableBaseOption):
    class Meta:
        verbose_name = _("Destination")
        verbose_name_plural = _("Destinations")

        abstract = True


class CallType(SmallTableBaseOption):
    class Meta:
        verbose_name = _("Call type")
        verbose_name_plural = _("Call types")
        abstract = True

    value = models.CharField(_("Value"), max_length=128, unique=True)


class URL(BaseOption):
    class Meta:
        ordering = ['value']
        abstract = True

    value = models.CharField(_("Value"), max_length=1024, unique=True)


class StatusCode(SmallTableBaseOption):
    class Meta:
        verbose_name = _("Status code")
        verbose_name_plural = _("Status codes")
        abstract = True

    value = models.CharField(_("Value"), max_length=6, unique=True)


class APICall(models.Model):
    class Meta:
        abstract = True
        default_related_name = '%(app_label)s_api_calls'

    created = models.DateTimeField(
        _("Created"), auto_now_add=True, editable=False, db_index=True
    )

    # source = SourceForeignKey(Source)
    # destination = DestinationForeignKey(Destination)
    # call_type = CallTypeForeignKey(CallType)

    # url = URLForeignKey(URL)
    method = models.CharField(
        _("HTTP method"), choices=choices.HTTPMethods.choices, max_length=8
    )
    body = models.TextField(_("Request body"), blank=True, default="")

    request_duration = models.DecimalField(
        max_digits=6, decimal_places=3, null=True, blank=True
    )
    response = models.TextField(_("Response body"), blank=True, default="")
    # status_code = StatusCodeForeignKey(StatusCode, **optional)

    objects = managers.APICallManager()

    def __init__(self, *args, **kwargs):
        self._started = datetime.datetime.now()

        super().__init__(*args, **kwargs)

    def save(self, *args, **kwargs):
        elapsed = datetime.datetime.now() - self._started

        # Reduce elapsed precision from microseconds to milliseconds before saving
        self.request_duration = int(elapsed.total_seconds() * 1000) / 1000.0

        return super().save(*args, **kwargs)
