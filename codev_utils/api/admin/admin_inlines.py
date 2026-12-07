from django.contrib import admin

from .. import models


class VersionInline(admin.TabularInline):
    model = models.Version

    extra = 1


class VersionSubscriptionInline(admin.TabularInline):
    model = models.Subscription
    extra = 1

    fields = ['version', 'subscriber', 'start_date', 'end_date']


class SubscriberSubscriptionInline(admin.TabularInline):
    model = models.Subscription
    extra = 1

    fields = ['version', 'start_date', 'end_date']
