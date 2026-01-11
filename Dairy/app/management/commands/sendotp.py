from django.core.management.base import BaseCommand, CommandError
from app.otp_service import send_otp_email


class Command(BaseCommand):
    help = 'Send an OTP code to the given email (for testing).'

    def add_arguments(self, parser):
        parser.add_argument('email', help='Destination email address')
        parser.add_argument('--otp', help='Specify a 6-digit OTP to send (optional)')
        parser.add_argument('--show', action='store_true', help='Print the OTP to stdout')

    def handle(self, *args, **options):
        email = options['email']
        otp = options.get('otp')
        if otp and (len(otp) != 6 or not otp.isdigit()):
            raise CommandError('If provided, --otp must be exactly 6 digits')

        try:
            sent_otp = send_otp_email(email, otp)
        except Exception as exc:
            raise CommandError(f'Failed to send OTP: {exc}')

        if options.get('show'):
            self.stdout.write(f'OTP sent to {email}: {sent_otp}')
        else:
            self.stdout.write(self.style.SUCCESS(f'OTP sent to {email}'))
