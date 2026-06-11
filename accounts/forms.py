from django.contrib.auth.forms import AuthenticationForm


class AdminLoginForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "Identifiants incorrects. Vérifiez le nom d'utilisateur et le mot de passe.",
        "inactive": "Ce compte administrateur est désactivé.",
    }
