from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Assignment, AssignmentSubmission
from courses.models import Course
from students.models import Student
from django.utils import timezone

@login_required
def upload_assignment(request):
    """
    Allows instructors or admins to create an assignment task brief 
    and link it to a specific course tracking timeline.
    """
    # Fetch all courses to populate an assignment target dropdown field
    courses = Course.objects.all()
    
    if request.method == 'POST':
        course_id = request.POST.get('course')
        title = request.POST.get('title')
        description = request.POST.get('description')
        
        # CRITICAL: Capturing files requires reading request.FILES explicitly!
        file_brief = request.FILES.get('file_brief')
        due_date = request.POST.get('due_date')
        
        if course_id and title and file_brief and due_date:
            selected_course = get_object_or_404(Course, id=course_id)
            
            # Commit the new assignment parameters directly into the database
            Assignment.objects.create(
                course=selected_course,
                title=title,
                description=description,
                file_brief=file_brief,
                due_date=due_date
            )
            return redirect('courses:course_list') # Direct back to catalog view upon success
            
    return render(request, 'assignments/upload_assignment.html', {'courses': courses})


@login_required
def submit_solution(request, assignment_id):
    """
    Acts as a secure dropbox portal where a logged-in student user uploads 
    their completed homework solution file archive.
    """
    # 1. Fetch the targeted assignment assignment brief task details
    assignment = get_object_or_404(Assignment, id=assignment_id)
    
    # 2. Extract the specific student profile attached to this logged-in account
    student_profile = get_object_or_404(Student, user=request.user)
    
    if request.method == 'POST':
        file_submission = request.FILES.get('file_submission')
        remarks = request.POST.get('remarks')
        
        if file_submission:
            # Safely log or update the unique row tracking student submissions
            AssignmentSubmission.objects.update_or_create(
                assignment=assignment,
                student=student_profile,
                defaults={
                    'file_submission': file_submission,
                    'remarks': remarks,
                    'submitted_at': timezone.now() # Manually overwrite timestamp on re-upload
                }
            )
            return redirect('courses:my_courses') # Redirect back to the student study dashboard portal
            
    return render(request, 'assignments/submit_solution.html', {'assignment': assignment})