from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.template.loader import get_template
from xhtml2pdf import pisa  

# Central database models
from .models import Course
from students.models import Student
from attendance.models import Attendance
from assessments.models import QuizAttempt
from django.shortcuts import render, get_object_or_404
from .models import Course

# Inside courses/views.py
# Inside courses/views.py
# 1. KEEP THIS ONE (At the top)
# Inside courses/views.py

# Inside courses/views.py
from django.shortcuts import render
from django.template.loader import TemplateDoesNotExist, get_template
from django.http import Http404

# Inside courses/views.py
def course_detail(request, course_name):
    # Add the extra 'courses/' step to match your exact file tree nesting layout
    template_path = f"courses/courses/{course_name}.html"
    
    try:
        get_template(template_path)
        return render(request, template_path, {'course_name': course_name})
    except TemplateDoesNotExist:
        raise Http404("This course layout template does not exist.")


def course_list(request):
    all_courses = Course.objects.all()
    return render(request, 'courses/course_list.html', {'courses': all_courses})






@login_required
def my_courses(request):
    """
    Renders the custom student dashboard tracking courses the logged-in user belongs to.
    """
    try:
        student_profile = Student.objects.get(user=request.user)
        enrolled_courses = student_profile.courses.all() if hasattr(student_profile, 'courses') else Course.objects.all()
    except Student.DoesNotExist:
        enrolled_courses = None
        
    return render(request, 'courses/my_courses.html', {
        'enrolled_courses': enrolled_courses
    })


@login_required
def enroll_in_course(request, course_id):
    """
    FIX: Handles student enrollment actions into a target course curriculum block.
    """
    course = get_object_or_404(Course, id=course_id)
    try:
        student_profile = Student.objects.get(user=request.user)
        # Safely associate this course with the student's enrollment tracks
        if hasattr(student_profile, 'courses'):
            student_profile.courses.add(course)
    except Student.DoesNotExist:
        # Pass a fallback warning stream if an admin account attempts actions
        return HttpResponse("Admin/Trainer accounts cannot enroll in course rosters.", status=400)
        
    return redirect('my_courses')


@login_required
def generate_certificate(request, course_id):
    """
    Validates course performance data parameters against regulatory limits.
    Compiles and delivers a downloadable certificate PDF if benchmarks are met.
    """
    student = get_object_or_404(Student, user=request.user)
    course = get_object_or_404(Course, id=course_id)
    
    # 1. Verification Check: Calculate Running Attendance Pacing Metrics
    records = Attendance.objects.filter(student=student)
    total_days = records.count()
    present_days = records.filter(status='Present').count()
    attendance_rate = (present_days / total_days * 100) if total_days > 0 else 0
    
    # 2. Verification Check: Calculate Assessment Score Averages
    attempts = QuizAttempt.objects.filter(student=student, quiz__course=course)
    total_attempts = attempts.count()
    total_score = sum([attempt.score for attempt in attempts])
    average_score = (total_score / total_attempts) if total_attempts > 0 else 0
    
    # 3. Compliance Guard: Intercept compilation requests if criteria are unfulfilled
    if attendance_rate < 75 or average_score < 60:
        return HttpResponse(
            f"Certificate Locked. Your current stats (Attendance: {round(attendance_rate, 1)}%, "
            f"Quiz Avg: {round(average_score, 1)}%) do not meet graduation minimum benchmarks.",
            status=403
        )
        
    # 4. Processing Phase: Map context variables matching your specification requirements
    context = {
        'student_name': student.user.get_full_name() or student.user.username,
        'course_name': course.course_name,
        'completion_date': attempts.latest('attempted_at').attempted_at.date() if attempts.exists() else "2026-06-17",
        'trainer_name': course.trainer.name if hasattr(course, 'trainer') and course.trainer else "Institute Director"
    }
    
    # 5. Rendering Engine: Load template, parse string tokens, and render to PDF binary
    template = get_template('certificates/certificate_template.html')
    html_content = template.render(context)
    
    # Configure browser headers to trigger a clean file download modal windows
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Certificate_{course.id}.pdf"'
    
    # Compile the HTML canvas layout into raw PDF bytes stream
    pisa_status = pisa.CreatePDF(html_content, dest=response)
    
    if pisa_status.err:
        return HttpResponse('Internal file generation streaming error encountered.', status=500)
        
    return response