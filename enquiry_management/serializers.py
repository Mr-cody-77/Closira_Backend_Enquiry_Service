from rest_framework import serializers
from .models import Enquiries, EnquiryHistory


class EnquiryCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enquiries
        fields = [
            "enquiry_channel", 
            "user_name", 
            "user_email", 
            "message"
        ]

class EnquiryResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enquiries
        fields = [
            "enquiry_job_id",
            "enquiry_channel",
            "user_name",
            "user_email",
            "message",
            "matched_sop",
            "suggested_response",
            "status",
            "created_at"
        ]

class EnquiryHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = EnquiryHistory
        fields = [
            "history_id",
            "enquiry_job_id",
            "enquiry_channel",
            "user_name",
            "user_email",
            "customer_message",
            "event_type",
            "matched_sop",
            "response_sent",
            "status",
            "created_at"
        ]

class EnquiryFollowupSerializer(serializers.Serializer):
    delay_minutes = serializers.IntegerField(min_value=1)
    message = serializers.CharField(required=False, allow_blank=True)

class EnquiryEscalateSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=500)