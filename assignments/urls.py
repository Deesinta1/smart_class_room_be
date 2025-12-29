from django.urls import path
from assignments.views import (
    assignment_list_create, submit_assignment, 
    view_submissions, class_insight
)

urlpatterns = [
    path('classes/<int:class_id>/assignments/', assignment_list_create, name='assignment_list_create'),
    path('assignments/<int:assignment_id>/submit/', submit_assignment, name='submit_assignment'),
    path('assignments/<int:assignment_id>/submissions/', view_submissions, name='view_submissions'),
    path('classes/<int:class_id>/insight/', class_insight, name='class_insight'),
]