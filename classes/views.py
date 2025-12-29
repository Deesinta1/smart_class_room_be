from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from classes.models import Class, ClassMember
from classes.serializers import ClassSerializer, ClassCreateSerializer, ClassMemberSerializer, ClassJoinSerializer


@api_view(['GET', 'POST'])
@permission_classes([permissions.IsAuthenticated])
def class_list_create(request):
    if request.method == 'GET':
        # Get classes where user is teacher or member
        taught_classes = Class.objects.filter(teacher=request.user)
        member_classes = Class.objects.filter(members__student=request.user)
        
        # Combine and remove duplicates
        all_classes = (taught_classes | member_classes).distinct()
        
        serializer = ClassSerializer(all_classes, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        # Only teachers can create classes
        if request.user.role != 'teacher':
            return Response({'error': 'Only teachers can create classes'}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = ClassCreateSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            class_obj = serializer.save()
            response_serializer = ClassSerializer(class_obj)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def join_class(request):
    serializer = ClassJoinSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        result = serializer.save()
        return Response(result, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
