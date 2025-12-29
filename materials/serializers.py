from rest_framework import serializers
from materials.models import Material
from classes.models import Class


class MaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = ['id', 'title', 'content', 'created_at']
        read_only_fields = ['id', 'created_at']


class MaterialCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = ['title', 'content']
    
    def create(self, validated_data):
        class_id = self.context['class_id']
        request = self.context['request']
        
        class_obj = Class.objects.get(id=class_id)
        
        # Check if user is the teacher of this class
        if class_obj.teacher != request.user:
            raise serializers.ValidationError("Only the class teacher can add materials")
        
        material = Material.objects.create(class_obj=class_obj, **validated_data)
        return material