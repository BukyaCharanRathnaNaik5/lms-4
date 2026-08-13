from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.template.loader import get_template
from django.contrib import messages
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
    
    # Try to get the course object from database
    course = None
    for c in Course.objects.all():
        if c.course_name.lower().replace(' ', '') == course_name.lower():
            course = c
            break
    
    try:
        get_template(template_path)
        context = {'course_name': course_name}
        if course:
            context['course'] = course
        return render(request, template_path, context)
    except TemplateDoesNotExist:
        raise Http404("This course layout template does not exist.")


def course_list(request):
    all_courses = Course.objects.all()
    return render(request, 'courses/course_list.html', {'courses': all_courses})






@login_required(login_url='students:student_register')
def my_courses(request):
    """
    Renders the custom student dashboard tracking courses the logged-in user belongs to.
    """
    try:
        student_profile = Student.objects.get(user=request.user)
        enrolled_courses = student_profile.enrolled_courses.all() if hasattr(student_profile, 'enrolled_courses') else Course.objects.none()
    except Student.DoesNotExist:
        enrolled_courses = Course.objects.none()
        
    return render(request, 'courses/my_courses.html', {
        'enrolled_courses': enrolled_courses
    })


def enroll_with_login(request, course_name):
    """
    Handles enrollment with login redirect flow.
    If user is not logged in, redirects to student login page.
    After login, user is automatically enrolled in the course.
    """
    from django.utils.text import slugify
    
    # Try to find the course by matching the course_name slug
    course = None
    
    # First try to find by matching the template name to course_name
    for c in Course.objects.all():
        # Match if the filename (course_name) matches the course name
        if slugify(c.course_name).lower() == course_name.lower():
            course = c
            break
    
    # If course doesn't exist, create it automatically
    if not course:
        # Create a readable course name from the slug
        readable_name = course_name.replace('_', ' ').replace('-', ' ').title()
        
        # Create the course if it doesn't exist
        course, created = Course.objects.get_or_create(
            course_name=readable_name,
            defaults={
                'duration': '3 Months',
                'description': f'Course on {readable_name}'
            }
        )
        
        if created:
            print(f"Created new course: {readable_name}")
    
    # Check if user is authenticated
    if not request.user.is_authenticated:
        # Store the enrollment intent in session
        request.session['pending_enrollment'] = course.id
        # Redirect to student login/register page with next parameter
        return redirect(f'/students/register/?mode=signin&next=/courses/enroll/{course_name}/')
    
    # User is logged in, proceed with enrollment
    try:
        student_profile = Student.objects.get(user=request.user)
        
        # Check if student is already enrolled
        if student_profile.enrolled_courses.filter(id=course.id).exists():
            messages.info(request, f"You are already enrolled in {course.course_name}")
            return redirect('courses:course_detail', course_name=course_name)
        
        # Safely associate this course with the student's enrollment tracks
        if hasattr(student_profile, 'enrolled_courses'):
            student_profile.enrolled_courses.add(course)
            messages.success(request, f"Successfully enrolled in {course.course_name}!")
        
        # Clear the pending enrollment from session
        if 'pending_enrollment' in request.session:
            del request.session['pending_enrollment']
            
    except Student.DoesNotExist:
        messages.error(request, "You need a student account to enroll in courses.")
        return redirect('students:student_register')
    
    # Redirect to my courses page or course detail
    next_url = request.GET.get('next')
    if next_url and next_url.startswith('/courses/'):
        return redirect(next_url)
    return redirect('courses:my_courses')


@login_required(login_url='students:student_register')
def enroll_in_course(request, course_id):
    """
    FIX: Handles student enrollment actions into a target course curriculum block.
    """
    course = get_object_or_404(Course, id=course_id)
    try:
        student_profile = Student.objects.get(user=request.user)
        # Safely associate this course with the student's enrollment tracks
        if hasattr(student_profile, 'enrolled_courses'):
            student_profile.enrolled_courses.add(course)
    except Student.DoesNotExist:
        # Pass a fallback warning stream if an admin account attempts actions
        return HttpResponse("Admin/Trainer accounts cannot enroll in course rosters.", status=400)
        
    return redirect('courses:my_courses')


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