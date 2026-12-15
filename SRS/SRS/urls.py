"""
URL configuration for SRS project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
import os

from django.conf import settings
from django.contrib import admin
from django.urls import path, include, re_path
from django.templatetags.static import static
from django.views.generic import RedirectView
from django.views.static import serve


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls')),
    # Browsers ask for /favicon.ico on every page; send them to the site icon.
    path('favicon.ico', RedirectView.as_view(url=static('images/srs.jpg'), permanent=True)),
]

# Without Azure storage, uploads live on local disk; serve them directly
# (fine for the demo deployment, not for heavy production traffic).
if not os.getenv('AZURE_ACCOUNT_KEY'):
    urlpatterns += [re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT})]
