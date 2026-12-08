from django.utils.translation import gettext_lazy as _
from djpwr.models.fields import ReusableForeignKey


class SubscriberForeignKey(ReusableForeignKey):
    model_label = 'api.Subscriber'
    verbose_name = _("Subscriber")


class VersionForeignKey(ReusableForeignKey):
    model_label = 'api.Version'
    verbose_name = _("Version")
