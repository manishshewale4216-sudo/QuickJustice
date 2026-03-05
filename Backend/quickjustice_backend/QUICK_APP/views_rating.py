from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import AppRating
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework.authentication import SessionAuthentication

class CsrfExemptSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request):
        return  # To bypass CSRF check

@method_decorator(csrf_exempt, name='dispatch')
class RatingCreateAPI(APIView):
    """
    POST: Submit app rating and feedback
    """
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [CsrfExemptSessionAuthentication]

    def post(self, request):
        try:
            rating_val = request.data.get('rating')
            feedback = request.data.get('feedback')

            if not rating_val:
                return Response({'error': 'Rating is required'}, status=status.HTTP_400_BAD_REQUEST)

            try:
                rating_val = int(rating_val)
                if rating_val < 1 or rating_val > 5:
                    return Response({'error': 'Rating must be between 1 and 5'}, status=status.HTTP_400_BAD_REQUEST)
            except ValueError:
                return Response({'error': 'Invalid rating format'}, status=status.HTTP_400_BAD_REQUEST)

            # Create rating record
            rating_obj = AppRating.objects.create(
                user=request.user,
                rating=rating_val,
                feedback=feedback
            )

            return Response({
                'message': 'Thank you for your feedback!',
                'id': rating_obj.id
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
