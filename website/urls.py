from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("explore/", views.explore, name="explore"),

    # Posts
    path("create/", views.post_create, name="post_create"),
    path("p/<int:pk>/", views.post_detail, name="post_detail"),
    path("p/<int:pk>/like/", views.post_like, name="post_like"),
    path("p/<int:pk>/save/", views.post_save, name="post_save"),
    path("p/<int:pk>/delete/", views.post_delete, name="post_delete"),
    path("comments/<int:pk>/delete/", views.comment_delete, name="comment_delete"),

    # Stories
    path("stories/create/", views.story_create, name="story_create"),
    path("stories/<str:username>/", views.story_view, name="story_view"),

    # Activity & messages
    path("notifications/", views.notifications, name="notifications"),
    path("direct/inbox/", views.inbox, name="inbox"),
    path("direct/t/<str:username>/", views.thread, name="thread"),

    # Accounts
    path("accounts/login/", views.login_view, name="login"),
    path("accounts/signup/", views.signup, name="signup"),
    path("accounts/logout/", views.logout_view, name="logout"),
    path("accounts/edit/", views.edit_profile, name="edit_profile"),

    # Info pages
    path("about/", views.about, name="about"),
    path("help/", views.help_page, name="help"),
    path("privacy/", views.privacy, name="privacy"),

    # Profiles — keep these last so /<username>/ doesn't shadow other routes.
    path("<str:username>/", views.profile, name="profile"),
    path("<str:username>/saved/", views.profile, {"tab": "saved"}, name="profile_saved"),
    path("<str:username>/tagged/", views.profile, {"tab": "tagged"}, name="profile_tagged"),
    path("<str:username>/followers/", views.follow_list, {"kind": "followers"}, name="followers"),
    path("<str:username>/following/", views.follow_list, {"kind": "following"}, name="following"),
    path("<str:username>/follow/", views.follow_toggle, name="follow_toggle"),
]
