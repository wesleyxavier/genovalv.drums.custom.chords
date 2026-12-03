from django.db import models


class ProcessingJobModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    source_type = models.CharField(max_length=32)
    source_ref = models.TextField()
    lang = models.CharField(max_length=16, default="pt")
    llm_model = models.CharField(max_length=16, default="gemma")
    force = models.BooleanField(default=False)
    status = models.CharField(max_length=16, default="PENDING", db_index=True)
    current_step = models.CharField(max_length=64, null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField()
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "processing_jobs"
        ordering = ["-created_at"]


class TrackResultModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    job = models.ForeignKey(ProcessingJobModel, on_delete=models.CASCADE, related_name="tracks")
    playlist_name = models.CharField(max_length=255)
    track_id = models.CharField(max_length=255)
    title = models.CharField(max_length=255)
    source_path = models.TextField()
    bpm = models.FloatField(null=True, blank=True)
    status = models.CharField(max_length=16, default="PENDING")
    step_statuses = models.JSONField(default=dict)
    out_cifra_path = models.TextField(null=True, blank=True)
    out_drums_path = models.TextField(null=True, blank=True)
    out_no_drums_path = models.TextField(null=True, blank=True)
    log_path = models.TextField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "track_results"
        ordering = ["track_id"]
