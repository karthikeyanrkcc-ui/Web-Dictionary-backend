import requests
import json
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache
from decouple import config
import openai

from .models import SearchHistory, FavoriteWord, WordCache, AIExplanation
from .serializers import SearchHistorySerializer, FavoriteWordSerializer, AIExplanationSerializer

# Configure OpenAI
openai.api_key = config('OPENAI_API_KEY', default='')

# Free Dictionary API
DICTIONARY_API_URL = "https://api.dictionaryapi.dev/api/v2/entries/en/"


def get_word_from_dictionary_api(word):
    """Fetch word definition from Free Dictionary API"""
    try:
        # Check cache first
        cached = WordCache.objects.filter(word__iexact=word).first()
        if cached:
            return cached.data

        # Fetch from API
        response = requests.get(f"{DICTIONARY_API_URL}{word.lower()}", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            
            # Transform the API response to our format
            word_data = transform_dictionary_data(data, word)
            
            # Cache the result
            WordCache.objects.update_or_create(
                word=word.lower(),
                defaults={'data': word_data}
            )
            
            # Add to search history
            SearchHistory.objects.create(word=word.lower())
            
            return word_data
        else:
            return None
    
    except requests.RequestException as e:
        print(f"Error fetching from Dictionary API: {e}")
        return None


def transform_dictionary_data(api_data, word):
    """Transform Free Dictionary API response to our format"""
    if isinstance(api_data, list) and len(api_data) > 0:
        entry = api_data[0]
    else:
        return None
    
    # Check if word is favorite
    is_favorite = FavoriteWord.objects.filter(word__iexact=word).exists()
    
    result = {
        'word': entry.get('word', word),
        'phonetic': entry.get('phonetic', ''),
        'isFavorite': is_favorite,
        'meanings': [],
        'synonyms': [],
        'antonyms': []
    }
    
    # Extract meanings, synonyms, and antonyms
    for meaning in entry.get('meanings', []):
        meaning_data = {
            'partOfSpeech': meaning.get('partOfSpeech', ''),
            'definitions': []
        }
        
        for definition in meaning.get('definitions', []):
            meaning_data['definitions'].append({
                'definition': definition.get('definition', ''),
                'example': definition.get('example', '')
            })
        
        result['meanings'].append(meaning_data)
        
        # Collect synonyms and antonyms
        for syn in meaning.get('synonyms', []):
            if syn not in result['synonyms']:
                result['synonyms'].append(syn)
        
        for ant in meaning.get('antonyms', []):
            if ant not in result['antonyms']:
                result['antonyms'].append(ant)
    
    return result


def generate_ai_explanation(word, explanation_type='simple'):
    """Generate AI explanation using OpenAI API"""
    if not openai.api_key:
        return "AI explanation not available. Please configure OpenAI API key."
    
    try:
        # Check if already cached
        cached = AIExplanation.objects.filter(
            word__iexact=word,
            explanation_type=explanation_type
        ).first()
        
        if cached:
            return cached.explanation
        
        # Generate explanation based on type
        if explanation_type == 'simple':
            prompt = f"Provide a simple, 2-3 sentence explanation of the word '{word}' for someone learning English. Keep it easy to understand."
        else:  # advanced
            prompt = f"Provide an advanced, detailed explanation of the word '{word}' including its etymology, usage in different contexts, and nuances. Use 5-7 sentences."
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful English dictionary assistant."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=200 if explanation_type == 'simple' else 500,
            temperature=0.7
        )
        
        explanation = response['choices'][0]['message']['content'].strip()
        
        # Cache the explanation
        AIExplanation.objects.update_or_create(
            word=word.lower(),
            explanation_type=explanation_type,
            defaults={'explanation': explanation}
        )
        
        return explanation
    
    except Exception as e:
        print(f"Error generating AI explanation: {e}")
        return f"Could not generate explanation: {str(e)}"


# API Views

@api_view(['GET'])
def search_word(request):
    """Search for a word definition"""
    word = request.query_params.get('word', '').strip()
    
    if not word:
        return Response(
            {'error': 'Word parameter is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    word_data = get_word_from_dictionary_api(word)
    
    if word_data:
        return Response(word_data, status=status.HTTP_200_OK)
    else:
        return Response(
            {'error': f'Word "{word}" not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
def explain_word(request):
    """Get AI explanation for a word"""
    word = request.data.get('word', '').strip()
    explanation_type = request.data.get('type', 'simple')
    
    if not word:
        return Response(
            {'error': 'Word is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if explanation_type not in ['simple', 'advanced']:
        explanation_type = 'simple'
    
    explanation = generate_ai_explanation(word, explanation_type)
    
    return Response({
        'word': word,
        'type': explanation_type,
        'explanation': explanation
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_search_history(request):
    """Get user search history"""
    history = SearchHistory.objects.all()[:50]  # Last 50 searches
    serializer = SearchHistorySerializer(history, many=True)
    return Response({'history': serializer.data}, status=status.HTTP_200_OK)


@api_view(['POST'])
def add_favorite(request):
    """Add a word to favorites"""
    word = request.data.get('word', '').strip()
    
    if not word:
        return Response(
            {'error': 'Word is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    favorite, created = FavoriteWord.objects.get_or_create(word=word.lower())
    
    return Response({
        'word': favorite.word,
        'added': created,
        'message': 'Word added to favorites' if created else 'Word already in favorites'
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_favorites(request):
    """Get all favorite words"""
    favorites = FavoriteWord.objects.all()
    serializer = FavoriteWordSerializer(favorites, many=True)
    return Response({'words': [fav['word'] for fav in serializer.data]}, status=status.HTTP_200_OK)


@api_view(['DELETE'])
def remove_favorite(request, word):
    """Remove a word from favorites"""
    try:
        favorite = FavoriteWord.objects.get(word__iexact=word)
        favorite.delete()
        return Response({
            'word': word,
            'message': 'Word removed from favorites'
        }, status=status.HTTP_200_OK)
    except FavoriteWord.DoesNotExist:
        return Response(
            {'error': 'Word not found in favorites'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
def health_check(request):
    """Health check endpoint"""
    return Response({
        'status': 'healthy',
        'message': 'AI Dictionary API is running'
    }, status=status.HTTP_200_OK)
