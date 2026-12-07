from django.contrib import admin

from . import admins
from .. import models


admin.site.register(models.API, admins.APIAdmin)
admin.site.register(models.Version, admins.VersionAdmin)
admin.site.register(models.Subscriber, admins.SubscriberAdmin)
admin.site.register(models.Subscription, admins.SubscriptionAdmin)
admin.site.register(models.SubscriberSettings, admins.SubscriberSettingsAdmin)
