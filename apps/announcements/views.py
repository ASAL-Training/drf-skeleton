from rest_framework import generics

from .models import Announcement
from .serializers import AnnouncementSerializer


class AnnouncementListCreateView(generics.ListCreateAPIView):
    """GET: list announcements, newest first. POST: create one as the logged-in user."""

    queryset = Announcement.objects.select_related("author")
    serializer_class = AnnouncementSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
