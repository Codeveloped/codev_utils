import os

import markdown
from django.shortcuts import render
from django.conf import settings
from django.views.generic.base import TemplateView


def content(request, api_package):

    base_path = settings.PROJECT_PATH
    md_path = os.path.join(base_path, api_package.replace(".", "/"), 'apidoc.md')

    try:
        md_content = open(md_path, 'r').read()
    except Exception as exc:
        md_content = "No documentation here {} {}".format(md_path, exc)

    return render(request, 'api_docs/api_doc.html', {'content': md_content})


class BaseDocumentationView(TemplateView):
    template_name = 'api_docs/api_doc.html'
    url_pattern = r'^docs/((?P<filename>\w+)/)?'

    documentation_path = ''

    def get_context_data(self, **kwargs):
        context = super(BaseDocumentationView, self).get_context_data(**kwargs)

        filename = (self.kwargs.get('filename') or 'index') + '.md'

        base_path = settings.PROJECT_PATH
        md_path = os.path.join(base_path, self.documentation_path, 'docs', filename)

        try:
            md_content = open(md_path, 'r').read()
        except Exception as exc:
            md_content = "No documentation here: {}".format(os.path.join(
                self.documentation_path, 'docs', filename))

        # https://python-markdown.github.io/extensions/
        context['content'] = markdown.markdown(md_content, extensions=[
            'extra', 'codehilite',
        ])

        return context


class DocumentationView(BaseDocumentationView):
    url_pattern = r'^api/docs/((?P<filename>\w+)/)?'

    documentation_path = 'apps/api_docs'
