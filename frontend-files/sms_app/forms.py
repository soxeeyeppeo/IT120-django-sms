import re

from django import forms

MAX_MESSAGE_LENGTH = 1600

# International format: "+", a country code that does not start with 0,
# and 8 to 15 digits in total after the "+".
PHONE_PATTERN = re.compile(r'^\+[1-9]\d{7,14}$')


class SMSForm(forms.Form):
    recipient = forms.CharField(
        label='Recipient phone number',
        help_text='International format, for example +639171234567.',
        error_messages={'required': 'Enter the recipient phone number.'},
        widget=forms.TextInput(attrs={
            'type': 'tel',
            'placeholder': '+639171234567',
            'autocomplete': 'tel',
            'inputmode': 'tel',
        }),
    )
    message = forms.CharField(
        label='Message',
        error_messages={'required': 'Enter a message to send.'},
        widget=forms.Textarea(attrs={'rows': 5}),
    )

    def clean_recipient(self):
        # Let people type "+63 917-123-4567" or "+63 (917) 1234567".
        number = re.sub(r'[\s\-()]', '', self.cleaned_data['recipient'])
        if not number:
            raise forms.ValidationError('Enter the recipient phone number.')
        if not PHONE_PATTERN.match(number):
            raise forms.ValidationError(
                'Enter the number in international format: start with + and the '
                'country code, then 8 to 15 digits in total, for example +639171234567.'
            )
        return number

    def clean_message(self):
        # CharField already strips outer spaces, so a message made only of
        # spaces is reported as "required" before this method runs.
        # Browsers send new lines as \r\n; count each one as a single character.
        message = self.cleaned_data['message'].replace('\r\n', '\n').replace('\r', '\n')
        if len(message) > MAX_MESSAGE_LENGTH:
            raise forms.ValidationError(
                f'The message is too long: {len(message)} characters. '
                f'The limit is {MAX_MESSAGE_LENGTH}.'
            )
        return message
