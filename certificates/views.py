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

@login_required
def download_certificate(request, course_id):
    """
    Validates performance scores and attendance tracking loops. 
    Compiles and delivers an automated PDF artifact.
    """
    student_profile = get_object_or_404(Student, user=request.user)
    course = get_object_or_404(Course, id=course_id)
    
    # 1. Compliance Rule 1: Verify Attendance Is Above 75%
    records = Attendance.objects.filter(student=student_profile)
    total_days = records.count()
    present_days = records.filter(status='Present').count()
    attendance_rate = (present_days / total_days * 100) if total_days > 0 else 0
    
    # 2. Compliance Rule 2: Verify Average Quiz Score Is Above 60%
    attempts = QuizAttempt.objects.filter(student=student_profile, quiz__course=course)
    total_attempts = attempts.count()
    total_score = sum([attempt.score for attempt in attempts])
    average_score = (total_score / total_attempts) if total_attempts > 0 else 0
    
    # 3. Validation Checkpoint
    if attendance_rate < 75 or average_score < 60:
        return HttpResponse(
            f"Certificate Locked. Current Status -> Attendance: {round(attendance_rate, 1)}% "
            f"(Req: 75%), Assessment Avg: {round(average_score, 1)}% (Req: 60%).", 
            status=403
        )
        
    # 4. Generate or fetch ledger log entry row record
    cert_log, created = GeneratedCertificate.objects.get_or_create(
        student=student_profile,
        course=course
    )
    
    # 5. Populate context template parameters
    context = {
        'student_name': student_profile.user.get_full_name() or student_profile.user.username,
        'course_name': course.course_name,
        'completion_date': cert_log.issued_at.date(),
        'trainer_name': course.trainer.name if course.trainer else "Authorized Instructor",
        'cert_id': cert_log.certificate_uuid
    }
    
    # 6. Parse and compile HTML into static document bytes stream
    template = get_template('certificates/certificate_template.html')
    html_content = template.render(context)
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Certificate_{course.id}.pdf"'
    
    pisa_status = pisa.CreatePDF(html_content, dest=response)
    if pisa_status.err:
        return HttpResponse('Fatal PDF rendering exception encountered.', status=500)
        
    return response