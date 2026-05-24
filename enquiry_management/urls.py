from django.contrib import admin
from django.urls import path
from .views import EnquiryView, EnquiryHistoryView, EnquiryFollowupView, EnquiryEscalateView
from .views import HealthView

urlpatterns = [
    path('enquiry/', EnquiryView.as_view(), name='enquiry'),
    path("enquiry/<int:enquiry_job_id>/follow-up/",EnquiryFollowupView.as_view(),name="enquiry-follow-up"),
    path("enquiry/<int:enquiry_job_id>/escalate/",EnquiryEscalateView.as_view(),name="enquiry-escalate"),
    path('enquiry/<int:enquiry_job_id>/history/', EnquiryHistoryView.as_view(), name='enquiry-history'),
    path('health/', HealthView.as_view(), name='health'),
]
