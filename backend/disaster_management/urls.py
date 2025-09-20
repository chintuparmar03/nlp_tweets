from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from tweets.views import TweetViewSet, ModelPerformanceViewSet, UserFeedbackViewSet

router = DefaultRouter()
router.register(r'tweets', TweetViewSet)
router.register(r'model-performance', ModelPerformanceViewSet)
router.register(r'feedback', UserFeedbackViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
]