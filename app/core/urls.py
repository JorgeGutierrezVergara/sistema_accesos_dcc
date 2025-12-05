from debug_toolbar.toolbar import debug_toolbar_urls
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from core.common import CustomReleaseUserView, infoView

# from sso.views import login


urlpatterns = [
    path("tinymce/", include("tinymce.urls")),
    path("admin/", admin.site.urls),
    path("hijack/release/", CustomReleaseUserView.as_view(), name="release"),
    path("hijack/", include("hijack.urls")),
    path("sso/", include("sso.urls")),
    path("polls/", include("polls.urls")),
    path("cbvpolls/", include("cbvpolls.urls")),
    path("demo/", include("demo.urls")),
    path("info", infoView, name="info"),
    path("", include("accesos.urls")),
    path("accesos/", include("accesos.urls")),
    path("api/v0", include("api_cards.urls")),
    # cambio
    path("api/", include("accesos.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) + debug_toolbar_urls()
