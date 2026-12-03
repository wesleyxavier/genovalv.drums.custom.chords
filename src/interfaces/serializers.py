from rest_framework import serializers


class JobSubmissionSerializer(serializers.Serializer):
    playlist = serializers.CharField(required=False, allow_null=True, allow_blank=True, default=None)
    mp3 = serializers.JSONField(required=False, allow_null=True, default=None)
    lang = serializers.CharField(required=False, default="pt")
    llm_model = serializers.CharField(required=False, default="gemma")
    force = serializers.BooleanField(required=False, default=False)
