from django.contrib import admin
from .models import Bio, ContactMessage

@admin.register(Bio)
class BioAdmin(admin.ModelAdmin):
    list_display = ('name', 'job_title', 'email', 'city')

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at')
    readonly_fields = ('name', 'email', 'subject', 'message', 'created_at')
