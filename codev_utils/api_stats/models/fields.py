from django.db import models


class ResponseTimeField(models.DecimalField):
    def __init__(self, *args, **kwargs):
        kwargs['max_digits'] = 6
        kwargs['decimal_places'] = 3

        super().__init__(*args, **kwargs)
