from django.urls import path
from . import views
from .views_teacher import teacher_dashboard, submission_portal, submit_marks
from .views_student import student_dashboard, student_results, result_detail, announcements, view_announcement

app_name = 'frontend'

urlpatterns = [
    # Authentication
    path('', views.login, name='login'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    
    # Main Dashboard (for role-based redirection)
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Teacher URLs
    path('teacher/dashboard/', teacher_dashboard, name='teacher_dashboard'),
    path('teacher/submissions/', submission_portal, name='teacher_submission_portal'),
    path('teacher/submit-marks/<int:exam_id>/<int:subject_id>/', submit_marks, name='submit_marks'),
    
    # Student URLs
    path('student/dashboard/', student_dashboard, name='student_dashboard'),
    path('student/results/', student_results, name='student_results'),
    path('student/results/<int:result_id>/', result_detail, name='result_detail'),
    path('student/announcements/', announcements, name='announcements'),
    path('student/announcements/<int:announcement_id>/', view_announcement, name='view_announcement'),
    
    # Staff Dashboard (for non-teaching staff)
    path('staff/dashboard/', views.staff_dashboard, name='staff_dashboard'),
]
