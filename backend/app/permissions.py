from enum import Enum
from typing import List, Set

class Role(str, Enum):
    ADMIN = "ADMIN"          # Administrador do SaaS (Acesso total, chaves API, Cron)
    OPERATOR = "OPERATOR"    # Gestor/Despachante (Cadastra clientes e dispara agendamentos)
    CLIENT = "CLIENT"        # Cliente Final (Acompanha status da sua própria cita)

class Permission(str, Enum):
    MANAGE_SETTINGS = "manage_settings"
    MANAGE_USERS = "manage_users"
    CREATE_CLIENT_PROFILE = "create_client_profile"
    TRIGGER_BOT_NOW = "trigger_bot_now"
    CONFIGURE_CRON_SCHEDULE = "configure_cron_schedule"
    VIEW_ALL_LOGS = "view_all_logs"
    DOWNLOAD_CONFIRMATION_PDF = "download_confirmation_pdf"

ROLE_PERMISSIONS: dict[Role, Set[Permission]] = {
    Role.ADMIN: {
        Permission.MANAGE_SETTINGS,
        Permission.MANAGE_USERS,
        Permission.CREATE_CLIENT_PROFILE,
        Permission.TRIGGER_BOT_NOW,
        Permission.CONFIGURE_CRON_SCHEDULE,
        Permission.VIEW_ALL_LOGS,
        Permission.DOWNLOAD_CONFIRMATION_PDF,
    },
    Role.OPERATOR: {
        Permission.CREATE_CLIENT_PROFILE,
        Permission.TRIGGER_BOT_NOW,
        Permission.CONFIGURE_CRON_SCHEDULE,
        Permission.DOWNLOAD_CONFIRMATION_PDF,
    },
    Role.CLIENT: {
        Permission.DOWNLOAD_CONFIRMATION_PDF,
    },
}

def has_permission(user_role: Role, required_permission: Permission) -> bool:
    role_perms = ROLE_PERMISSIONS.get(user_role, set())
    return required_permission in role_perms
