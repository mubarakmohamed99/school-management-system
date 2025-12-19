from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from academics.models import Class, Section, Notice
from exams.models import Exam, ExamResult, ResultSummary

def student_required(user):
    return user.is_authenticated and user.user_type == 'student'

@login_required
@user_passes_test(student_required, login_url='login')
def student_dashboard(request):
    # Get student's class and section
    student_profile = request.user.student_profile
    class_name = student_profile.class_name
    section = student_profile.section
    
    # Get upcoming exams
    upcoming_exams = Exam.objects.filter(
        class_name=class_name,
        section=section,
        end_date__gte=timezone.now().date()
    ).order_by('start_date')[:3]
    
    # Get recent announcements
    recent_announcements = Notice.objects.filter(
        target_audience__in=['all', 'student']
    ).order_by('-created_at')[:5]
    
    # Get recent results
    recent_results = ResultSummary.objects.filter(
        student=request.user
    ).order_by('-created_at')[:3]
    
    context = {
        'page_title': 'Student Dashboard',
        'active_page': 'dashboard',
        'upcoming_exams': upcoming_exams,
        'recent_announcements': recent_announcements,
        'recent_results': recent_results,
    }
    return render(request, 'student/dashboard.html', context)

@login_required
@user_passes_test(student_required, login_url='login')
def student_results(request):
    # Get all results for the student
    results = ResultSummary.objects.filter(
        student=request.user
    ).order_by('-exam__start_date')
    
    context = {
        'page_title': 'My Results',
        'active_page': 'results',
        'results': results,
    }
    return render(request, 'student/results.html', context)

@login_required
@user_passes_test(student_required, login_url='login')
def result_detail(request, result_id):
    # Get the specific result
    try:
        result = ResultSummary.objects.get(id=result_id, student=request.user)
        exam_results = ExamResult.objects.filter(
            student=request.user,
            exam_schedule__exam=result.exam
        )
        
        context = {
            'page_title': f'Result: {result.exam.name}',
            'active_page': 'results',
            'result': result,
            'exam_results': exam_results,
        }
        return render(request, 'student/result_detail.html', context)
    except ResultSummary.DoesNotExist:
        messages.error(request, 'Result not found or access denied.')
        return redirect('student_results')

@login_required
@user_passes_test(student_required, login_url='login')
def announcements(request):
    # Get all announcements for students
    announcements = Notice.objects.filter(
        target_audience__in=['all', 'student']
    ).order_by('-created_at')
    
    context = {
        'page_title': 'Announcements',
        'active_page': 'announcements',
        'announcements': announcements,
    }
    return render(request, 'student/announcements.html', context)

@login_required
@user_passes_test(student_required, login_url='login')
def view_announcement(request, announcement_id):
    # Get the specific announcement
    try:
        announcement = Notice.objects.get(
            id=announcement_id,
            target_audience__in=['all', 'student']
        )
        
        context = {
            'page_title': announcement.title,
            'active_page': 'announcements',
            'announcement': announcement,
        }
        return render(request, 'student/view_announcement.html', context)
    except Notice.DoesNotExist:
        messages.error(request, 'Announcement not found or access denied.')
        return redirect('announcements')
