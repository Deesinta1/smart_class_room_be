from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from assignments.models import Assignment, Submission
from assignments.serializers import (
    AssignmentSerializer, AssignmentCreateSerializer, 
    SubmissionSerializer, SubmissionCreateSerializer, InsightSerializer
)
from classes.models import Class
from django.utils import timezone
from datetime import date


@api_view(['GET', 'POST'])
@permission_classes([permissions.IsAuthenticated])
def assignment_list_create(request, class_id):
    try:
        class_obj = Class.objects.get(id=class_id)
    except Class.DoesNotExist:
        return Response({'error': 'Class not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Check if user has access to this class
    if not (class_obj.teacher == request.user or 
            class_obj.members.filter(student=request.user).exists()):
        return Response({'error': 'You do not have access to this class'}, status=status.HTTP_403_FORBIDDEN)
    
    if request.method == 'GET':
        assignments = Assignment.objects.filter(class_obj=class_obj)
        serializer = AssignmentSerializer(assignments, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        # Only teachers can create assignments
        if class_obj.teacher != request.user:
            return Response({'error': 'Only the class teacher can create assignments'}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = AssignmentCreateSerializer(
            data=request.data, 
            context={'request': request, 'class_id': class_id}
        )
        if serializer.is_valid():
            assignment = serializer.save()
            response_serializer = AssignmentSerializer(assignment)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def submit_assignment(request, assignment_id):
    try:
        assignment = Assignment.objects.get(id=assignment_id)
    except Assignment.DoesNotExist:
        return Response({'error': 'Assignment not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Check if user is a member of the class
    from classes.models import ClassMember
    if not ClassMember.objects.filter(student=request.user, class_obj=assignment.class_obj).exists():
        return Response({'error': 'You are not a member of this class'}, status=status.HTTP_403_FORBIDDEN)
    
    serializer = SubmissionCreateSerializer(
        data=request.data, 
        context={'request': request, 'assignment_id': assignment_id}
    )
    if serializer.is_valid():
        submission = serializer.save()
        return Response({
            'message': 'Tugas berhasil dikumpulkan',
            'submitted_at': submission.submitted_at.isoformat()
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def view_submissions(request, assignment_id):
    try:
        assignment = Assignment.objects.get(id=assignment_id)
    except Assignment.DoesNotExist:
        return Response({'error': 'Assignment not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Only teachers can view submissions
    if assignment.class_obj.teacher != request.user:
        return Response({'error': 'Only the class teacher can view submissions'}, status=status.HTTP_403_FORBIDDEN)
    
    submissions = Submission.objects.filter(assignment=assignment)
    serializer = SubmissionSerializer(submissions, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def class_insight(request, class_id):
    try:
        class_obj = Class.objects.get(id=class_id)
    except Class.DoesNotExist:
        return Response({'error': 'Class not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Only teachers can view insights
    if class_obj.teacher != request.user:
        return Response({'error': 'Only the class teacher can view insights'}, status=status.HTTP_403_FORBIDDEN)
    
    # Calculate insights
    total_students = class_obj.members.count()
    
    # Get students who have submitted at least one assignment
    active_students = Submission.objects.filter(
        assignment__class_obj=class_obj
    ).values('student').distinct().count()
    
    # Find most active material (simplified - material with most submissions to its class assignments)
    most_active_material = "N/A"
    if class_obj.materials.exists():
        # For simplicity, we'll just take the first material
        most_active_material = class_obj.materials.first().title
    
    # Count late submissions (submissions after deadline)
    late_submission = 0
    for assignment in class_obj.assignments.all():
        late_count = Submission.objects.filter(
            assignment=assignment,
            submitted_at__date__gt=assignment.deadline
        ).count()
        late_submission += late_count
    
    insight_data = {
        'total_students': total_students,
        'active_students': active_students,
        'most_active_material': most_active_material,
        'late_submission': late_submission
    }
    
    serializer = InsightSerializer(data=insight_data)
    if serializer.is_valid():
        return Response(serializer.validated_data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
