from django.urls import path

from .views import JobDetailView, JobListCreateView, TrackArtifactDownloadView

urlpatterns = [
    path("jobs/", JobListCreateView.as_view(), name="job-list-create"),
    path("jobs/<str:job_id>/", JobDetailView.as_view(), name="job-detail"),
    path("tracks/<str:track_id>/download/<str:artifact>/", TrackArtifactDownloadView.as_view(), name="track-download"),
]
