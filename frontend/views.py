from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from django.http import Http404

# Import models
from academics.models import Notice
from exams.models import ExamResult, ResultSummary

def login(request):
    if request.user.is_authenticated:
        # Redirect to appropriate dashboard based on user type
        if hasattr(request.user, 'user_type'):
            if request.user.user_type == 'student':
                return redirect('student_dashboard')
            elif request.user.user_type == 'teacher':
                return redirect('teacher_dashboard')
            elif request.user.user_type in ['staff', 'admin']:
                return redirect('staff_dashboard')
        return redirect('dashboard')
        
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            auth_login(request, user)
            # Update last login time
            user.last_login = timezone.now()
            user.save(update_fields=['last_login'])
            
            # Redirect to appropriate dashboard based on user type
            if user.user_type == 'student':
                return redirect('student_dashboard')
            elif user.user_type == 'teacher':
                return redirect('teacher_dashboard')
            elif user.user_type == 'staff':
                return redirect('staff_dashboard')
            elif user.user_type == 'admin':
                return redirect('admin:index')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid email or password. Please try again.')
    
    return render(request, 'frontend/login.html')

def logout(request):
    auth_logout(request)
    messages.success(request, 'You have been successfully logged out.')
    return redirect('login')

@login_required
def dashboard(request):
    context = {
        'page_title': 'Dashboard',
        'user': request.user
    }
    return render(request, 'frontend/dashboard.html', context)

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
        'user': request.user
    }
    return render(request, 'student/dashboard.html', context)

def staff_required(user):
    return user.is_authenticated and user.user_type in ['staff', 'admin']

@login_required
@user_passes_test(staff_required, login_url='login')
def staff_dashboard(request):
    context = {
        'page_title': 'Staff Dashboard',
        'active_page': 'dashboard',
        'user': request.user
    }
    return render(request, 'staff/dashboard.html', context)
