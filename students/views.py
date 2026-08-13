from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Student
from courses.models import Batch, Course
from assessments.models import Quiz 
from attendance.models import Attendance  # <--- IMPORTED: To fetch real-time attendance metrics

from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib import messages



def student_auth_handler(request):
    if request.method == 'POST':
        auth_mode = request.POST.get('auth_mode') # 'register' or 'signin'

        # ==========================================
        # PROCESSING PIPELINE A: REGISTER STUDENT
        # ==========================================
        if auth_mode == 'register':
            username = request.POST.get('username')
            email = request.POST.get('email')
            password = request.POST.get('password')
            full_name = request.POST.get('name')
            mobile = request.POST.get('mobile')
            batch_id = request.POST.get('batch')

            # 1. STRICT VALIDATION: Check BOTH fields explicitly before creating anything
            if User.objects.filter(username=username).exists():
                messages.error(request, "This username is already taken.")
                return redirect('students:student_register') 
                
            if User.objects.filter(email=email).exists():
                messages.error(request, "An account with this email already exists.")
                return redirect('students:student_register') 

            # 2. Split Name parameters safely
            first_name, *last_name = full_name.split(' ', 1)
            last_name = last_name[0] if last_name else ""
            
            # 3. Create the base User row
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )

            # 4. Fetch the selected Batch row
            try:
                selected_batch = Batch.objects.get(id=batch_id)
            except (Batch.DoesNotExist, ValueError):
                selected_batch = None

            # 5. Create the linked Student row (CRITICAL LINK)
            Student.objects.create(
                user=user,         
                mobile=mobile,
                batch=selected_batch
            )

            messages.success(request, "Registration successful! Switch to 'Sign In' to log in.")
            return redirect('students:student_register')

        # ==========================================
        # PROCESSING PIPELINE B: SIGN IN STUDENT
        # ==========================================
        elif auth_mode == 'signin':
            login_input = request.POST.get('email')
            password_input = request.POST.get('password')

            # Email vs username matching resolution routine
            if "@" in login_input:
                try:
                    user_record = User.objects.get(email=login_input)
                    username_to_auth = user_record.username
                except User.DoesNotExist:
                    username_to_auth = login_input
            else:
                username_to_auth = login_input

            user = authenticate(request, username=username_to_auth, password=password_input)

            if user is not None:
                if hasattr(user, 'student'):
                    auth_login(request, user)  # Securely log them in
                    messages.success(request, f"Welcome back, {user.first_name}!")
                    
                    # Check if there's a pending enrollment from session
                    if 'pending_enrollment' in request.session:
                        try:
                            course_id = request.session['pending_enrollment']
                            course = Course.objects.get(id=course_id)
                            student_profile = user.student
                            student_profile.enrolled_courses.add(course)
                            messages.success(request, f"You have been enrolled in {course.course_name}!")
                            del request.session['pending_enrollment']
                            return redirect('courses:course_detail', course_name=get_course_slug(course))
                        except (Course.DoesNotExist, Student.DoesNotExist):
                            pass
                    
                    # Check for next parameter
                    next_url = request.GET.get('next')
                    if next_url:
                        return redirect(next_url)
                    
                    return redirect('students:student_dashboard')
                else:
                    messages.error(request, "Account found, but you are not registered as a student.")
            else:
                messages.error(request, "Invalid email/username or password configuration.")
            
            return redirect('students:student_register')

    # GET Request Processing
    batches = Batch.objects.all() 
    
    return render(request, 'register.html', {'batches': batches})


def get_course_slug(course):
    """Helper to get slugified course name from Course object for URL routing"""
    from django.utils.text import slugify
    return slugify(course.course_name).lower()


# ==========================================
# SECURED DASHBOARD VIEW LINKED TO URLS.PY
# ==========================================
@login_required(login_url='students:student_register') 
def student_dashboard(request):
    try:
        # Get the profile of the logged-in student
        student_profile = request.user.student 
        
        # 1. Dynamically count registered courses
        courses_count = student_profile.enrolled_courses.count()
        
        # 2. Fetch quizzes for any course the student is currently enrolled in
        available_quizzes = Quiz.objects.filter(course__in=student_profile.enrolled_courses.all())

        # --- REAL-TIME ATTENDANCE LOGIC ROUTINE ---
        # Query attendance metrics directly from Attendance model for accurate updates
        student_records = Attendance.objects.filter(student=student_profile)
        
        present = student_records.filter(status='Present').count()
        absent = student_records.filter(status='Absent').count()
        late = student_records.filter(status='Late').count()
        
        total_classes = student_records.count()
        
        # Calculate overall attendance percentage safely matching view_attendance.py pattern
        attendance_percentage = round((present / total_classes) * 100, 1) if total_classes > 0 else 0
        
    except AttributeError:
        # Fallback if a user logs in but doesn't have a student profile created yet
        student_profile = None
        courses_count = 0
        attendance_percentage = 0
        present = 0
        absent = 0
        late = 0
        available_quizzes = []
        student_records = []

    if student_profile:
        enrolled_courses_list = student_profile.enrolled_courses.all()
        courses_count = enrolled_courses_list.count()
    else:
        enrolled_courses_list = Course.objects.none()
        courses_count = 0
    
    context = {
        'student': student_profile,
        'courses_count': courses_count,
        'attendance_percentage': attendance_percentage,
        'present_count': present,
        'absent_count': absent,
        'late_count': late,  # Accessible within dashboard if needed
        'quizzes': available_quizzes,
        'enrolled_courses': enrolled_courses_list,
        'attendance_records': student_records,
    }
    
    return render(request, 'dashboard.html', context)

def logout_view(request):
    """
    Clears the user session and redirects to the register page.
    """
    logout(request) # This actually terminates the session
    # Redirect using the URL name defined in your app_name='students' namespace
    return redirect('students:student_register')
