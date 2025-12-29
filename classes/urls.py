from django.urls import path
from classes.views import class_list_create, join_class

urlpatterns = [
    path('classes/', class_list_create, name='class_list_create'),
    path('classes/join/', join_class, name='join_class'),
]