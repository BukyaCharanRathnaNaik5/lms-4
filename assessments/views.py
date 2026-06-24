import json
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Quiz, Question, QuizAttempt
from students.models import Student
from courses.models import Course

@login_required
def course_quizzes(request, course_id):
    """Lists all available quizzes for a specific course."""
    course = get_object_or_404(Course, id=course_id)
    quizzes = course.quizzes.all()
    return render(request, 'assessments/course_quizzes.html', {'course': course, 'quizzes': quizzes})

@login_required
def take_quiz(request, quiz_id):
    """
    Passes questions as JSON for an interactive UI and handles AJAX JSON submission.
    """
    quiz = get_object_or_404(Quiz, id=quiz_id)
    questions = quiz.questions.all()
    student_profile = get_object_or_404(Student, user=request.user)

    if request.method == 'POST':
        try:
            # Parse the JSON submitted by our interactive frontend
            data = json.loads(request.body)
            answers = data.get('answers', {})
            
            correct_count = 0
            total_questions = questions.count()

            if total_questions > 0:
                for question in questions:
                    # answers format expects: { "question_id": "A", ... }
                    selected_answer = answers.get(str(question.id))
                    if selected_answer == question.correct_answer:
                        correct_count += 1

                # Calculate final score
                score_percentage = (correct_count / total_questions) * 100 
                passed = score_percentage >= quiz.passing_score 

                # Log the attempt
                attempt = QuizAttempt.objects.create(
                    quiz=quiz,
                    student=student_profile,
                    score=round(score_percentage, 1), 
                    is_passed=passed 
                )
                
                # Return the redirect URL to the frontend script
                return JsonResponse({
                    'success': True, 
                    'redirect_url': f'/assessments/result/{attempt.id}/'
                })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    # If GET request, prepare questions for the interactive frontend UI
    questions_data = []
    for q in questions:
        questions_data.append({
            'id': q.id,
            'text': q.question_text,
            'options': [
                {'id': 'A', 'text': q.option_a},
                {'id': 'B', 'text': q.option_b},
                {'id': 'C', 'text': q.option_c},
                {'id': 'D', 'text': q.option_d},
            ]
        })

    return render(request, 'assessments/take_quiz.html', {
        'quiz': quiz,
        'questions_json': json.dumps(questions_data)
    })

@login_required
def quiz_result(request, attempt_id):
    attempt = get_object_or_404(QuizAttempt, id=attempt_id)
    return render(request, 'assessments/quiz_result.html', {'attempt': attempt})