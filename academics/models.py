from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from accounts.models import User


class Exam(models.Model):
    """Represents an examination/assessment in the school."""
    EXAM_TYPES = (
        ('midterm', 'Mid-Term Exam'),
        ('final', 'Final Exam'),
        ('quiz', 'Quiz'),
        ('test', 'Test'),
        ('assignment', 'Assignment'),
    )

    name = models.CharField(max_length=100)
    exam_type = models.CharField(max_length=20, choices=EXAM_TYPES)
    class_name = models.ForeignKey(
        'Class',
        on_delete=models.CASCADE,
        related_name='academic_exams'
    )
    section = models.ForeignKey(
        'Section',
        on_delete=models.CASCADE,
        related_name='academic_exams',
        null=True,
        blank=True
    )
    subject = models.ManyToManyField(
        'Subject',
        related_name='academic_exams',
        blank=True
    )
    start_date = models.DateField()
    end_date = models.DateField()
    academic_year = models.ForeignKey(
        'AcademicYear',
        on_delete=models.CASCADE,
        related_name='academic_exams'
    )
    description = models.TextField(blank=True, null=True)
    is_published = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_academic_exams'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date', 'name']
        verbose_name = _('exam')
        verbose_name_plural = _('exams')

    def __str__(self):
        return f"{self.name} - {self.class_name}"

    def is_active(self):
        """Check if the exam is currently active."""
        today = timezone.now().date()
        return self.start_date <= today <= self.end_date

    def is_upcoming(self):
        """Check if the exam is in the future."""
        return timezone.now().date() < self.start_date

    def is_completed(self):
        """Check if the exam has ended."""
        return timezone.now().date() > self.end_date


class ExamSchedule(models.Model):
    """Represents the schedule for an exam's subjects."""
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name='schedules'
    )
    subject = models.ForeignKey(
        'Subject',
        on_delete=models.CASCADE,
        related_name='academic_exam_schedules'
    )
    exam_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    room_number = models.CharField(max_length=20, blank=True, null=True)
    max_marks = models.PositiveIntegerField(default=100)
    passing_marks = models.PositiveIntegerField(default=35)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['exam_date', 'start_time']
        verbose_name = _('exam schedule')
        verbose_name_plural = _('exam schedules')
        unique_together = ('exam', 'subject')

    def __str__(self):
        return f"{self.exam.name} - {self.subject.name} ({self.exam_date})"

    def is_upcoming(self):
        """Check if the exam schedule is in the future."""
        now = timezone.now()
        exam_datetime = timezone.make_aware(
            timezone.datetime.combine(self.exam_date, self.start_time)
        )
        return now < exam_datetime

    def is_ongoing(self):
        """Check if the exam is currently ongoing."""
        now = timezone.now()
        start_datetime = timezone.make_aware(
            timezone.datetime.combine(self.exam_date, self.start_time)
        )
        end_datetime = timezone.make_aware(
            timezone.datetime.combine(self.exam_date, self.end_time)
        )
        return start_datetime <= now <= end_datetime


class AcademicYear(models.Model):
    """Represents an academic year (e.g., 2024-2025)."""
    name = models.CharField(max_length=20, unique=True)
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date']
        verbose_name = _('academic year')
        verbose_name_plural = _('academic years')

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        # Ensure only one academic year is marked as current
        if self.is_current:
            AcademicYear.objects.filter(is_current=True).update(is_current=False)
        super().save(*args, **kwargs)


class Class(models.Model):
    """Represents a class/grade level (e.g., Class 1, Class 2, etc.)."""
    name = models.CharField(max_length=50, unique=True)
    code = models.CharField(max_length=10, unique=True, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    class_teacher = models.ForeignKey(
        'accounts.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        limit_choices_to={'user_type': 'teacher'},
        related_name='class_teacher_of'
    )
    academic_year = models.ForeignKey(
        AcademicYear, 
        on_delete=models.CASCADE, 
        related_name='classes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('class')
        verbose_name_plural = _('classes')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.academic_year.name})"


class Section(models.Model):
    """Represents a section within a class (e.g., Section A, Section B)."""
    name = models.CharField(max_length=10)
    class_name = models.ForeignKey(
        Class, 
        on_delete=models.CASCADE, 
        related_name='sections'
    )
    class_teacher = models.ForeignKey(
        'accounts.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        limit_choices_to={'user_type': 'teacher'},
        related_name='section_teacher_of'
    )
    capacity = models.PositiveIntegerField(default=40)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('name', 'class_name')
        ordering = ['class_name', 'name']

    def __str__(self):
        return f"{self.class_name.name} - {self.name}"

    @property
    def current_student_count(self):
        return self.students.count()


class Subject(models.Model):
    """Represents a subject that can be taught in classes."""
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class ClassSubject(models.Model):
    """Represents subjects assigned to specific classes."""
    class_name = models.ForeignKey(
        Class, 
        on_delete=models.CASCADE, 
        related_name='class_subjects'
    )
    subject = models.ForeignKey(
        Subject, 
        on_delete=models.CASCADE, 
        related_name='class_subjects'
    )
    teacher = models.ForeignKey(
        'accounts.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        limit_choices_to={'user_type': 'teacher'}
    )
    is_compulsory = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('class_name', 'subject')
        verbose_name = _('class subject')
        verbose_name_plural = _('class subjects')

    def __str__(self):
        return f"{self.class_name.name} - {self.subject.name}"


class ClassRoutine(models.Model):
    """Represents the class routine/schedule."""
    DAYS_OF_WEEK = (
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
        ('sunday', 'Sunday'),
    )

    class_name = models.ForeignKey(
        Class, 
        on_delete=models.CASCADE, 
        related_name='routines'
    )
    section = models.ForeignKey(
        Section, 
        on_delete=models.CASCADE, 
        related_name='routines'
    )
    subject = models.ForeignKey(
        ClassSubject, 
        on_delete=models.CASCADE, 
        related_name='routines'
    )
    day = models.CharField(max_length=10, choices=DAYS_OF_WEEK)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room_number = models.CharField(max_length=20, blank=True, null=True)
    academic_year = models.ForeignKey(
        AcademicYear, 
        on_delete=models.CASCADE, 
        related_name='routines'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['day', 'start_time']
        unique_together = ('class_name', 'section', 'day', 'start_time', 'academic_year')

    def __str__(self):
        return f"{self.class_name} - {self.section} - {self.subject} - {self.get_day_display()} ({self.start_time}-{self.end_time})"


class StudyMaterial(models.Model):
    """Represents study materials for classes/subjects."""
    MATERIAL_TYPES = (
        ('note', 'Note'),
        ('book', 'Book'),
        ('slide', 'Slide'),
        ('video', 'Video'),
        ('other', 'Other'),
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    material_type = models.CharField(max_length=10, choices=MATERIAL_TYPES)
    file = models.FileField(upload_to='study_materials/')
    class_name = models.ForeignKey(
        Class, 
        on_delete=models.CASCADE, 
        related_name='study_materials'
    )
    subject = models.ForeignKey(
        Subject, 
        on_delete=models.CASCADE, 
        related_name='study_materials',
        null=True,
        blank=True
    )
    uploaded_by = models.ForeignKey(
        'accounts.User', 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='uploaded_materials'
    )
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('study material')
        verbose_name_plural = _('study materials')

    def __str__(self):
        return self.title

    def get_file_extension(self):
        return self.file.name.split('.')[-1].lower()


class Notice(models.Model):
    """Represents notices/announcements for the school."""
    NOTICE_TYPES = (
        ('general', 'General'),
        ('academic', 'Academic'),
        ('event', 'Event'),
        ('holiday', 'Holiday'),
        ('exam', 'Exam'),
        ('other', 'Other'),
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    notice_type = models.CharField(max_length=20, choices=NOTICE_TYPES, default='general')
    target_audience = models.CharField(
        max_length=20, 
        choices=User.USER_TYPE_CHOICES,
        default='all',
        help_text="Target audience for this notice"
    )
    attachment = models.FileField(upload_to='notices/', blank=True, null=True)
    start_date = models.DateField(help_text="Date when notice becomes active")
    end_date = models.DateField(help_text="Date when notice expires")
    is_published = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        'accounts.User', 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='created_notices'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date', '-created_at']

    def __str__(self):
        return self.title

    def is_active(self):
        from django.utils import timezone
        today = timezone.now().date()
        return self.start_date <= today <= self.end_date and self.is_published
