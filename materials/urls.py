from django.urls import path
from materials.views import material_list_create

urlpatterns = [
    path('classes/<int:class_id>/materials/', material_list_create, name='material_list_create'),
]