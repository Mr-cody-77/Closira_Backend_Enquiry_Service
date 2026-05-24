from enquiry_management.models import Enquiries
from enquiry_management.serializers import EnquiryHistorySerializer

from enquiry_management.services.classify_sop import classify_sop
from enquiry_management.services.handle_booking_enquiry import handle_booking_enquiry
from enquiry_management.services.handle_pricing_questions import handle_pricing_question
from enquiry_management.services.handle_complaints import handle_complaints

import json
import logging

logger = logging.getLogger(__name__)

def process_enquiry(enquiry_job_id):

    enquiry = Enquiries.objects.get(
        enquiry_job_id=enquiry_job_id
    )

    sop = classify_sop(enquiry.message)

    matched_sop = None
    response_text = None
    enquiry_status = "processing"

    if sop == "pricing enquiry":
        matched_sop = "pricing"
        response_text = handle_pricing_question(
            enquiry.message
        )

    elif sop == "booking enquiry":
        matched_sop = "booking"
        response_text = handle_booking_enquiry(
            enquiry.message
        )

    elif sop == "complaint":
        matched_sop = "complaint"
        response_text = handle_complaints(
            enquiry.message
        )

    else:
        enquiry_status = "escalated"
        response_text = (
            "Unable to classify enquiry. Escalated to human agent."
        )

    enquiry.matched_sop = matched_sop
    enquiry.suggested_response = response_text
    enquiry.status = enquiry_status

    enquiry.save()
    
    logger.info(
    json.dumps({
            "event": "sop_matched",
            "enquiry_job_id": enquiry.enquiry_job_id,
            "matched_sop": matched_sop
        })
    )

    history_data = {
        "enquiry_job_id": enquiry.enquiry_job_id,
        "enquiry_channel": enquiry.enquiry_channel,
        "user_name": enquiry.user_name,
        "user_email": enquiry.user_email,
        "customer_message": enquiry.message,
        "event_type": "enquiry_created",
        "matched_sop": matched_sop,
        "response_sent": response_text,
        "status": enquiry_status
    }

    serializer = EnquiryHistorySerializer(
        data=history_data
    )

    serializer.is_valid(raise_exception=True)

    serializer.save()

    logger.info(
        json.dumps({
            "event": "task_processed",
            "enquiry_job_id": enquiry.enquiry_job_id,
            "status": enquiry.status
        })
    )