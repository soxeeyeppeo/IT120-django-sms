# TEMPORARY PLACEHOLDER created by Member 1 so the app runs.
# Member 2 owns this file and will replace it. Keep the class name SMSForm
# and the field names "recipient" and "message" (shared rules).
import re

from django import forms

PHONE_PATTERN = re.compile(r'^\+[1-9]\d{7,14}$')


class SMSForm(forms.Form):
    recipient = forms.CharField(max_length=20)
    message = forms.CharField(widget=forms.Textarea, max_length=1600)

    def clean_recipient(self):
        number = re.sub(r'[\s\-()]', '', self.cleaned_data['recipient'])
        if not PHONE_PATTERN.match(number):
            raise forms.ValidationError('Enter a number like +639171234567.')
        return number
