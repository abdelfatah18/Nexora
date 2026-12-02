class OrganizationRole:
    OWNER = "owner"
    ADMIN = "admin"
    MANAGER = "manager"
    AGENT = "agent"
    VIEWER = "viewer"


ROLE_CHOICES = (
    (OrganizationRole.OWNER, "Owner"),
    (OrganizationRole.ADMIN, "Admin"),
    (OrganizationRole.MANAGER, "Manager"),
    (OrganizationRole.AGENT, "Agent"),
    (OrganizationRole.VIEWER, "Viewer"),
)

# Higher number = more privileges.
ROLE_RANK = {
    OrganizationRole.VIEWER: 10,
    OrganizationRole.AGENT: 20,
    OrganizationRole.MANAGER: 30,
    OrganizationRole.ADMIN: 40,
    OrganizationRole.OWNER: 50,
}
