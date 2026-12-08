from django.db import models
from django.utils.translation import gettext_lazy as _

from . import hashes


class RandomHashBase53Field(models.CharField):
    def __init__(self, *args, **kwargs):
        kwargs['max_length'] = kwargs.get('max_length', 6)
        kwargs['verbose_name'] = kwargs.get('verbose_name', _("Hash"))
        kwargs['default'] = lambda: hashes.random_hash(
            kwargs['max_length'], charset=hashes.BASE_53
        )

        super().__init__(*args, **kwargs)


class RandomHashBase34Field(models.CharField):
    def __init__(self, *args, **kwargs):
        kwargs['max_length'] = kwargs.get('max_length', 12)
        kwargs['verbose_name'] = kwargs.get('verbose_name', _("Hash"))
        kwargs['default'] = lambda: hashes.random_hash(
            kwargs['max_length'], charset=hashes.BASE_34
        )

        super().__init__(*args, **kwargs)
