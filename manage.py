#!/usr/bin/env python
import os
import sys
import re


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'socialconnect.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    # If user runs `python manage.py runserver` without a port,
    # default to port 8001 to avoid colliding with other local servers.
    if 'runserver' in sys.argv:
        # Check if a host/port or port argument was provided after 'runserver'
        has_port_arg = False
        for arg in sys.argv[sys.argv.index('runserver') + 1:]:
            if arg.startswith('-'):
                continue
            # numeric or host:port
            if re.match(r'^[0-9]+$', arg) or ':' in arg:
                has_port_arg = True
                break
        if not has_port_arg:
            sys.argv.append('8001')
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
