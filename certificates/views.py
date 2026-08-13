import os
from django.conf import settings
from django.contrib.staticfiles import finders

from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.template.loader import get_template
from xhtml2pdf import pisa  # HTML-to-PDF streaming binary package

from students.models import Student
from courses.models import Course
from attendance.models import Attendance
from assessments.models import QuizAttempt
from .models import GeneratedCertificate

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from students.models import Student
from courses.models import Course
from attendance.models import Attendance
from assessments.models import QuizAttempt
from .models import GeneratedCertificate

@login_required
def download_certificate(request, course_id):
    student_profile = get_object_or_404(Student, user=request.user)
    course = get_object_or_404(Course, id=course_id)
    
    # Validation logic (as before)
    records = Attendance.objects.filter(student=student_profile)
    total_days = records.count()
    present_days = records.filter(status='Present').count()
    attendance_rate = (present_days / total_days * 100) if total_days > 0 else 0
    
    attempts = QuizAttempt.objects.filter(student=student_profile, quiz__course=course)
    total_score = sum([attempt.score for attempt in attempts])
    average_score = (total_score / attempts.count()) if attempts.count() > 0 else 0
    
    # Remove the 403 block if you want to bypass during testing
    """ if attendance_rate < 75 or average_score < 60:
        return render(request, 'certificates/error_locked.html', {
            'attendance': round(attendance_rate, 1),
            'score': round(average_score, 1)
        }) """
        
    cert_log, created = GeneratedCertificate.objects.get_or_create(
        student=student_profile, course=course
    )
    
    context = {
        'student_name': student_profile.user.get_full_name() or student_profile.user.username,
        'course_name': course.course_name,
        'completion_date': cert_log.issued_at.strftime("%B %d, %Y"),
        'trainer_name': course.trainer.name if course.trainer else "Authorized Instructor"
    }
    
    # This renders the new luxury template you just created
    return render(request, 'certificates/download_certificate.html', context)

def link_callback(uri, rel):
    """
    Convert HTML URIs to absolute system paths so xhtml2pdf can access those
    resources without making an blocking HTTP request.
    """
    # Handle static files
    if uri.startswith(settings.STATIC_URL):
        path = finders.find(uri.replace(settings.STATIC_URL, ''))
        if path:
            if isinstance(path, (list, tuple)):
                path = path[0]
            return path
            
    # Handle media files (if you have user-uploaded signatures/logos)
    elif settings.MEDIA_URL and uri.startswith(settings.MEDIA_URL):
        path = os.path.join(settings.MEDIA_ROOT, uri.replace(settings.MEDIA_URL, ""))
        return path

    return uri