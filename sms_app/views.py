from django.contrib import messages
from django.shortcuts import redirect, render

from . import services
from .forms import SMSForm
from .models import Message


def send(request):
    """Show the send form and handle a submitted SMS."""
    if request.method == 'POST':
        form = SMSForm(request.POST)
        if form.is_valid():
            recipient = form.cleaned_data['recipient']
            body = form.cleaned_data['message']

            result = services.send_sms(recipient, body)

            # Save every attempt, including failures, so history is complete.
            Message.objects.create(
                recipient=recipient,
                body=body,
                status=result['status'],
                provider_sid=result['sid'] or '',
                error_message=(result['error'] or '')[:255],
            )

            if result['ok']:
                messages.success(request, f'Message to {recipient} was submitted.')
                return redirect('send')

            messages.error(request, f'Message was not sent: {result["error"]}')
        # Failure or invalid input: fall through and re-render with the
        # typed values still in the form.
    else:
        form = SMSForm()

    return render(request, 'sms_app/send.html', {'form': form})


def history(request):
    """List all saved messages, newest first (see Message.Meta.ordering)."""
    return render(request, 'sms_app/history.html', {'message_list': Message.objects.all()})
