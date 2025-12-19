from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User, StudentProfile, TeacherProfile, ParentProfile, StaffProfile


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'user_type', 'is_staff', 'is_active')
    list_filter = ('user_type', 'is_staff', 'is_active')
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('email',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'phone', 'address', 'date_of_birth', 'gender', 'profile_picture')}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
        (_('User Type'), {'fields': ('user_type',)}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'user_type', 'password1', 'password2', 'is_staff', 'is_active')},
        ),
    )


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'get_user', 'class_enrolled', 'section', 'admission_date')
    list_filter = ('class_enrolled', 'section')
    search_fields = ('student_id', 'user__first_name', 'user__last_name', 'user__email')
    raw_id_fields = ('user', 'parent')
    
    def get_user(self, obj):
        return obj.user.get_full_name()
    get_user.short_description = 'Student Name'
    get_user.admin_order_field = 'user__first_name'


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ('employee_id', 'get_user', 'qualification', 'joining_date')
    search_fields = ('employee_id', 'user__first_name', 'user__last_name', 'user__email')
    raw_id_fields = ('user',)
    
    def get_user(self, obj):
        return obj.user.get_full_name()
    get_user.short_description = 'Teacher Name'
    get_user.admin_order_field = 'user__first_name'


@admin.register(ParentProfile)
class ParentProfileAdmin(admin.ModelAdmin):
    list_display = ('get_user', 'occupation', 'company')
    search_fields = ('user__first_name', 'user__last_name', 'user__email', 'occupation', 'company')
    raw_id_fields = ('user',)
    
    def get_user(self, obj):
        return obj.user.get_full_name()
    get_user.short_description = 'Parent Name'
    get_user.admin_order_field = 'user__first_name'


@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):
    list_display = ('employee_id', 'get_user', 'designation', 'department', 'joining_date')
    list_filter = ('designation', 'department')
    search_fields = ('employee_id', 'user__first_name', 'user__last_name', 'user__email', 'designation')
    raw_id_fields = ('user',)
    
    def get_user(self, obj):
        return obj.user.get_full_name()
    get_user.short_description = 'Staff Name'
    get_user.admin_order_field = 'user__first_name'
