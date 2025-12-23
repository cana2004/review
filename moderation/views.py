from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from openai import OpenAI
from openai import AuthenticationError as OpenAIAuthenticationError
from openai import RateLimitError as OpenAIRateLimitError

from dotenv import load_dotenv
import os
import logging

from django.conf import settings
from django.utils import timezone
from datetime import timedelta

from .models import Review
from .serializers import ReviewSerializer

# =============================
# Environment & Logger
# =============================

load_dotenv()

logger = logging.getLogger("moderation")
logging.basicConfig(
    filename="ai_errors.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

# =============================
# Helper: Spam Detection Manual
# =============================

SPAM_KEYWORDS = [
    "buy now",
    "free money",
    "click here",
    "visit",
    "http",
    "www",
    "!!!",
    "$$$",
    "promo",
]

def is_spam_text(text: str) -> bool:
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in SPAM_KEYWORDS)

# =============================
# Submit Review
# =============================

class SubmitReview(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        text = request.data.get("text", "").strip()

        if not text:
            return Response(
                {"error": "Review text is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # ⏳ Cooldown 10s (anti spam + anti rate-limit)
        recent_review = Review.objects.filter(
            user=request.user,
            created_at__gte=timezone.now() - timedelta(seconds=10),
        ).exists()

        if recent_review:
            return Response(
                {"error": "Please wait a few seconds before submitting another review"},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        # Krijo review fillimisht
        review = Review.objects.create(user=request.user, text=text)

        # =============================
        # Spam detection (manual)
        # =============================

        review.is_spam = is_spam_text(text)

        # =============================
        # DEVELOPMENT MODE (NO OPENAI)
        # =============================

        # if settings.DEBUG:
        #     review.is_appropriate = not review.is_spam
        #     review.analysis_result = {
        #         "debug": "AI skipped in DEBUG mode",
        #         "spam_manual": review.is_spam,
        #     }
        #     review.save()

        #     serializer = ReviewSerializer(review)
        #     return Response(serializer.data, status=status.HTTP_201_CREATED)

        # =============================
        # PRODUCTION MODE (OPENAI)
        # =============================

        try:
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                logger.error("OPENAI_API_KEY missing")
                return Response(
                    {"error": "Server configuration error"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

            client = OpenAI(api_key=api_key)

            moderation_response = client.moderations.create(
                model="omni-moderation-latest",
                input=text,
            )

            result = moderation_response.results[0]
            categories = result.categories

            disallowed = any([
                categories.hate,
                categories.hate_threatening,
                categories.harassment,
                categories.harassment_threatening,
                categories.sexual,
                categories.sexual_minors,
                categories.violence,
            ])


            review.is_appropriate = not disallowed
            review.analysis_result = result.model_dump()
            review.save()

            serializer = ReviewSerializer(review)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except OpenAIAuthenticationError as e:
            logger.error(f"OpenAI Auth Error: {e}")
            return Response(
                {"error": "Invalid OpenAI API key"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        except OpenAIRateLimitError as e:
            logger.error(f"OpenAI Rate Limit: {e}")
            return Response(
                {
                    "error": "AI service temporarily unavailable",
                    "detail": "Review saved without AI analysis",
                },
                status=status.HTTP_202_ACCEPTED,
            )

        except Exception as e:
            logger.error(f"Unexpected error: {type(e).__name__}: {e}")
            return Response(
                {"error": "AI moderation failed"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

# =============================
# Get Review Result
# =============================

class GetReviewResult(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            review = Review.objects.get(pk=pk, user=request.user)
            serializer = ReviewSerializer(review)
            return Response(serializer.data)
        except Review.DoesNotExist:
            return Response(
                {"error": "Review not found or no permission"},
                status=status.HTTP_404_NOT_FOUND,
            )

# =============================
# Admin – Flagged Reviews
# =============================

class FlaggedReviews(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        flagged = Review.objects.filter(is_appropriate=False) | Review.objects.filter(is_spam=True)
        serializer = ReviewSerializer(flagged, many=True)
        return Response(serializer.data)

# =========================
#   USER INFO
# =========================
class UserInfo(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            "username": user.username,
            "is_staff": user.is_staff
        })