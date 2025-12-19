from django.contrib import admin
from .models import (
    ExamType, Exam, ExamSchedule, GradeScale, 
    ExamResult, ResultSummary, ExamTimetable, MarkSubmission
)


@admin.register(ExamType)
class ExamTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'code', 'description')
    ordering = ('name',)


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ('name', 'get_exam_type', 'get_class_name', 'get_section', 'start_date', 'end_date', 'is_published')
    list_filter = ('exam_type', 'class_name', 'section', 'is_published')
    search_fields = ('name', 'description', 'class_name__name', 'section__name', 'subject__name')
    raw_id_fields = ('created_by', 'class_name', 'section', 'subject', 'academic_year')
    date_hierarchy = 'start_date'
    
    def get_exam_type(self, obj):
        return str(obj.exam_type)
    get_exam_type.short_description = 'Exam Type'
    get_exam_type.admin_order_field = 'exam_type__name'
    
    def get_class_name(self, obj):
        return str(obj.class_name) if obj.class_name else None
    get_class_name.short_description = 'Class'
    get_class_name.admin_order_field = 'class_name__name'
    
    def get_section(self, obj):
        return str(obj.section) if obj.section else None
    get_section.short_description = 'Section'


@admin.register(ExamSchedule)
class ExamScheduleAdmin(admin.ModelAdmin):
    list_display = ('get_exam', 'get_subject', 'exam_date', 'start_time', 'end_time', 'room_number')
    list_filter = ('exam', 'subject', 'exam_date')
    search_fields = ('exam__name', 'subject__name', 'room_number')
    raw_id_fields = ('exam', 'subject')
    date_hierarchy = 'exam_date'
    
    def get_exam(self, obj):
        return str(obj.exam)
    get_exam.short_description = 'Exam'
    get_exam.admin_order_field = 'exam__name'
    
    def get_subject(self, obj):
        return str(obj.subject)
    get_subject.short_description = 'Subject'
    get_subject.admin_order_field = 'subject__name'


@admin.register(GradeScale)
class GradeScaleAdmin(admin.ModelAdmin):
    list_display = ('name', 'grade', 'min_percentage', 'max_percentage', 'grade_point', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'grade', 'remarks')
    ordering = ('-min_percentage',)


@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    list_display = ('get_exam_schedule', 'get_student', 'marks_obtained', 'grade', 'is_absent', 'is_published')
    list_filter = ('is_absent', 'is_published', 'exam_schedule__exam')
    search_fields = ('student__first_name', 'student__last_name', 'exam_schedule__exam__name', 'exam_schedule__subject__name')
    raw_id_fields = ('exam_schedule', 'student', 'created_by')
    readonly_fields = ('published_at', 'created_at', 'updated_at')
    
    def get_exam_schedule(self, obj):
        return str(obj.exam_schedule)
    get_exam_schedule.short_description = 'Exam Schedule'
    
    def get_student(self, obj):
        return obj.student.get_full_name()
    get_student.short_description = 'Student'
    get_student.admin_order_field = 'student__first_name'


@admin.register(ResultSummary)
class ResultSummaryAdmin(admin.ModelAdmin):
    list_display = ('get_exam', 'get_student', 'obtained_marks', 'percentage', 'grade', 'rank', 'is_published')
    list_filter = ('is_published', 'exam', 'grade')
    search_fields = ('student__first_name', 'student__last_name', 'exam__name')
    raw_id_fields = ('exam', 'student')
    readonly_fields = ('published_at', 'created_at', 'updated_at')
    
    def get_exam(self, obj):
        return str(obj.exam)
    get_exam.short_description = 'Exam'
    get_exam.admin_order_field = 'exam__name'
    
    def get_student(self, obj):
        return obj.student.get_full_name()
    get_student.short_description = 'Student'
    get_student.admin_order_field = 'student__first_name'


@admin.register(ExamTimetable)
class ExamTimetableAdmin(admin.ModelAdmin):
    list_display = ('get_exam', 'get_subject', 'exam_date', 'start_time', 'end_time', 'room_number', 'get_supervisor')
    list_filter = ('exam', 'subject', 'exam_date')
    search_fields = ('exam__name', 'subject__name', 'room_number', 'supervisor__first_name', 'supervisor__last_name')
    raw_id_fields = ('exam', 'subject', 'supervisor')
    date_hierarchy = 'exam_date'
    
    def get_exam(self, obj):
        return str(obj.exam)
    get_exam.short_description = 'Exam'
    get_exam.admin_order_field = 'exam__name'
    
    def get_subject(self, obj):
        return str(obj.subject)
    get_subject.short_description = 'Subject'
    get_subject.admin_order_field = 'subject__name'
    
    def get_supervisor(self, obj):
        return obj.supervisor.get_full_name() if obj.supervisor else None
    get_supervisor.short_description = 'Supervisor'


@admin.register(MarkSubmission)
class MarkSubmissionAdmin(admin.ModelAdmin):
    list_display = ('get_exam', 'get_subject', 'get_submitted_by', 'status', 'submitted_at', 'get_approved_by')
    list_filter = ('status', 'exam', 'subject')
    search_fields = ('exam__name', 'subject__name', 'submitted_by__first_name', 'submitted_by__last_name')
    raw_id_fields = ('exam', 'subject', 'submitted_by', 'approved_by')
    readonly_fields = ('submitted_at', 'approved_at', 'created_at', 'updated_at')
    
    def get_exam(self, obj):
        return str(obj.exam)
    get_exam.short_description = 'Exam'
    get_exam.admin_order_field = 'exam__name'
    
    def get_subject(self, obj):
        return str(obj.subject)
    get_subject.short_description = 'Subject'
    get_subject.admin_order_field = 'subject__name'
    
    def get_submitted_by(self, obj):
        return obj.submitted_by.get_full_name() if obj.submitted_by else None
    get_submitted_by.short_description = 'Submitted By'
    
    def get_approved_by(self, obj):
        return obj.approved_by.get_full_name() if obj.approved_by else None
    get_approved_by.short_description = 'Approved By'
