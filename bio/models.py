from django.db import models

class Bio(models.Model):
    name = models.CharField(max_length=100)
    job_title = models.CharField(max_length=150)
    profile_picture = models.ImageField(upload_to='bio/')
    description = models.TextField()
    about_me = models.TextField(blank=True, default='')
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    city = models.CharField(max_length=100)
    github_url = models.URLField(blank=True, null=True)
    linkedin_url = models.URLField(blank=True, null=True)
    university = models.CharField(max_length=150, default="UMT, Lahore")
    degree_program = models.CharField(max_length=150, default="BS CS (6th Semester)")
    status = models.CharField(max_length=100, default="Available for Internships")

    def __str__(self):
        return f"{self.name} - {self.job_title}"

    class Meta:
        verbose_name = "Bio"
        verbose_name_plural = "Bio"

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.name} - {self.subject}"

    class Meta:
        verbose_name = "Contact Message"
        verbose_name_plural = "Contact Messages"
        ordering = ['-created_at']
