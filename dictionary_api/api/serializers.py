from rest_framework import serializers
from .models import SearchHistory, FavoriteWord, WordCache, AIExplanation


class SearchHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SearchHistory
        fields = ['word', 'timestamp']


class FavoriteWordSerializer(serializers.ModelSerializer):
    class Meta:
        model = FavoriteWord
        fields = ['word', 'added_at', 'definition']


class WordCacheSerializer(serializers.ModelSerializer):
    class Meta:
        model = WordCache
        fields = ['word', 'data', 'cached_at']


class AIExplanationSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIExplanation
        fields = ['word', 'explanation_type', 'explanation', 'created_at']
