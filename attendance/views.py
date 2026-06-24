from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from datetime import date
from students.models import Student
from .models import Attendance

@login_required
def mark_attendance(request):
    """
    Allows a trainer to view all students and log their attendance 
    for the current calendar day.
    """
    # 1. Fetch all registered students to populate our attendance roster sheet
    all_students = Student.objects.all()
    today_date = date.today()
    
    if request.method == 'POST':
        # 2. Process the form submission loop when the trainer clicks 'Save Attendance'
        for student in all_students:
            # Look for the radio button choice corresponding to this specific student's ID
            status_value = request.POST.get(f'status_{student.id}')
            
            if status_value:
                # Update an existing record or create a fresh one for today dynamically
                Attendance.objects.update_or_create(
                    student=student,
                    date=today_date,
                    defaults={'status': status_value}
                )
        return redirect('mark_attendance_success') # Redirect to a confirmation screen or dashboard
        
    return render(request, 'attendance/mark_attendance.html', {
        'students': all_students,
        'today': today_date
    })


from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from students.models import Student
from .models import Attendance

@login_required
def view_attendance(request):
    """
    Safely retrieves and displays attendance metrics for logged-in students.
    """
    try:
        # Try to locate the Student profile tied to this logged-in account
        student_profile = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        # Safe fallback state if an Admin or Trainer views this page
        return render(request, 'attendance/view_attendance.html', {
            'error_message': "You are logged in as an Admin or Trainer. Student analytics screens are only accessible to Student profiles."
        })
    
    # If the student profile exists, run the queries normally
    my_records = Attendance.objects.filter(student=student_profile).order_by('-date')
    total_days = my_records.count()
    present_days = my_records.filter(status='Present').count()
    
    attendance_percentage = (present_days / total_days * 100) if total_days > 0 else 0
    
    return render(request, 'attendance/view_attendance.html', {
        'records': my_records,
        'percentage': round(attendance_percentage, 1),
        'total': total_days,
        'present': present_days
    })