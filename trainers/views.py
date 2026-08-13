import json
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.generic import TemplateView
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator  
from django.views.decorators.csrf import csrf_exempt  
from django.db.models import Avg, Q

# Models
from .models import Trainer, Note
from students.models import Student as EnrolledStudent
from assessments.models import Quiz  
from courses.models import Trainer as CourseTrainer, Course, Batch  
from assignments.models import Assignment 

# --- Trainer Dashboard View ---
class TrainerDashboardView(TemplateView):
    template_name = 'trainers/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Profile Data
        if hasattr(user, 'trainer_profile') and user.trainer_profile:
            profile = user.trainer_profile
            context['trainer_name'] = profile.name
            context['avatar_initials'] = "".join([part[0] for part in profile.name.split()]).upper()[:2]
        else:
            context['trainer_name'] = "Trainer"
            context['avatar_initials'] = "TR"

        # Fetch Data
        context['enrolled_students'] = []
        if hasattr(user, 'trainer_profile'):
            course_trainer = CourseTrainer.objects.filter(email=user.trainer_profile.email).first()
            if course_trainer:
                trainer_courses = Course.objects.filter(trainer=course_trainer)
                context['enrolled_students'] = EnrolledStudent.objects.filter(enrolled_courses__in=trainer_courses).distinct()
                context['count_assessments'] = Quiz.objects.filter(course__trainer=course_trainer).count()
                context['count_assignments'] = Assignment.objects.filter(course__trainer=course_trainer).count()
                context['count_students'] = context['enrolled_students'].count()
        return context

    def post(self, request, *args, **kwargs):
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            if hasattr(request.user, 'trainer_profile'):
                Note.objects.create(
                    trainer=request.user.trainer_profile,
                    title=request.POST.get('title'),
                    category=request.POST.get('category'),
                    file=request.FILES.get('file')
                )
                return JsonResponse({'status': 'success'})
        return self.get(request, *args, **kwargs)

# --- Auth Views ---
class TrainerLoginView(LoginView):
    template_name = 'trainers/login.html'
    @method_decorator(csrf_exempt)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)
    def get_success_url(self):
        return reverse_lazy('trainers:trainer_dashboard')
    
class TrainerLogoutView(LogoutView):
    next_page = 'trainers:trainer_login'

# --- Performance Views ---
def performance_view(request):
    # (Keep your DummyStudent class and the student list creation)
    class DummyStudent:
        def __init__(self, id, name, progress):
            self.id = id
            self.user = type('obj', (object,), {'first_name': name})
            self.progress = progress

    students = [
        DummyStudent(1, "Aarav", 85),
        DummyStudent(2, "Sri", 60),
        DummyStudent(3, "Bhavya", 92),
        DummyStudent(4, "Anjanikumar", 45)
    ]
    
    selected_student = None
    student_id = request.GET.get('student_id')
    
    if student_id:
        selected_student = get_object_or_404(EnrolledStudent, id=student_id)
        # Pre-calculate counts safely matching AssignmentSubmission model structure
        selected_student.submitted_count = selected_student.submissions.count()
        total_assigned = Assignment.objects.filter(course__in=selected_student.enrolled_courses.all()).count()
        selected_student.pending_count = max(0, total_assigned - selected_student.submitted_count)
        selected_student.course_name = selected_student.enrolled_courses.first()

    return render(request, 'trainers/performance.html', {
        'students': students,
        'selected_student': selected_student
    })
    

def student_detail_view(request, student_id):
    student = get_object_or_404(EnrolledStudent, id=student_id)
    
    return render(request, 'trainers/student_detail.html', {
        'student': student,
        'attendance': student.attendance_records.all(),
        'assignments': student.submissions.all(),
        'assessments': student.quizattempt_set.all(),
    })

