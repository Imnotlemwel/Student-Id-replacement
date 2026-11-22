from django.urls import path
from .views import (NotificationListView, RequestDetailView, RequestListCreateView,
                    department_endorse, download_department_signature, download_form, download_signed_letter, mark_notification_read,
                    osas_review, studio_update, submit_signed_letter_to_osas, submit_studio_form)

urlpatterns = [
    path('requests/', RequestListCreateView.as_view(), name='request-list'),
    path('requests/<int:pk>/', RequestDetailView.as_view(), name='request-detail'),
    path('requests/<int:pk>/department-endorse/', department_endorse, name='department-endorse'),
    path('requests/<int:pk>/osas-review/', osas_review, name='osas-review'),
    path('requests/<int:pk>/studio-form/', submit_studio_form, name='studio-form'),
    path('requests/<int:pk>/send-signed-letter/', submit_signed_letter_to_osas, name='send-signed-letter'),
    path('requests/<int:pk>/studio-update/', studio_update, name='studio-update'),
    path('requests/<int:pk>/form/', download_form, name='replacement-form'),
    path('requests/<int:pk>/letter/', download_signed_letter, name='signed-letter'),
    path('requests/<int:pk>/department-signature/', download_department_signature, name='department-signature'),
    path('notifications/', NotificationListView.as_view(), name='notifications'),
    path('notifications/<int:pk>/read/', mark_notification_read, name='notification-read'),
]
