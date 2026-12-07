import uuid

from django.db import models
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from . import managers


class BaseSubscriber(models.Model):
    class Meta:
        abstract = True
        ordering = ["slug"]

    name = models.CharField(
        verbose_name=_("Name"),
        max_length=64,
        unique=True,
    )

    slug = models.CharField(
        verbose_name=_("Value"),
        max_length=64,
        unique=True,
    )

    # token = models.UUIDField(
    #     verbose_name=_("Token"),
    #     unique=True,
    #     default=uuid.uuid4,
    # )

    def __str__(self):
        return self.slug

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Subscriber(BaseSubscriber):
    pass


class SubscriberSettings(models.Model):

    subscriber = models.OneToOneField(
        Subscriber, verbose_name=_("Subscriber"),
        on_delete=models.CASCADE,
    )


class API(models.Model):
    name = models.CharField(
        verbose_name=_("Name"),
        max_length=64,
        unique=True,
    )

    slug = models.CharField(
        verbose_name=_("Value"),
        max_length=64,
        unique=True,
    )

    class Meta:
        ordering = ["slug"]

    def __str__(self):
        return u"{} ({})".format(self.name, self.slug)


class Version(models.Model):
    api = models.ForeignKey(
        "api.API",
        verbose_name=_("API"),
        related_name="versions",
        on_delete=models.CASCADE,
    )

    value = models.CharField(verbose_name=_("Value"), max_length=64)

    class Meta:
        unique_together = [
            ["value", "api"],
        ]

        ordering = ["api", "value"]

    def __str__(self):
        return u"/{}/{}/".format(self.api.slug, self.value)


class Subscription(models.Model):
    version = models.ForeignKey(
        "api.Version",
        verbose_name=_("Version"),
        related_name="subscriptions",
        on_delete=models.CASCADE,
    )

    subscriber = models.ForeignKey(
        "api.Subscriber",
        verbose_name=_("Subscriber"),
        related_name="subscriptions",
        on_delete=models.CASCADE,
    )

    start_date = models.DateField(verbose_name=_("Start date"))
    end_date = models.DateField(verbose_name=_("End date"), null=True, blank=True)

    objects = managers.SubscriptionManager()

    class Meta:
        ordering = ["subscriber", "version"]
        unique_together = [
            ["subscriber", "version"],
        ]

    def __str__(self):
        return u"{} {}".format(self.version, self.subscriber)
