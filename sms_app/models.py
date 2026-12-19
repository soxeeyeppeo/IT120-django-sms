from django.db import models


class Message(models.Model):
    """One SMS send attempt, saved whether it was submitted or failed."""

    STATUS_SUBMITTED = 'submitted'
    STATUS_FAILED = 'failed'
    STATUS_CHOICES = [
        (STATUS_SUBMITTED, 'Submitted'),
        (STATUS_FAILED, 'Failed'),
    ]

    recipient = models.CharField(max_length=20)
    body = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    provider_sid = models.CharField(max_length=64, blank=True)
    error_message = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']  # newest first

    def __str__(self):
        return f'{self.recipient} ({self.get_status_display()})'
