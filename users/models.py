from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.


class CustomUser(AbstractUser):
    class Role(models.TextChoices):
        JOB_SEEKER = 'JOB_SEEKER', 'Job Seeker'
        RECRUITER = 'RECRUITER', 'Recruiter'

    role = models.CharField(
        max_length=50,
        choices=Role.choices,
        help_text="The role of the user, determining their permissions and dashboard."
    )
    
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True,
        null=True,
        help_text="User's profile picture."
    )
    
    title = models.CharField(
        max_length=100,
        blank=True,
        help_text="User's title or headline (e.g., 'Senior Python Developer')."
    )
    resume = models.FileField(
    upload_to='resumes/',
    blank=True,
    null=True,
    help_text="User's uploaded resume (PDF, DOCX, etc.)"
)

   