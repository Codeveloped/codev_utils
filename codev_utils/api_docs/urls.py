from django.urls import re_path
from apps.apidocs import views

urlpatterns = [
    re_path(r'^(?P<api_package>[\w\._]+)/$',
        views.content,
        name='api_docs'),
]
