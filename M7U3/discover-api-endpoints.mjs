#!/usr/bin/env node

import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';

const API_BASE = 'https://api.plannerly.com/external/v1';

function parseEnvText(text) {
    const values = {};
    for (const rawLine of text.split(/\r?\n/)) {
        const line = rawLine.trim();
        if (!line || line.startsWith('#')) {
            continue;
        }
        const equalsIndex = line.indexOf('=');
        if (equalsIndex <= 0) {
            continue;
        }
        const key = line.slice(0, equalsIndex).trim();
        const value = line.slice(equalsIndex + 1).trim();
        values[key] = value;
    }
    return values;
}

async function loadEnvConfig(cwdPath) {
    const envPath = path.join(cwdPath, '.env');
    const envText = await readFile(envPath, 'utf8');
    const env = parseEnvText(envText);
    return {
        apiKey: env.PLANNERLY_API_KEY || process.env.PLANNERLY_API_KEY || '',
        projectSelector: env.PROJECT_TITLE_OR_ID || process.env.PROJECT_TITLE_OR_ID || '',
        envPath
    };
}

async function loadDocsEndpoints(cwdPath) {
    const docsPath = path.join(cwdPath, 'docs.md');
    const docsText = await readFile(docsPath, 'utf8');
    const endpointRegex = /^- `([A-Z]+)\s+([^`]+)`\s+-\s+(.+)$/gm;
    const endpoints = [];
    let match = endpointRegex.exec(docsText);
    while (match) {
        endpoints.push({
            method: match[1],
            templatePath: match[2].trim(),
            description: match[3].trim()
        });
        match = endpointRegex.exec(docsText);
    }
    return { docsPath, endpoints };
}

function normalizeListResponse(data) {
    if (Array.isArray(data)) {
        return data;
    }
    if (!data || typeof data !== 'object') {
        return [];
    }

    const listKeys = ['data', 'items', 'results', 'projects', 'workspaces', 'models', 'model_versions', 'milestones', 'task_statuses', 'scope_tasks', 'information_requirements', 'scope_rows', 'work_packages', 'users', 'project_teams', 'requirement_tags'];
    for (const key of listKeys) {
        if (Array.isArray(data[key])) {
            return data[key];
        }
    }

    for (const value of Object.values(data)) {
        if (Array.isArray(value)) {
            return value;
        }
    }

    return [];
}

function pluck(row, keys, fallback = '') {
    for (const key of keys) {
        if (row && row[key] !== undefined && row[key] !== null) {
            return row[key];
        }
    }
    return fallback;
}

function matchProject(projects, selector) {
    const needle = String(selector || '').trim().toLowerCase();
    if (!needle) {
        return null;
    }

    const byId = projects.find((project) => String(pluck(project, ['id', 'uuid'], '')).toLowerCase() === needle);
    if (byId) {
        return byId;
    }

    const byTitle = projects.find((project) => String(pluck(project, ['title', 'name', 'project_title'], '')).trim().toLowerCase() === needle);
    if (byTitle) {
        return byTitle;
    }

    return projects.find((project) => {
        const title = String(pluck(project, ['title', 'name', 'project_title'], '')).trim().toLowerCase();
        return title.includes(needle);
    }) || null;
}

async function apiRequest(apiKey, endpointPath, { method = 'GET', query = {}, body } = {}) {
    const url = new URL(`${API_BASE}${endpointPath}`);
    for (const [key, value] of Object.entries(query)) {
        if (value !== undefined && value !== null && String(value).length > 0) {
            url.searchParams.set(key, String(value));
        }
    }

    const response = await fetch(url, {
        method,
        headers: {
            Authorization: `Bearer ${apiKey}`,
            Accept: 'application/json',
            'Content-Type': 'application/json'
        },
        body: body === undefined ? undefined : JSON.stringify(body)
    });

    const text = await response.text();
    let json = null;
    try {
        json = text ? JSON.parse(text) : null;
    } catch {
        json = null;
    }

    return {
        ok: response.ok,
        status: response.status,
        url: url.toString(),
        json,
        text
    };
}

async function apiGetJson(apiKey, endpointPath, query = {}) {
    const result = await apiRequest(apiKey, endpointPath, { method: 'GET', query });
    if (!result.ok) {
        throw new Error(`GET ${endpointPath} failed (${result.status}): ${result.text}`);
    }
    return result.json;
}

function firstId(row) {
    return String(pluck(row, ['id', 'uuid'], '')).trim();
}

function firstTitle(row) {
    return String(pluck(row, ['title', 'name', 'project_title'], '')).trim();
}

async function discoverProject(apiKey, selector) {
    const projects = normalizeListResponse(await apiGetJson(apiKey, '/projects'));
    const project = matchProject(projects, selector);
    if (!project) {
        throw new Error(`Could not resolve PROJECT_TITLE_OR_ID from GET /projects: ${selector}`);
    }

    return {
        project,
        projectId: firstId(project),
        projectTitle: firstTitle(project) || firstId(project)
    };
}

async function discoverSeeds(apiKey, projectId) {
    const seeds = {};

    const collections = {
        workspaces: '/workspaces',
        models: `/projects/${projectId}/models`,
        milestoneGroups: `/projects/${projectId}/milestone-groups`,
        milestones: `/projects/${projectId}/milestones`,
        requirementTags: `/projects/${projectId}/requirement-tags`,
        informationRequirements: `/projects/${projectId}/information-requirements`,
        scopeRows: `/projects/${projectId}/scope-rows`,
        workPackages: `/projects/${projectId}/work-packages`,
        users: `/projects/${projectId}/users`,
        projectTeams: `/projects/${projectId}/project-teams`,
        taskStatuses: `/projects/${projectId}/task-statuses`,
        scopeTasks: `/projects/${projectId}/scope-tasks`
    };

    for (const [key, endpointPath] of Object.entries(collections)) {
        try {
            const rows = normalizeListResponse(await apiGetJson(apiKey, endpointPath));
            const firstRow = rows[0] || null;
            if (!firstRow) {
                continue;
            }

            seeds[key] = {
                id: firstId(firstRow),
                title: firstTitle(firstRow),
                row: firstRow
            };
        } catch (error) {
            seeds[key] = {
                error: error.message
            };
        }
    }

    if (seeds.models?.id) {
        try {
            const versions = normalizeListResponse(await apiGetJson(apiKey, `/projects/${projectId}/models/${seeds.models.id}/model_versions`));
            const firstVersion = versions[0] || null;
            if (firstVersion) {
                seeds.modelVersions = {
                    id: firstId(firstVersion),
                    title: firstTitle(firstVersion),
                    row: firstVersion
                };
            }
        } catch (error) {
            seeds.modelVersions = {
                error: error.message
            };
        }
    }

    return seeds;
}

function buildResolvedPath(templatePath, seeds, projectId) {
    const replacements = {
        ':project_id': projectId,
        ':model_id': seeds.models?.id || '',
        ':model_version_id': seeds.modelVersions?.id || '',
        ':information_requirement_id': seeds.informationRequirements?.id || '',
        ':id': ''
    };

    let resolvedPath = templatePath;
    for (const [placeholder, value] of Object.entries(replacements)) {
        if (!value) {
            continue;
        }
        resolvedPath = resolvedPath.replaceAll(placeholder, value);
    }

    const placeholderMap = [
        { test: /\/scope-tasks\/:id\/fields$/, value: seeds.scopeTasks?.id || '' },
        { test: /\/scope-tasks\/:id\/information-requirements$/, value: seeds.scopeTasks?.id || '' },
        { test: /\/scope-tasks\/:id\/model-status$/, value: seeds.scopeTasks?.id || '' },
        { test: /\/scope-tasks\/:id\/model-status\/:information_requirement_id\/elements$/, value: seeds.scopeTasks?.id || '' },
        { test: /\/scope-rows\/:id\/model_links$/, value: seeds.scopeRows?.id || '' },
        { test: /\/information-requirements\/:id\/requirement-tags$/, value: seeds.informationRequirements?.id || '' },
        { test: /\/project-teams\/:id\/users$/, value: seeds.projectTeams?.id || '' },
        { test: /\/users\/:id$/, value: seeds.users?.id || '' },
        { test: /\/work-packages\/:id$/, value: seeds.workPackages?.id || '' },
        { test: /\/requirement-tags\/:id$/, value: seeds.requirementTags?.id || '' },
        { test: /\/milestones\/:id$/, value: seeds.milestones?.id || '' },
        { test: /\/milestone-groups\/:id$/, value: seeds.milestoneGroups?.id || '' },
        { test: /\/task-statuses\/:id$/, value: seeds.taskStatuses?.id || '' },
        { test: /\/models\/:id$/, value: seeds.models?.id || '' }
    ];

    for (const item of placeholderMap) {
        if (item.test.test(resolvedPath) && item.value) {
            resolvedPath = resolvedPath.replace(/:id$/, item.value);
            break;
        }
    }

    return resolvedPath;
}

function getUrlFromPath(resolvedPath) {
    if (!resolvedPath) {
        return '';
    }
    return resolvedPath.startsWith('http') ? resolvedPath : `${API_BASE}${resolvedPath.startsWith('/') ? '' : '/'}${resolvedPath}`;
}

function collectRouteParams(templatePath) {
    const params = new Set();
    for (const match of templatePath.matchAll(/:([A-Za-z0-9_]+)/g)) {
        params.add(match[1]);
    }
    return [...params];
}

function normalizeApiPath(templatePath) {
    return String(templatePath || '').replace(/^\/external\/v1(?=\/)/, '') || '/';
}

function buildSavedPayload(output, endpointPayloads) {
    return {
        generatedAt: output.generatedAt,
        project: output.project,
        docsPath: output.docsPath,
        endpointCount: output.endpointCount,
        seeds: output.seeds,
        endpoints: output.endpoints,
        payloads: endpointPayloads
    };
}

async function main() {
    const cwdPath = process.cwd();
    const args = new Set(process.argv.slice(2));
    const dryRun = args.has('--dry-run');
    const jsonOnly = args.has('--json');

    const config = await loadEnvConfig(cwdPath);
    if (!config.apiKey) {
        throw new Error('Missing PLANNERLY_API_KEY in .env');
    }
    if (!config.projectSelector) {
        throw new Error('Missing PROJECT_TITLE_OR_ID in .env');
    }

    const { endpoints } = await loadDocsEndpoints(cwdPath);
    const project = await discoverProject(config.apiKey, config.projectSelector);
    const seeds = await discoverSeeds(config.apiKey, project.projectId);

    const discovery = [];
    const endpointPayloads = {};
    for (const endpoint of endpoints) {
        const apiTemplatePath = normalizeApiPath(endpoint.templatePath);
        const resolvedPath = buildResolvedPath(apiTemplatePath, seeds, project.projectId);
        const unresolvedParams = collectRouteParams(apiTemplatePath).filter((param) => {
            if (param === 'project_id') {
                return false;
            }
            if (param === 'model_id') {
                return !seeds.models?.id;
            }
            if (param === 'model_version_id') {
                return !seeds.modelVersions?.id;
            }
            if (param === 'information_requirement_id') {
                return !seeds.informationRequirements?.id;
            }
            if (param === 'id') {
                return /\/scope-tasks\/:id\/fields$/.test(endpoint.templatePath)
                    ? !seeds.scopeTasks?.id
                    : /\/scope-tasks\/:id\/information-requirements$/.test(endpoint.templatePath)
                        ? !seeds.scopeTasks?.id
                        : /\/scope-tasks\/:id\/model-status$/.test(endpoint.templatePath)
                            ? !seeds.scopeTasks?.id
                            : /\/scope-tasks\/:id\/model-status\/:information_requirement_id\/elements$/.test(endpoint.templatePath)
                                ? !seeds.scopeTasks?.id
                                : /\/scope-rows\/:id\/model_links$/.test(endpoint.templatePath)
                                    ? !seeds.scopeRows?.id
                                    : /\/information-requirements\/:id\/requirement-tags$/.test(endpoint.templatePath)
                                        ? !seeds.informationRequirements?.id
                                        : /\/project-teams\/:id\/users$/.test(endpoint.templatePath)
                                            ? !seeds.projectTeams?.id
                                            : /\/users\/:id$/.test(endpoint.templatePath)
                                                ? !seeds.users?.id
                                                : /\/work-packages\/:id$/.test(endpoint.templatePath)
                                                    ? !seeds.workPackages?.id
                                                    : /\/requirement-tags\/:id$/.test(endpoint.templatePath)
                                                        ? !seeds.requirementTags?.id
                                                        : /\/milestones\/:id$/.test(endpoint.templatePath)
                                                            ? !seeds.milestones?.id
                                                            : /\/milestone-groups\/:id$/.test(endpoint.templatePath)
                                                                ? !seeds.milestoneGroups?.id
                                                                : /\/task-statuses\/:id$/.test(endpoint.templatePath)
                                                                    ? !seeds.taskStatuses?.id
                                                                    : /\/models\/:id$/.test(endpoint.templatePath)
                                                                        ? !seeds.models?.id
                                                                        : false;
            }
            return false;
        });

        const record = {
            method: endpoint.method,
            templatePath: endpoint.templatePath,
            description: endpoint.description,
            resolvedPath,
            resolvedUrl: getUrlFromPath(resolvedPath),
            unresolvedParams,
            probeStatus: 'skipped'
        };

        if (!dryRun && endpoint.method === 'GET' && unresolvedParams.length === 0) {
            const result = await apiRequest(config.apiKey, resolvedPath, { method: 'GET' });
            record.probeStatus = result.ok ? 'ok' : 'error';
            record.status = result.status;
            if (result.ok) {
                const payload = result.json;
                endpointPayloads[`${endpoint.method} ${endpoint.templatePath}`] = {
                    resolvedPath,
                    resolvedUrl: getUrlFromPath(resolvedPath),
                    status: result.status,
                    payload
                };
                const rows = normalizeListResponse(payload);
                record.itemCount = rows.length;
                record.keys = payload && typeof payload === 'object' ? Object.keys(payload).slice(0, 8) : [];
            } else {
                record.error = result.text;
            }
        } else if (dryRun) {
            record.probeStatus = 'dry-run';
        } else if (unresolvedParams.length > 0) {
            record.probeStatus = 'unresolved';
        }

        discovery.push(record);
    }

    const output = {
        generatedAt: new Date().toISOString(),
        project: {
            selector: config.projectSelector,
            id: project.projectId,
            title: project.projectTitle
        },
        docsPath: path.join(cwdPath, 'docs.md'),
        endpointCount: discovery.length,
        seeds,
        endpoints: discovery
    };
    const savedPayload = buildSavedPayload(output, endpointPayloads);
    const savedFilePath = path.join(cwdPath, 'sam-project-data.json');
    await writeFile(savedFilePath, `${JSON.stringify(savedPayload, null, 2)}\n`, 'utf8');
    output.savedFilePath = savedFilePath;

    if (jsonOnly) {
        console.log(JSON.stringify(output, null, 2));
        return;
    }

    console.log(`Resolved project: ${output.project.title} (${output.project.id})`);
    console.log(`Discovered ${discovery.length} documented endpoints.`);
    console.log(`Saved retrieved data to ${savedFilePath}`);
    for (const endpoint of discovery) {
        const suffix = endpoint.probeStatus === 'ok'
            ? ` [${endpoint.status}]`
            : endpoint.probeStatus === 'dry-run'
                ? ' [dry-run]'
                : endpoint.probeStatus === 'unresolved'
                    ? ` [unresolved: ${endpoint.unresolvedParams.join(', ')}]`
                    : endpoint.probeStatus === 'error'
                        ? ` [${endpoint.status}]`
                        : '';
        console.log(`${endpoint.method} ${endpoint.resolvedPath}${suffix}`);
    }
}

main().catch((error) => {
    console.error(error.message || error);
    process.exit(1);
});