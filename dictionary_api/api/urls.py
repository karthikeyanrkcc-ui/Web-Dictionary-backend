from django.urls import path
from . import views

urlpatterns = [
    path('search/', views.search_word, name='search_word'),
    path('explain/', views.explain_word, name='explain_word'),
    path('history/', views.get_search_history, name='get_history'),
    path('favorites/', views.get_favorites, name='get_favorites'),
    path('favorites/', views.add_favorite, name='add_favorite'),
    path('favorites/<str:word>/', views.remove_favorite, name='remove_favorite'),
    path('health/', views.health_check, name='health_check'),
]
