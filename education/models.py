from django.db import models

class Education(models.Model):
    degree = models.CharField(max_length=150)
    institution = models.CharField(max_length=200)
    start_date = models.CharField(max_length=50)  # e.g., "Oct 2023" or "2023"
    end_date = models.CharField(max_length=50)    # e.g., "Present" or "2027"
    description = models.TextField(blank=True, null=True)
    order = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.degree} at {self.institution}"

    class Meta:
        verbose_name = "Education Qualification"
        verbose_name_plural = "Education Qualifications"
        ordering = ['order']
