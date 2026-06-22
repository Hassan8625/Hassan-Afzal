from django.db import models

class Skill(models.Model):
    CATEGORY_CHOICES = [
        ('Frontend', 'Frontend Development'),
        ('Backend', 'Backend Development'),
        ('Database', 'Database Management'),
        ('Tools', 'Tools & Frameworks'),
        ('Languages', 'Programming Languages'),
    ]

    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    proficiency = models.IntegerField(help_text="Enter proficiency as a percentage (e.g., 85 for 85%)")
    icon = models.CharField(max_length=50, help_text="Lucide icon identifier name (e.g., 'code', 'database', 'terminal')", default='code')

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"

    class Meta:
        verbose_name = "Skill"
        verbose_name_plural = "Skills"
        ordering = ['category', '-proficiency']
