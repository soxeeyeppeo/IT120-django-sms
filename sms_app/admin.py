from django.contrib import admin

from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'status', 'created_at', 'provider_sid')
    list_filter = ('status',)
    search_fields = ('recipient', 'body')
    readonly_fields = ('created_at',)
