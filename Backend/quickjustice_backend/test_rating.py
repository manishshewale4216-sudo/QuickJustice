import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quickjustice_backend.settings')
django.setup()

from QUICK_APP.models import User, AppRating

def test_rating():
    # Get a user (admin)
    try:
        user = User.objects.first()
        if not user:
            print("No user found to link rating to.")
            return

        print(f"Creating rating for user: {user.email}")
        
        # Create a new rating
        rating = AppRating.objects.create(
            user=user,
            rating=5,
            feedback="Automated test feedback: Great system!"
        )
        print(f"Rating created with ID: {rating.id}")

        # Verify it exists
        saved_rating = AppRating.objects.get(id=rating.id)
        print(f"Fetched Rating: {saved_rating.rating} stars")
        print(f"Feedback: {saved_rating.feedback}")
        
        # Verify total count
        count = AppRating.objects.count()
        print(f"Total Ratings in DB: {count}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    test_rating()
