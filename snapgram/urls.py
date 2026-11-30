from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    path("admin/", admin.site.urls),
]

if settings.DEBUG:
    # Serve user-uploaded images (posts, avatars, stories) during development.
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif settings.ON_VERCEL:
    # Small demo deployment: let Django serve the uploaded images itself.
    urlpatterns += [
        re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
    ]

# Keep the site routes last: they include the catch-all /<username>/ profile URL.
urlpatterns += [path("", include("website.urls"))]
