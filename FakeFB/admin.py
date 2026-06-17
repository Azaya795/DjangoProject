from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User
from .models import Group as FakeFBGroup
from .models import GroupMember, Post, Comment, Like


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'is_staff', 'created_at']
    search_fields = ['username', 'email']
    list_filter = ['is_staff', 'is_active']
    fieldsets = UserAdmin.fieldsets + (
        ('Нэмэлт', {'fields': ('bio', 'avatar')}),
    )


@admin.register(FakeFBGroup)
class GroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'creator', 'is_private', 'created_at']
    search_fields = ['name']
    list_filter = ['is_private']


@admin.register(GroupMember)
class GroupMemberAdmin(admin.ModelAdmin):
    list_display = ['user', 'group', 'role', 'joined_at']
    list_filter = ['role']
    search_fields = ['user__username', 'group__name']


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['author', 'group', 'content_preview', 'created_at']
    search_fields = ['author__username', 'content']
    list_filter = ['group', 'created_at']

    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Агуулга'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'post', 'content', 'created_at']
    search_fields = ['author__username', 'content']


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'created_at']