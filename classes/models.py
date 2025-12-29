from django.db import models
from django.contrib.auth import get_user_model
import random
import string

User = get_user_model()


def generate_class_code():
    """Generate a random 6-character class code"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))


class Class(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    code = models.CharField(max_length=6, unique=True, default=generate_class_code)
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name='taught_classes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class ClassMember(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='class_memberships')
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='members')
    joined_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('student', 'class_obj')
        ordering = ['joined_at']
    
    def __str__(self):
        return f"{self.student.username} - {self.class_obj.name}"
