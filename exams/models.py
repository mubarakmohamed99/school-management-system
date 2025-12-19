from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from accounts.models import User
from academics.models import Class, Section, Subject, AcademicYear


class ExamType(models.Model):
    """Represents different types of exams (e.g., Midterm, Final, Quiz)."""
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = _('exam type')
        verbose_name_plural = _('exam types')

    def __str__(self):
        return self.name


class Exam(models.Model):
    """Represents an examination event."""
    name = models.CharField(max_length=200)
    exam_type = models.ForeignKey(
        ExamType,
        on_delete=models.CASCADE,
        related_name='exams'
    )
    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.CASCADE,
        related_name='exams_exams'
    )
    class_name = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='exams_exams'
    )
    section = models.ForeignKey(
        Section,
        on_delete=models.CASCADE,
        related_name='exams_exams',
        null=True,
        blank=True
    )
    subject = models.ManyToManyField(
        Subject,
        related_name='exams_exams',
        blank=True
    )
    start_date = models.DateField()
    end_date = models.DateField()
    total_marks = models.DecimalField(max_digits=6, decimal_places=2)
    passing_marks = models.DecimalField(max_digits=6, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    is_published = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_exams_exams',
        limit_choices_to={'user_type__in': ['teacher', 'admin']}
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date', 'name']
        verbose_name = _('exam')
        verbose_name_plural = _('exams')

    def __str__(self):
        return f"{self.name} - {self.exam_type.name} - {self.class_name.name}"

    @property
    def is_active(self):
        today = timezone.now().date()
        return self.start_date <= today <= self.end_date


class ExamSchedule(models.Model):
    """Detailed schedule for each exam subject."""
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name='schedules'
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='exams_exam_schedules'  # Changed from 'exam_schedules'
    )
    exam_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    room_number = models.CharField(max_length=20, blank=True, null=True)
    max_marks = models.DecimalField(max_digits=6, decimal_places=2)
    passing_marks = models.DecimalField(max_digits=6, decimal_places=2)
    exam_instructions = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['exam_date', 'start_time']
        verbose_name = _('exam schedule')
        verbose_name_plural = _('exam schedules')
        unique_together = ('exam', 'subject')

    def __str__(self):
        return f"{self.exam.name} - {self.subject.name} - {self.exam_date}"

    @property
    def duration(self):
        """Calculate exam duration in minutes."""
        return (self.end_time.hour * 60 + self.end_time.minute) - \
               (self.start_time.hour * 60 + self.start_time.minute)


class GradeScale(models.Model):
    """Grade scale for converting marks to grades."""
    name = models.CharField(max_length=100)
    grade = models.CharField(max_length=5)
    min_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    max_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    grade_point = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(4.00)]
    )
    remarks = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-min_percentage']
        verbose_name = _('grade scale')
        verbose_name_plural = _('grade scales')

    def __str__(self):
        return f"{self.grade} ({self.min_percentage}% - {self.max_percentage}%)"


class ExamResult(models.Model):
    """Stores individual student exam results."""
    exam_schedule = models.ForeignKey(
        ExamSchedule,
        on_delete=models.CASCADE,
        related_name='results'
    )
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'student'},
        related_name='exam_results'
    )
    marks_obtained = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True
    )
    grade = models.CharField(max_length=5, blank=True, null=True)
    grade_point = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(4.00)]
    )
    remarks = models.TextField(blank=True, null=True)
    is_absent = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(blank=True, null=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='entered_results',
        limit_choices_to={'user_type__in': ['teacher', 'admin']}
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('exam_schedule', 'student')
        ordering = ['exam_schedule__exam_date', 'student__first_name']
        verbose_name = _('exam result')
        verbose_name_plural = _('exam results')

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.exam_schedule.exam.name} - {self.exam_schedule.subject.name}"

    @property
    def percentage(self):
        if self.marks_obtained is not None:
            return (self.marks_obtained / self.exam_schedule.max_marks) * 100
        return None

    @property
    def is_passed(self):
        if self.marks_obtained is not None:
            return self.marks_obtained >= self.exam_schedule.passing_marks
        return False


class ResultSummary(models.Model):
    """Summary of student results for an exam."""
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name='result_summaries'
    )
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'student'},
        related_name='result_summaries'
    )
    total_marks = models.DecimalField(max_digits=8, decimal_places=2)
    obtained_marks = models.DecimalField(max_digits=8, decimal_places=2)
    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    grade = models.CharField(max_length=5)
    grade_point = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(4.00)]
    )
    rank = models.PositiveIntegerField()
    total_students = models.PositiveIntegerField()
    remarks = models.TextField(blank=True, null=True)
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('exam', 'student')
        ordering = ['rank']
        verbose_name = _('result summary')
        verbose_name_plural = _('result summaries')

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.exam.name} - Rank: {self.rank}"


class ExamTimetable(models.Model):
    """Timetable for exams."""
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name='timetables'
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='exam_timetables'
    )
    exam_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    duration = models.PositiveIntegerField(help_text="Duration in minutes")
    room_number = models.CharField(max_length=50, blank=True, null=True)
    supervisor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'user_type__in': ['teacher', 'staff']},
        related_name='supervising_exams'
    )
    additional_instructions = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['exam_date', 'start_time']
        verbose_name = _('exam timetable')
        verbose_name_plural = _('exam timetables')
        unique_together = ('exam', 'subject')

    def __str__(self):
        return f"{self.exam.name} - {self.subject.name} - {self.exam_date}"


class MarkSubmission(models.Model):
    """Tracks submission of exam marks by teachers."""
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )

    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name='mark_submissions'
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='mark_submissions'
    )
    submitted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='submitted_marks',
        limit_choices_to={'user_type': 'teacher'}
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    submitted_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_marks',
        limit_choices_to={'user_type__in': ['admin', 'principal']}
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('exam', 'subject')
        ordering = ['-submitted_at']
        verbose_name = _('mark submission')
        verbose_name_plural = _('mark submissions')

    def __str__(self):
        return f"{self.exam.name} - {self.subject.name} - {self.get_status_display()}"
