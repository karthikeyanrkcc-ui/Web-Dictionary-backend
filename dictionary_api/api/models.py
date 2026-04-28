from django.db import models
from django.utils import timezone

class SearchHistory(models.Model):
    """Store user search history"""
    word = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = "Search Histories"
    
    def __str__(self):
        return f"{self.word} - {self.timestamp}"


class FavoriteWord(models.Model):
    """Store user favorite words"""
    word = models.CharField(max_length=100, unique=True)
    added_at = models.DateTimeField(auto_now_add=True)
    definition = models.TextField(null=True, blank=True)
    
    class Meta:
        ordering = ['-added_at']
    
    def __str__(self):
        return self.word


class WordCache(models.Model):
    """Cache word definitions from Free Dictionary API"""
    word = models.CharField(max_length=100, unique=True)
    data = models.JSONField()
    cached_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Word Caches"
    
    def __str__(self):
        return self.word


class AIExplanation(models.Model):
    """Cache AI-generated explanations"""
    EXPLANATION_TYPES = [
        ('simple', 'Simple'),
        ('advanced', 'Advanced'),
    ]
    
    word = models.CharField(max_length=100)
    explanation_type = models.CharField(max_length=20, choices=EXPLANATION_TYPES)
    explanation = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('word', 'explanation_type')
        verbose_name = "AI Explanation"
        verbose_name_plural = "AI Explanations"
    
    def __str__(self):
        return f"{self.word} - {self.explanation_type}"
