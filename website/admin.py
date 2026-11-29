from django.contrib import admin

from .models import Comment, Follow, Message, Notification, Post, Profile, Story


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "full_name", "is_verified")
    search_fields = ("user__username", "full_name")


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("id", "author", "location", "created_at")
    search_fields = ("caption", "author__username")
    list_filter = ("created_at",)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("author", "post", "text", "created_at")


admin.site.register(Follow)
admin.site.register(Story)
admin.site.register(Message)
admin.site.register(Notification)
