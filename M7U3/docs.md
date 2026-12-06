# Plannerly External API v1

Account-scoped, read-oriented API for projects, workspaces, scope data, models, milestones, requirements, teams, users, and work packages.

- Base: `/external/v1`
- Auth: API key
- Format: JSON

## Authentication

Every request must provide an external API key.

- Required header: `Authorization: Bearer <api_key>`

Example:

```bash
curl -H "Authorization: Bearer plly_live_xxx" \
  https://api.plannerly.com/external/v1/projects
```

## Base URL

All endpoint paths below are relative to:

```text
https://api.plannerly.com/external/v1
```

## Includes

The `include` query parameter expands related resources in the same response.

- Syntax: `?include=value_a,value_b`
- If an endpoint does not support include values, omit the parameter.
- Unsupported include values return `400 INVALID_INCLUDE`.
- Example: `/projects/:project_id/milestone-groups?include=milestones`
- Example: `/projects/:project_id/scope-tasks?include=information_requirements,fields,scope_row`

## Filters

Some collection endpoints support filtering with the `filter` query parameter.

- Syntax: `?filter[field_name]=value`
- Multiple values can be passed as a comma-separated list: `?filter[field_name]=value_a,value_b`
- Multiple filters are combined with `AND`
- Unsupported filter names return `400 INVALID_FILTER`

Examples:

```text
/projects/:project_id/scope-tasks?filter[task_status_id]=TASK_STATUS_ID&filter[milestone_id]=MILESTONE_ID
/projects/:project_id/information-requirements?filter[requirement_tag_id]=REQUIREMENT_TAG_ID
```

## Endpoints

### Projects

- `GET /external/v1/projects` - List projects

Returns every project in the account identified by the API key.

### Workspaces

- `GET /external/v1/workspaces` - List workspaces

Returns all workspaces in the account.

### Scope Tasks

- `GET /external/v1/projects/:project_id/scope-tasks` - List scope tasks
- `GET /external/v1/projects/:project_id/scope-tasks/:id` - Get scope task
- `GET /external/v1/projects/:project_id/scope-tasks/:id/fields` - Task fields
- `GET /external/v1/projects/:project_id/scope-tasks/:id/information-requirements` - Task information requirements
- `GET /external/v1/projects/:project_id/scope-tasks/:id/model-status` - Task model status
- `GET /external/v1/projects/:project_id/scope-tasks/:id/model-status/:information_requirement_id/elements` - Task model-status elements

Supported includes:

- `information_requirements`
- `fields`
- `scope_row`

Supported filters on list scope tasks:

- `project_team_id`
- `user_id`
- `scope_row_id`
- `milestone_id`
- `parent_id`
- `task_status_id`
- `requirement_tag_id`
- `work_package_id`

Required params for model status and model-status elements:

- `model_id`
- or `model_version_id`

### Task Statuses

- `GET /external/v1/projects/:project_id/task-statuses` - List task statuses
- `GET /external/v1/projects/:project_id/task-statuses/:id` - Get task status

### Milestone Groups

- `GET /external/v1/projects/:project_id/milestone-groups` - List milestone groups
- `GET /external/v1/projects/:project_id/milestone-groups/:id` - Get milestone group

Supported includes:

- `milestones`

### Milestones

- `GET /external/v1/projects/:project_id/milestones` - List milestones
- `GET /external/v1/projects/:project_id/milestones/:id` - Get milestone

Supported filters:

- `filter[milestone_group_id]`

### Requirement Tags

- `GET /external/v1/projects/:project_id/requirement-tags` - List requirement tags
- `GET /external/v1/projects/:project_id/requirement-tags/:id` - Get requirement tag

### Information Requirements

- `GET /external/v1/projects/:project_id/information-requirements` - List information requirements
- `GET /external/v1/projects/:project_id/information-requirements/:id` - Get information requirement
- `GET /external/v1/projects/:project_id/information-requirements/:id/requirement-tags` - Requirement tags for requirement

Supported includes:

- `requirement_tags`

Supported filters:

- `requirement_tag_id`

### Scope Rows

- `GET /external/v1/projects/:project_id/scope-rows` - List scope rows
- `GET /external/v1/projects/:project_id/scope-rows/:id` - Get scope row
- `GET /external/v1/projects/:project_id/scope-rows/:id/model_links` - Linked elements for scope row

Required params for model links:

- `model_id`
- or `model_version_id`

### Models

- `GET /external/v1/projects/:project_id/models` - List models
- `GET /external/v1/projects/:project_id/models/:id` - Get model
- `GET /external/v1/projects/:project_id/models/:model_id/model_versions` - List model versions
- `GET /external/v1/projects/:project_id/models/:model_id/model_versions/:id` - Get model version

### Work Packages

- `GET /external/v1/projects/:project_id/work-packages` - List work packages
- `GET /external/v1/projects/:project_id/work-packages/:id` - Get work package

### Users

- `GET /external/v1/projects/:project_id/users` - List project users
- `GET /external/v1/projects/:project_id/users/:id` - Get project user

### Project Teams

- `GET /external/v1/projects/:project_id/project-teams` - List project teams
- `GET /external/v1/projects/:project_id/project-teams/:id` - Get project team
- `GET /external/v1/projects/:project_id/project-teams/:id/users` - Users in project team

Supported includes:

- `users`

## Error Shape

External API errors return JSON with a consistent shape:

```json
{
  "error": {
    "code": "UNAUTHORIZED",
    "message": "invalid api key"
  }
}
```

- `401` invalid or missing key
- `403` key cannot access the requested project
- `404` requested resource not found

## Quick Start

Typical sequence: list projects, choose a project id, then query project-scoped resources.

```bash
# 1) list projects
curl -H "Authorization: Bearer plly_live_xxx" \
  https://api.plannerly.com/external/v1/projects

# 2) list milestone groups for one project
curl -H "Authorization: Bearer plly_live_xxx" \
  https://api.plannerly.com/external/v1/projects/PROJECT_ID/milestone-groups

# 3) list scope tasks for one project
curl -H "Authorization: Bearer plly_live_xxx" \
  https://api.plannerly.com/external/v1/projects/PROJECT_ID/scope-tasks
```

## Notes

The source page includes example responses for each endpoint. This document captures the route catalog and request semantics in a compact Markdown form.
