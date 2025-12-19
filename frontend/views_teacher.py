from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from academics.models import ClassSubject
from exams.models import Exam, ExamSchedule, MarkSubmission, ExamResult
from accounts.models import User

def teacher_required(user):
    return user.is_authenticated and user.user_type in ['teacher', 'admin']

@login_required
@user_passes_test(teacher_required, login_url='login')
def teacher_dashboard(request):
    context = {
        'page_title': 'Teacher Dashboard',
        'active_page': 'dashboard',
    }
    return render(request, 'teacher/dashboard.html', context)

@login_required
@user_passes_test(teacher_required, login_url='login')
def submission_portal(request):
    # Get subjects taught by the teacher
    subjects = ClassSubject.objects.filter(teacher=request.user)
    exams = Exam.objects.filter(
        class_name__in=subjects.values_list('class_name', flat=True).distinct(),
        end_date__gte=timezone.now().date()  # Only show current and upcoming exams
    )
    
    context = {
        'page_title': 'Submission Portal',
        'active_page': 'submissions',
        'subjects': subjects,
        'exams': exams,
    }
    return render(request, 'teacher/submission_portal.html', context)

@login_required
@user_passes_test(teacher_required, login_url='login')
def submit_marks(request, exam_id, subject_id):
    exam = Exam.objects.get(id=exam_id)
    subject = ClassSubject.objects.get(id=subject_id)
    
    if request.method == 'POST':
        # Process the form submission
        student_ids = request.POST.getlist('student_id')
        marks_list = request.POST.getlist('marks')
        
        for student_id, marks in zip(student_ids, marks_list):
            student = User.objects.get(id=student_id)
            exam_schedule = ExamSchedule.objects.get(exam=exam, subject=subject.subject)
            
            # Create or update exam result
            ExamResult.objects.update_or_create(
                exam_schedule=exam_schedule,
                student=student,
                defaults={
                    'marks_obtained': marks if marks else None,
                    'is_absent': not bool(marks),
                    'created_by': request.user
                }
            )
        
        # Create a submission record
        MarkSubmission.objects.create(
            exam=exam,
            subject=subject.subject,
            submitted_by=request.user,
            status='submitted'
        )
        
        messages.success(request, 'Marks submitted successfully!')
        return redirect('teacher_submission_portal')
    
    # Get students for this class and subject
    students = User.objects.filter(
        user_type='student',
        student_profile__class_name=exam.class_name,
        student_profile__section=exam.section
    )
    
    context = {
        'page_title': 'Submit Marks',
        'active_page': 'submissions',
        'exam': exam,
        'subject': subject,
        'students': students,
    }
    return render(request, 'teacher/submit_marks.html', context)
