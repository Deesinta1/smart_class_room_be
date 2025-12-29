from rest_framework import serializers
from classes.models import Class, ClassMember
from django.contrib.auth import get_user_model

User = get_user_model()


class ClassSerializer(serializers.ModelSerializer):
    teacher = serializers.CharField(source='teacher.name', read_only=True)
    
    class Meta:
        model = Class
        fields = ['id', 'name', 'description', 'code', 'teacher']
        read_only_fields = ['id', 'code', 'teacher']


class ClassCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Class
        fields = ['name', 'description']
    
    def create(self, validated_data):
        teacher = self.context['request'].user
        class_obj = Class.objects.create(teacher=teacher, **validated_data)
        return class_obj


class ClassMemberSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)
    student_email = serializers.CharField(source='student.email', read_only=True)
    
    class Meta:
        model = ClassMember
        fields = ['id', 'student', 'student_name', 'student_email', 'joined_at']
        read_only_fields = ['id', 'joined_at']


class ClassJoinSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=6)
    
    def validate_code(self, value):
        try:
            class_obj = Class.objects.get(code=value.upper())
        except Class.DoesNotExist:
            raise serializers.ValidationError("Class not found")
        return class_obj
    
    def create(self, validated_data):
        class_obj = validated_data['code']
        student = self.context['request'].user
        
        # Check if student is already a member
        if ClassMember.objects.filter(student=student, class_obj=class_obj).exists():
            raise serializers.ValidationError("Already a member of this class")
        
        # Check if student is trying to join their own class
        if class_obj.teacher == student:
            raise serializers.ValidationError("Cannot join your own class")
        
        ClassMember.objects.create(student=student, class_obj=class_obj)
        return {"message": "Berhasil bergabung ke kelas"}