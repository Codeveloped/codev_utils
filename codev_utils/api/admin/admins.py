import datetime

from django.contrib import admin
from django.db.models import Q
from django.utils.translation import gettext as _

from . import admin_inlines, admin_filters


class APIAdmin(admin.ModelAdmin):
    list_display = ['slug', 'name']

    inlines = [admin_inlines.VersionInline]


class VersionAdmin(admin.ModelAdmin):
    list_display = ['api', 'value', 'deprecated', 'subscription_count']
    list_filter = ['deprecated']

    inlines = [admin_inlines.VersionSubscriptionInline]

    def subscription_count(self, obj):
        return obj.subscriptions.filter(
            Q(end_date__isnull=True) | Q(end_date__gt=datetime.date.today())
        ).count()

    subscription_count.short_description = _("Subscriptions")


class SubscriberAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'token']
    readonly_fields = ['token']

    inlines = [admin_inlines.SubscriberSubscriptionInline]


class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['subscriber', 'version', 'start_date', 'end_date']

    list_filter = [
        admin_filters.WithEndDateFilter,
        'subscriber',
        'version',
    ]


class SubscriberSettingsAdmin(admin.ModelAdmin):
    list_display = ['subscriber']


