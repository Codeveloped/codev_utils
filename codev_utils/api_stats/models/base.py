from django.db import models
from django.utils.translation import gettext_lazy as _

from codev_utils.api.model_fields import SubscriberForeignKey
from . import fields

OPTIONAL = {
    'null': True,
    'blank': True,
}


class SubscriberStat(models.Model):
    class Meta:
        abstract = True
        default_related_name = '%(app_label)s_subscriber_stats'

    date = models.DateField(_("Date"))
    # call_type = CallTypeForeignKey(CallType)
    subscriber = SubscriberForeignKey(on_delete=models.PROTECT, **OPTIONAL)

    request_count = models.PositiveIntegerField(_("Requests"))
    error_count = models.PositiveIntegerField(_("Errors"))
    cached_responses = models.PositiveIntegerField(_("Cached responses"))


class StatusCodeStat(models.Model):
    class Meta:
        abstract = True
        default_related_name = '%(app_label)s_status_code_stats'

    date = models.DateField(_("Date"))
    # call_type = CallTypeForeignKey(CallType)

    # status_code = StatusCodeForeignKey(StatusCode, **optional)
    request_count = models.PositiveIntegerField(_("Requests"))


class ResponseTimeStat(models.Model):
    class Meta:
        abstract = True
        default_related_name = '%(app_label)s_response_stats'

    date = models.DateField(_("Date"))
    # call_type = CallTypeForeignKey(CallType)

    request_count = models.PositiveIntegerField(_("Requests"))
    cached_responses = models.PositiveIntegerField(_("Cached responses"))

    response_50_percentile = fields.ResponseTimeField(_("50%"))
    response_95_percentile = fields.ResponseTimeField(_("95%"))
    response_99_percentile = fields.ResponseTimeField(_("99%"))
