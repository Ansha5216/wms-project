from django.apps import AppConfig

class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'

    def ready(self):
        from django.contrib.auth.models import Group

        roles = ['Admin', 'Manager', 'Staff', 'Auditor']
        for role in roles:
            Group.objects.get_or_create(name=role)
