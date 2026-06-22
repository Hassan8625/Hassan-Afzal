from django.db import models

class Project(models.Model):
    title = models.CharField(max_length=150)
    description = models.TextField()
    technologies = models.CharField(max_length=250, help_text="Comma-separated list of technologies used (e.g., 'Django, SQLite, CSS')")
    image = models.ImageField(upload_to='projects/')
    live_url = models.URLField(blank=True, null=True, help_text="Link to live deployment (optional)")
    github_url = models.URLField(blank=True, null=True, help_text="Link to github repository (optional)")
    order = models.IntegerField(default=0)

    def __str__(self):
        return self.title

    @property
    def technologies_list(self):
        if self.technologies:
            return [t.strip() for t in self.technologies.split(',')]
        return []

    class Meta:
        verbose_name = "Personal Project"
        verbose_name_plural = "Personal Projects"
        ordering = ['order']
