from django.contrib import admin
from .models import SearchHistory, FavoriteWord, WordCache, AIExplanation


@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ('word', 'timestamp')
    search_fields = ('word',)
    list_filter = ('timestamp',)
    readonly_fields = ('timestamp',)


@admin.register(FavoriteWord)
class FavoriteWordAdmin(admin.ModelAdmin):
    list_display = ('word', 'added_at')
    search_fields = ('word',)
    list_filter = ('added_at',)
    readonly_fields = ('added_at',)


@admin.register(WordCache)
class WordCacheAdmin(admin.ModelAdmin):
    list_display = ('word', 'cached_at')
    search_fields = ('word',)
    list_filter = ('cached_at',)
    readonly_fields = ('cached_at',)


@admin.register(AIExplanation)
class AIExplanationAdmin(admin.ModelAdmin):
    list_display = ('word', 'explanation_type', 'created_at')
    search_fields = ('word',)
    list_filter = ('explanation_type', 'created_at')
    readonly_fields = ('created_at',)
