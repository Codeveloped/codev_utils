import re
import uuid

from datetime import date

from django.db.models.query_utils import Q

from .. import models, exceptions


class HasSubscription:

    # This method is defined so it can be overridden in e.g. the vehicle view
    def subscription_from_request(self, request):
        return subscription_from_request(request)

    def check_permission(self, request):
        try:
            subscription = self.subscription_from_request(request)
        except auth_exceptions.AuthHeaderMissing:
            raise PermissionDenied("authorization_header_missing")
        except auth_exceptions.BearerMissing:
            raise PermissionDenied("invalid_header_bearer")
        except auth_exceptions.InvalidHeaderStructure:
            raise PermissionDenied("invalid_header")
        except auth_exceptions.InvalidToken:
            raise PermissionDenied("invalid_token")
        except auth_exceptions.SubscriberNotFound:
            raise PermissionDenied("invalid_subscriber")
        except auth_exceptions.SubscriptionNotFound:
            raise PermissionDenied("invalid_subscription")

        return subscription


class APIAuthClient:
    @classmethod
    def subscriber_from_request(cls, request):
        auth_header = request.META.get("HTTP_AUTHORIZATION")

        if not auth_header:
            raise exceptions.AuthHeaderMissing('authorization_header_missing')

        parts = auth_header.split()

        if parts[0].lower() != "bearer":
            raise exceptions.BearerMissing('invalid_header_bearer')
        elif len(parts) != 2:
            raise exceptions.InvalidHeaderStructure('invalid_header_structure')

        token = parts[1]

        return cls.subscriber_from_token(token)

    @classmethod
    def subscriber_from_token(cls, token: str) -> models.Subscriber:
        try:
            token = uuid.UUID(token.strip())
        except ValueError:
            raise exceptions.InvalidToken()

        try:
            return models.Subscriber.objects.get(token=token)
        except models.Subscriber.DoesNotExist:
            raise exceptions.SubscriberNotFound('invalid_subscriber')

    @classmethod
    def subscriber_from_request_or_none(cls, request):
        try:
            return cls.subscriber_from_request(request)
        except exceptions.SubscriptionError:
            pass

    @classmethod
    def subscription_from_request(cls, request, partner=False):
        subscriber = cls.subscriber_from_request(request)

        try:
            # /api/vehicles/1.0/options
            path = request.path.split("/")

            version = path[3]
            slug = path[2]

            # /[partner]/api/inspections/optical_state/1.0/options
            if partner:
                # path = [path[0], path[2], f"{path[1]}/{path[3]}"]+path[4:]
                # partner = path[0]
                version_matches = [
                    i for i, item in enumerate(path) if re.match(r'\d+\.\d+', item)
                ]
                if len(version_matches) == 1:
                    version_index = version_matches[0]
                    version = path[version_index]
                    snip = path[:version_index]
                    slug = '/'.join(
                        [
                            snip[1],
                        ]
                        + snip[3:]
                    )
                else:
                    raise exceptions.APIVersionNotFound()

            return models.Subscription.objects.get(
                Q(subscriber=subscriber)
                & Q(version__api__slug=slug)
                & Q(version__value=version)
                & Q(start_date__lte=date.today())
                & (Q(end_date__gt=date.today()) | Q(end_date=None))
            )
        except models.Subscription.DoesNotExist:
            raise exceptions.SubscriptionNotFound()