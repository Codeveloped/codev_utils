import json

from django.http import HttpResponse
from django.core.serializers.json import DjangoJSONEncoder


class IndentedJSONResponse(HttpResponse):
    def __init__(self, content, mimetype='application/json', *args, **kwargs):
        self.json_content = json.dumps(content, cls=DjangoJSONEncoder, indent=2)

        super(IndentedJSONResponse, self).__init__(
            self.json_content, mimetype, *args, **kwargs
        )
