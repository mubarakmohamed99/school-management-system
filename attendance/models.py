from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from accounts.models import User
from academics.models import Class, Section, AcademicYear


class StudentAttendance(models.Model):
    """Model to track student attendance."""
    ATTENDANCE_STATUS = (
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('excused', 'Excused'),
        ('half_day', 'Half Day'),
    )

    student = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'student'},
        related_name='student_attendance_records'
    )
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=10, choices=ATTENDANCE_STATUS, default='present')
    class_name = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    section = models.ForeignKey(
        Section,
        on_delete=models.CASCADE,
        related_name='attendance_records',
        null=True,
        blank=True
    )
    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.CASCADE,
        related_name='student_attendance_records'
    )
    remarks = models.TextField(blank=True, null=True)
    marked_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='marked_student_attendance'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('student attendance')
        verbose_name_plural = _('student attendance')
        unique_together = ('student', 'date')
        ordering = ['-date', 'student__first_name']

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.date} - {self.get_status_display()}"


class StaffAttendance(models.Model):
    """Model to track staff (teachers and other staff) attendance."""
    ATTENDANCE_STATUS = (
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('on_leave', 'On Leave'),
        ('half_day', 'Half Day'),
    )

    staff = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type__in': ['teacher', 'staff']},
        related_name='staff_attendance_records'
    )
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=10, choices=ATTENDANCE_STATUS, default='present')
    check_in = models.TimeField(blank=True, null=True)
    check_out = models.TimeField(blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)
    marked_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='marked_staff_attendance',
        limit_choices_to={'user_type__in': ['admin', 'principal']}
    )
    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.CASCADE,
        related_name='staff_attendance_records'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('staff attendance')
        verbose_name_plural = _('staff attendance')
        unique_together = ('staff', 'date')
        ordering = ['-date', 'staff__first_name']

    def __str__(self):
        return f"{self.staff.get_full_name()} - {self.date} - {self.get_status_display()}"


class LeaveApplication(models.Model):
    """Model for staff and teachers to apply for leave."""
    LEAVE_TYPES = (
        ('sick', 'Sick Leave'),
        ('casual', 'Casual Leave'),
        ('maternity', 'Maternity Leave'),
        ('paternity', 'Paternity Leave'),
        ('bereavement', 'Bereavement Leave'),
        ('other', 'Other'),
    )

    LEAVE_STATUS = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    )

    applicant = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type__in': ['teacher', 'staff']},
        related_name='leave_applications'
    )
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPES)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=10, choices=LEAVE_STATUS, default='pending')
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_leaves',
        limit_choices_to={'user_type__in': ['admin', 'principal']}
    )
    rejection_reason = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date', '-created_at']
        verbose_name = _('leave application')
        verbose_name_plural = _('leave applications')

    def __str__(self):
        return f"{self.applicant.get_full_name()} - {self.get_leave_type_display()} - {self.start_date} to {self.end_date}"

    @property
    def duration(self):
        """Return the duration of leave in days."""
        return (self.end_date - self.start_date).days + 1


class AttendanceReport(models.Model):
    """Model to store attendance reports and statistics."""
    REPORT_TYPES = (
        ('daily', 'Daily'),
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
        ('custom', 'Custom'),
    )

    report_type = models.CharField(max_length=10, choices=REPORT_TYPES)
    title = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    generated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='generated_reports'
    )
    file = models.FileField(upload_to='attendance_reports/', blank=True, null=True)
    filters = models.JSONField(blank=True, null=True)  # Store filter criteria as JSON
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('attendance report')
        verbose_name_plural = _('attendance reports')

    def __str__(self):
        return f"{self.title} - {self.get_report_type_display()} - {self.start_date}"
