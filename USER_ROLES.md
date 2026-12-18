# WorkPlus AI — User Roles and Permissions

**Version:** 1.0

## 1. Purpose

This document defines the roles, responsibilities, and access permissions within WorkPlus AI.

The system uses Role-Based Access Control (RBAC) to ensure users can access only the features and data they are authorized to use.

## 2. Organization Structure

Each organization has its own isolated workspace.

An organization can contain:
- Owners
- Admins
- Managers
- Team Leaders
- Employees
- Departments
- Projects
- Teams

Users may have different responsibilities depending on their assigned role and organizational membership.

## 3. Owner

**Description:** The primary owner of an organization.

Responsibilities:
- Manage organization settings.
- Manage administrators.
- View organization-wide analytics.
- Manage subscription and billing when implemented.
- Configure AI usage policies.
- Review security and audit logs.
- Control organization-level integrations.

Permissions:
- Full organization-level administrative access.
- Assign and revoke administrative roles.
- Configure organization settings.
- Access organization-wide reports and analytics.
- Manage user memberships.

Restrictions:
- Cannot access another organization's private data.
- Must follow audit and security requirements.

## 4. Admin

**Description:** Manages daily organizational configuration.

Responsibilities:
- Invite and manage users.
- Create and manage departments.
- Configure projects.
- Assign roles within authorized limits.
- Manage organization settings where permitted.

Permissions:
- Manage users and memberships.
- Manage departments and teams.
- View authorized organizational data.
- Manage project configuration.
- Review relevant audit records.

Restrictions:
- Cannot transfer organization ownership.
- Cannot override owner-only settings.
- Cannot access another organization's data.

## 5. Manager

**Description:** Manages projects, work planning, and team progress.

Responsibilities:
- Review daily reports.
- Analyze team and project progress.
- Review AI recommendations.
- Approve or reject recommendations.
- Approve recommendations individually or in bulk.
- Monitor blockers and pending tasks.
- Coordinate task planning.

Permissions:
- View reports for authorized teams and projects.
- Request manual AI analysis where authorized.
- Review recommendations.
- Approve or reject recommendations.
- Create and manage authorized tasks.
- View relevant team and project analytics.

Restrictions:
- Cannot access unauthorized departments or projects.
- Cannot change organization ownership or security settings.
- Cannot make employment decisions through AI.

## 6. Team Leader

**Description:** Coordinates day-to-day work within an assigned team.

Responsibilities:
- Monitor team task progress.
- Identify blockers.
- Review team reports where authorized.
- Help coordinate daily work.
- Escalate issues to managers.

Permissions:
- View assigned team information.
- View authorized task and project progress.
- Update tasks where permitted.
- Review team-level insights where permitted.
- Submit operational updates.

Restrictions:
- Cannot approve actions beyond assigned authority.
- Cannot access unrelated teams' private information.
- Cannot modify organization-wide settings.

## 7. Employee

**Description:** Performs assigned work and reports progress.

Responsibilities:
- Submit daily reports.
- Use structured reporting or AI chat.
- View assigned tasks.
- Update task status.
- Report blockers.
- Review relevant recommendations and feedback.

Permissions:
- View own profile.
- Submit and view own reports.
- View assigned tasks.
- Update permitted task fields.
- View relevant project information.
- Use AI reporting assistance.

Restrictions:
- Cannot view other employees' private reports unless explicitly authorized.
- Cannot approve manager-level recommendations.
- Cannot access administrative settings.
- Cannot access another organization's information.

## 8. Permission Matrix

| Feature | Owner | Admin | Manager | Team Leader | Employee |
|---|---|---|---|---|---|
| Organization settings | Full | Limited | No | No | No |
| User management | Full | Yes | No | No | No |
| Department management | Full | Yes | Limited | No | No |
| Project management | Full | Yes | Yes | Limited | No |
| View own reports | Yes | Yes | Yes | Yes | Yes |
| View team reports | Yes | Yes | Authorized | Authorized | No |
| Submit daily reports | Yes | Yes | Yes | Yes | Yes |
| Request AI analysis | Yes | Yes | Yes | Limited | No |
| Approve AI recommendations | Yes | Limited | Yes | Limited | No |
| View organization analytics | Yes | Limited | No | No | No |
| View assigned tasks | Yes | Yes | Yes | Yes | Yes |
| Update assigned tasks | Yes | Yes | Yes | Yes | Yes |
| Audit log access | Yes | Authorized | Limited | No | No |

**Note:** Exact permission scopes must be enforced by the backend. The frontend must never be treated as the security boundary.

## 9. Security Rules

1. Every user must belong to an authorized organization membership.
2. Every protected API endpoint must validate permissions.
3. Organization data must be isolated.
4. Role changes must be recorded in audit logs.
5. Bulk approval must require appropriate permissions.
6. Users must not gain access by modifying frontend requests.
7. Sensitive operations must be auditable.
8. Permissions should follow the principle of least privilege.

## 10. Future Role Extensions

Future versions may introduce:
- HR Manager
- Project Auditor
- External Client
- AI Agent
- Custom Organization Roles

These roles will be added only when supported by validated product requirements.

---

**End of User Roles and Permissions**