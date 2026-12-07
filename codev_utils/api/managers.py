from djpwr_models import PowerQuerySet, attr_filter, from_queryset


class SubscriptionQuerySet(PowerQuerySet):
    with_end_date = attr_filter('end_date__isnull', True)
    without_end_date = attr_filter('end_date__isnull', False)


class SubscriptionManager(from_queryset(SubscriptionQuerySet)):
    pass
