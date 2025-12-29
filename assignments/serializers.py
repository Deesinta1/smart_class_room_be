from rest_framework import serializers
from assignments.models import Assignment, Submission
from classes.models import Class
from django.contrib.auth import get_user_model

User = get_user_model()


class AssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assignment
        fields = ['id', 'title', 'description', 'deadline', 'created_at']
        read_only_fields = ['id', 'created_at']


class AssignmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assignment
        fields = ['title', 'description', 'deadline']
    
    def create(self, validated_data):
        class_id = self.context['class_id']
        request = self.context['request']
        class_obj = Class.objects.get(id=class_id)
        
        # Check if user is the teacher of this class
        if class_obj.teacher != request.user:
            raise serializers.ValidationError("Only the class teacher can create assignments")
        
        assignment = Assignment.objects.create(class_obj=class_obj, **validated_data)
        return assignment


class SubmissionSerializer(serializers.ModelSerializer):
    student = serializers.CharField(source='student.name', read_only=True)
    submitted_at = serializers.DateTimeField(read_only=True)
    
    class Meta:
        model = Submission
        fields = ['id', 'student', 'answer', 'submitted_at']
        read_only_fields = ['id', 'student', 'submitted_at']


class SubmissionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Submission
        fields = ['answer']
    
    def create(self, validated_data):
        assignment_id = self.context['assignment_id']
        assignment = Assignment.objects.get(id=assignment_id)
        student = self.context['request'].user
        
        # Check if student is a member of the class
        from classes.models import ClassMember
        if not ClassMember.objects.filter(student=student, class_obj=assignment.class_obj).exists():
            raise serializers.ValidationError("You are not a member of this class")
        
        # Check if submission already exists
        if Submission.objects.filter(assignment=assignment, student=student).exists():
            raise serializers.ValidationError("You have already submitted this assignment")
        
        submission = Submission.objects.create(assignment=assignment, student=student, **validated_data)
        return submission


class InsightSerializer(serializers.Serializer):
    total_students = serializers.IntegerField()
    active_students = serializers.IntegerField()
    most_active_material = serializers.CharField()
    late_submission = serializers.IntegerField()