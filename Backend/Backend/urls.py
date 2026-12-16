from django.conf import settings
from django.contrib import admin
from django.http import HttpResponseNotFound
from django.template import TemplateDoesNotExist
from django.template.loader import get_template
from django.urls import include, path, re_path
from django.views.generic import TemplateView
from rest_framework_simplejwt.views import TokenBlacklistView, TokenRefreshView

from management.views import ThrottledTokenObtainPairView

admin.site.site_header = "Legume Doctor administration"
admin.site.site_title = "Legume Doctor admin"


def spa_view(request, *args, **kwargs):
    """Serve the built web app for any non-API route (client-side routing)."""
    try:
        get_template("index.html")
    except TemplateDoesNotExist:
        return HttpResponseNotFound("Web app not built. Run `npm run build` in bean-plant-diseases/.")
    return TemplateView.as_view(template_name="index.html")(request, *args, **kwargs)


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/token/", ThrottledTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/token/logout/", TokenBlacklistView.as_view(), name="token_blacklist"),
    path("api/", include("management.urls")),
    # Everything else that is not api/, admin/, assets/ or media/ goes to the SPA.
    re_path(r"^(?!api/|admin/|assets/|media/).*$", spa_view, name="spa"),
]

if settings.DEBUG:
    from django.conf.urls.static import static

    urlpatterns = static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) + urlpatterns
