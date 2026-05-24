from django.db import models

class Enquiries(models.Model):
    enquiry_job_id = models.AutoField(primary_key=True)
    enquiry_channel = models.CharField(max_length=50)
    user_name = models.CharField(max_length=100)
    user_email = models.EmailField()
    message = models.TextField()
    matched_sop = models.CharField(max_length=50, null=True, blank=True)
    suggested_response = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=20, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user_name

class EnquiryHistory(models.Model):

    history_id = models.AutoField(primary_key=True)
    enquiry_job_id = models.IntegerField()
    enquiry_channel = models.CharField(max_length=50)
    user_name = models.CharField(max_length=100)
    user_email = models.EmailField()
    customer_message = models.TextField()
    event_type = models.CharField(max_length=50)
    matched_sop = models.CharField(max_length=50, null=True, blank=True)
    response_sent = models.TextField(null=True, blank=True)
    status = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)