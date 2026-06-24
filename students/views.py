from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Student
from courses.models import Batch
from django.contrib.auth.decorators import login_required
from assessments.models import Quiz # <--- ADDED: Import the Quiz model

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
                    return redirect('students:student_dashboard') 
                else:
                    messages.error(request, "Account found, but you are not registered as a student.")
            else:
                messages.error(request, "Invalid email/username or password configuration.")
            
            return redirect('students:student_register')

    # GET Request Processing
    batches = Batch.objects.all() 
    
    return render(request, 'register.html', {'batches': batches})


# ==========================================
# SECURED DASHBOARD VIEW LINKED TO URLS.PY
# ==========================================
@login_required(login_url='students:student_register') 
def student_dashboard(request):
    try:
        # Get the profile of the logged-in student
        student_profile = request.user.student 
        
        # 1. Dynamically count registered courses (FIXED to use enrolled_courses)
        courses_count = student_profile.enrolled_courses.count()
        
        # --- NEW LOGIC: FETCH ACTUAL QUIZZES ---
        # Fetch quizzes for any course the student is currently enrolled in
        available_quizzes = Quiz.objects.filter(course__in=student_profile.enrolled_courses.all())

        # 2. Get attendance metrics
        present = getattr(student_profile, 'present_count', 0)
        absent = getattr(student_profile, 'absent_count', 0)
        total_classes = present + absent
        
        # Calculate overall attendance percentage safely
        attendance_percentage = int((present / total_classes) * 100) if total_classes > 0 else 0
        
    except AttributeError:
        # Fallback if a user logs in but doesn't have a student profile created yet
        student_profile = None
        courses_count = 0
        attendance_percentage = 0
        present = 0
        absent = 0
        available_quizzes = []

    # Pass all real-time values to your HTML layout
    context = {
        'student': student_profile,
        'courses_count': courses_count,
        'attendance_percentage': attendance_percentage,
        'present_count': present,
        'absent_count': absent,
        'quizzes': available_quizzes, # <--- NEW: Passed to HTML
    }
    
    return render(request, 'dashboard.html', context)