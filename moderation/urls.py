from django.urls import path
from .views import SubmitReview, GetReviewResult, FlaggedReviews
from .views import UserInfo
urlpatterns = [
    path('submit-review/', SubmitReview.as_view(), name='submit-review'),
    path('review-result/<int:pk>/', GetReviewResult.as_view()),
    path('flagged-reviews/', FlaggedReviews.as_view()),
    path('api/user-info/', UserInfo.as_view(), name='user-info'),
]