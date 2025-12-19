from django.contrib import admin
from .models import (
    AcademicYear, Class, Section, Subject,
    ClassSubject, ClassRoutine, StudyMaterial, Notice
)


@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_date', 'end_date', 'is_current')
    list_filter = ('is_current',)
    search_fields = ('name',)
    ordering = ('-start_date',)


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'academic_year', 'get_class_teacher')
    list_filter = ('academic_year',)
    search_fields = ('name', 'code', 'class_teacher__first_name', 'class_teacher__last_name')
    raw_id_fields = ('class_teacher',)
    
    def get_class_teacher(self, obj):
        return obj.class_teacher.get_full_name() if obj.class_teacher else None
    get_class_teacher.short_description = 'Class Teacher'


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ('name', 'get_class_name', 'get_class_teacher', 'current_student_count')
    list_filter = ('class_name',)
    search_fields = ('name', 'class_name__name', 'class_teacher__first_name', 'class_teacher__last_name')
    raw_id_fields = ('class_teacher',)
    
    def get_class_name(self, obj):
        return str(obj.class_name)
    get_class_name.short_description = 'Class'
    get_class_name.admin_order_field = 'class_name__name'
    
    def get_class_teacher(self, obj):
        return obj.class_teacher.get_full_name() if obj.class_teacher else None
    get_class_teacher.short_description = 'Class Teacher'


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'code')
    ordering = ('name',)


@admin.register(ClassSubject)
class ClassSubjectAdmin(admin.ModelAdmin):
    list_display = ('get_class_name', 'get_subject', 'get_teacher', 'is_compulsory')
    list_filter = ('class_name', 'is_compulsory')
    search_fields = ('class_name__name', 'subject__name', 'teacher__first_name', 'teacher__last_name')
    raw_id_fields = ('teacher',)
    
    def get_class_name(self, obj):
        return str(obj.class_name)
    get_class_name.short_description = 'Class'
    get_class_name.admin_order_field = 'class_name__name'
    
    def get_subject(self, obj):
        return str(obj.subject)
    get_subject.short_description = 'Subject'
    get_subject.admin_order_field = 'subject__name'
    
    def get_teacher(self, obj):
        return obj.teacher.get_full_name() if obj.teacher else None
    get_teacher.short_description = 'Teacher'


@admin.register(ClassRoutine)
class ClassRoutineAdmin(admin.ModelAdmin):
    list_display = ('get_class_name', 'get_section', 'get_subject', 'get_day_display', 'start_time', 'end_time', 'room_number')
    list_filter = ('class_name', 'section', 'day', 'academic_year')
    search_fields = ('class_name__name', 'section__name', 'subject__subject__name', 'room_number')
    ordering = ('day', 'start_time')
    
    def get_class_name(self, obj):
        return str(obj.class_name)
    get_class_name.short_description = 'Class'
    get_class_name.admin_order_field = 'class_name__name'
    
    def get_section(self, obj):
        return str(obj.section)
    get_section.short_description = 'Section'
    
    def get_subject(self, obj):
        return str(obj.subject)
    get_subject.short_description = 'Subject'


@admin.register(StudyMaterial)
class StudyMaterialAdmin(admin.ModelAdmin):
    list_display = ('title', 'get_material_type_display', 'get_class_name', 'get_subject', 'get_uploaded_by', 'created_at')
    list_filter = ('material_type', 'class_name')
    search_fields = ('title', 'description', 'class_name__name', 'subject__name', 'uploaded_by__first_name', 'uploaded_by__last_name')
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('uploaded_by', 'subject')
    
    def get_class_name(self, obj):
        return str(obj.class_name) if obj.class_name else None
    get_class_name.short_description = 'Class'
    get_class_name.admin_order_field = 'class_name__name'
    
    def get_subject(self, obj):
        return str(obj.subject) if obj.subject else None
    get_subject.short_description = 'Subject'
    
    def get_uploaded_by(self, obj):
        return obj.uploaded_by.get_full_name() if obj.uploaded_by else None
    get_uploaded_by.short_description = 'Uploaded By'


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ('title', 'get_notice_type_display', 'get_target_audience_display', 'start_date', 'end_date', 'is_published', 'get_created_by')
    list_filter = ('notice_type', 'target_audience', 'is_published')
    search_fields = ('title', 'description', 'created_by__first_name', 'created_by__last_name')
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('created_by',)
    
    def get_created_by(self, obj):
        return obj.created_by.get_full_name() if obj.created_by else None
    get_created_by.short_description = 'Created By'
