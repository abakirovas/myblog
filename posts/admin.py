from django.contrib import admin
from .models import Category, Post, Comment

# --- CategoryAdmin ---
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


# --- PostAdmin ---
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'published', 'created_at')
    list_filter = ('published', 'category')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('created_at',)


# --- CommentAdmin ---
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('topic', 'post', 'published', 'created_at')
    list_filter = ('published', 'created_at')
    search_fields = ('topic', 'content')
    readonly_fields = ('created_at',)
