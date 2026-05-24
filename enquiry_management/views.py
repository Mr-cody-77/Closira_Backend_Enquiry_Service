from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Enquiries, EnquiryHistory
from .serializers import EnquiryCreateSerializer, EnquiryHistorySerializer
from .serializers import EnquiryFollowupSerializer, EnquiryEscalateSerializer
from django.utils import timezone
from datetime import timedelta

from threading import Thread
from .services.process_enquiry import process_enquiry
from django.db import connection

import json
import logging

logger = logging.getLogger(__name__)


class EnquiryView(APIView):

    def post(self, request):
        try:

            serializer = EnquiryCreateSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            enquiry = serializer.save(status="pending")

            Thread(
                target=process_enquiry,
                args=(enquiry.enquiry_job_id,),
                daemon=True
            ).start()

            logger.info(
                json.dumps({
                    "event": "enquiry_created",
                    "enquiry_job_id": enquiry.enquiry_job_id,
                    "channel": enquiry.enquiry_channel,
                    "status": enquiry.status
                })
            )



            return Response(
                {
                    "success": True,
                    "job_id": enquiry.enquiry_job_id
                },
                status=status.HTTP_201_CREATED
            )

        except Exception as e:

            logger.error(
                json.dumps({
                    "event": "error",
                    "message": str(e)
                })
            )

            return Response(
                {
                    "success": False,
                    "message": str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        

class EnquiryFollowupView(APIView):

    def post(self, request, enquiry_job_id):


        try:
            enquiry = Enquiries.objects.get(
                enquiry_job_id=enquiry_job_id
            )

        except Enquiries.DoesNotExist as e:
            logger.error(
                json.dumps({
                    "event": "error",
                    "message": str(e)
                })
            )
            return Response(
                {"message": str(e)},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = EnquiryFollowupSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        delay_minutes = serializer.validated_data["delay_minutes"]

        message = serializer.validated_data.get(
            "message",
            ""
        )

        logger.info(
        json.dumps({
                "event": "escalation_triggered",
                "enquiry_job_id": enquiry.enquiry_job_id,
                "message": message,
                "delay_minutes": delay_minutes
            })
        )

        followup_time = (
            timezone.now() +
            timedelta(minutes=delay_minutes)
        )

        enquiry.status = "follow up scheduled"
        enquiry.save()

        history_data = {
            "enquiry_job_id": enquiry.enquiry_job_id,
            "enquiry_channel": enquiry.enquiry_channel,
            "user_name": enquiry.user_name,
            "user_email": enquiry.user_email,
            "customer_message": enquiry.message,
            "event_type": "follow_up_scheduled",
            "matched_sop": enquiry.matched_sop,
            "response_sent": message,
            "status": (
                f"follow up scheduled after {delay_minutes} minutes"
            )
        }

        history_serializer = EnquiryHistorySerializer(
            data=history_data
        )

        history_serializer.is_valid(
            raise_exception=True
        )

        history_serializer.save()

        return Response(
            {
                "success": True,
                "follow_up_at": followup_time,
                "message": "Follow up scheduled"
            },
            status=status.HTTP_201_CREATED
        )
    

class EnquiryEscalateView(APIView):

    def post(self, request, enquiry_job_id):


        try:
            enquiry = Enquiries.objects.get(
                enquiry_job_id=enquiry_job_id
            )

        except Enquiries.DoesNotExist as e:

            logger.error(
                json.dumps({
                    "event": "error",
                    "message": str(e)
                })
            )
            return Response(
                {"message": "Enquiry not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = EnquiryEscalateSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        reason = serializer.validated_data["reason"]

        logger.info(
        json.dumps({
                "event": "escalation_triggered",
                "enquiry_job_id": enquiry.enquiry_job_id,
                "reason": reason
            })
        )

        enquiry.status = "escalated"
        enquiry.save()

        history_data = {
            "enquiry_job_id": enquiry.enquiry_job_id,
            "enquiry_channel": enquiry.enquiry_channel,
            "user_name": enquiry.user_name,
            "user_email": enquiry.user_email,
            "customer_message": enquiry.message,
            "event_type": "escalated",
            "matched_sop": enquiry.matched_sop,
            "response_sent": reason,
            "status": "escalated"
        }

        history_serializer = EnquiryHistorySerializer(
            data=history_data
        )

        history_serializer.is_valid(
            raise_exception=True
        )

        history_serializer.save()

        return Response(
            {
                "success": True,
                "enquiry_job_id": enquiry.enquiry_job_id,
                "status": "escalated",
                "reason": reason
            },
            status=status.HTTP_200_OK
        )
    
class EnquiryHistoryView(APIView):

    def get(self, request, enquiry_job_id):

        try:
            Enquiries.objects.get(
                enquiry_job_id=enquiry_job_id
            )

        except Enquiries.DoesNotExist as e:
            logger.error(
                json.dumps({
                    "event": "error",
                    "message": str(e)
                })
            )
            return Response(
                {
                    "success": False,
                    "message": "Enquiry not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        history = EnquiryHistory.objects.filter(
            enquiry_job_id=enquiry_job_id
        ).order_by("created_at")

        serializer = EnquiryHistorySerializer(
            history,
            many=True
        )

        logger.info(
        json.dumps({ 
                "event": "history_retrieved",
                "enquiry_job_id": enquiry_job_id,
            })
        )

        return Response(
            {
                "success": True,
                "enquiry_job_id": enquiry_job_id,
                "timeline": serializer.data
            },
            status=status.HTTP_200_OK
        )
    
class HealthView(APIView):

    def get(self, request):

        logger.info(
        json.dumps({
                "event": "health_check"
            })
        )

        try:
            connection.ensure_connection()

            return Response(
                {
                    "status": "healthy",
                    "database": "connected"
                },
                status=status.HTTP_200_OK
            )

        except Exception as e:

            logger.error(
                json.dumps({
                    "event": "error",
                    "message": "Database connection failed"
                })
            )

            return Response(
                {
                    "status": "unhealthy",
                    "database": "disconnected"
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )