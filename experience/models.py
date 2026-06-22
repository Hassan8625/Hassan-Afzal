from django.db import models

class Experience(models.Model):
    job_title = models.CharField(max_length=150)
    company = models.CharField(max_length=200)
    location = models.CharField(max_length=150, blank=True, null=True)
    start_date = models.CharField(max_length=50)
    end_date = models.CharField(max_length=50, default='Present')
    description = models.TextField()
    is_current = models.BooleanField(default=False)
    order = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.job_title} at {self.company}"

    class Meta:
        verbose_name = "Work Experience"
        verbose_name_plural = "Work Experiences"
        ordering = ['order']
