from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from materials.models import Material
from materials.serializers import MaterialSerializer, MaterialCreateSerializer
from classes.models import Class


@api_view(['GET', 'POST'])
@permission_classes([permissions.IsAuthenticated])
def material_list_create(request, class_id):
    try:
        class_obj = Class.objects.get(id=class_id)
    except Class.DoesNotExist:
        return Response({'error': 'Class not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Check if user has access to this class
    if not (class_obj.teacher == request.user or 
            class_obj.members.filter(student=request.user).exists()):
        return Response({'error': 'You do not have access to this class'}, status=status.HTTP_403_FORBIDDEN)
    
    if request.method == 'GET':
        materials = Material.objects.filter(class_obj=class_obj)
        serializer = MaterialSerializer(materials, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        # Only teachers can add materials
        if class_obj.teacher != request.user:
            return Response({'error': 'Only the class teacher can add materials'}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = MaterialCreateSerializer(data=request.data, context={'request': request, 'class_id': class_id})
        if serializer.is_valid():
            material = serializer.save()
            response_serializer = MaterialSerializer(material)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
