from django.contrib import admin
from django.utils.translation import gettext_lazy as _


class WithEndDateFilter(admin.SimpleListFilter):
    title = _("With end date")
    parameter_name = 'end_date'

    def lookups(self, request, model_admin):
        return [
            (1, _("Yes")),
            (0, _("No")),
        ]

    def queryset(self, request, queryset):
        if str(self.value()) ==  '1':
            return queryset.without_end_date()
        elif str(self.value()) == '0':
            return queryset.with_end_date()

        return queryset
