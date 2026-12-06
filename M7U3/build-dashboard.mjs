#!/usr/bin/env node

import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { JSDOM } from 'jsdom';

const API_BASE = 'https://api.plannerly.com/external/v1';
const DEFAULTS = {
    ASSEMBLY_CODE: 'C1010',
    ENTITY_TYPE: '',
    ELEMENT_CONTEXT: 'Interior Partition Walls',
    COMPANY_WEBSITE_URL: 'https://plannerly.com',
    FALLBACK_PRIMARY: '#0f172a',
    FALLBACK_ACCENT: '#1d4ed8'
};

function parseEnvText(text) {
    const values = {};
    for (const rawLine of text.split(/\r?\n/)) {
        const line = rawLine.trim();
        if (!line || line.startsWith('#')) {
            continue;
        }
        const idx = line.indexOf('=');
        if (idx <= 0) {
            continue;
        }
        values[line.slice(0, idx).trim()] = line.slice(idx + 1).trim();
    }
    return values;
}

function sanitizeValue(rawValue) {
    const trimmed = String(rawValue || '').trim();
    if (trimmed.startsWith('<') && trimmed.endsWith('>')) {
        return trimmed.slice(1, -1).trim();
    }
    return trimmed;
}

function parseInitPromptText(text) {
    const values = {};
    for (const rawLine of text.split(/\r?\n/)) {
        const line = rawLine.trim();
        if (!line || line.startsWith('#')) {
            continue;
        }
        const idx = line.indexOf(':');
        if (idx <= 0) {
            continue;
        }
        const key = line.slice(0, idx).trim();
        if (!/^[A-Z0-9_]+$/.test(key)) {
            continue;
        }
        const value = sanitizeValue(line.slice(idx + 1));
        values[key] = value;
    }
    return values;
}

async function loadInitPromptConfig(cwdPath) {
    try {
        const promptText = await readFile(path.join(cwdPath, 'init_prompt.md'), 'utf8');
        return parseInitPromptText(promptText);
    } catch {
        return {};
    }
}

async function loadConfig(cwdPath) {
    let env = {};
    try {
        const envText = await readFile(path.join(cwdPath, '.env'), 'utf8');
        env = parseEnvText(envText);
    } catch {
        env = {};
    }
    const promptConfig = await loadInitPromptConfig(cwdPath);

    return {
        PLANNERLY_API_KEY: promptConfig.PLANNERLY_API_KEY || env.PLANNERLY_API_KEY || process.env.PLANNERLY_API_KEY || '',
        PROJECT_TITLE_OR_ID: promptConfig.PROJECT_TITLE_OR_ID || promptConfig.PROJECT_ID || env.PROJECT_TITLE_OR_ID || process.env.PROJECT_TITLE_OR_ID || '',
        PROJECT_ID: promptConfig.PROJECT_ID || env.PROJECT_ID || process.env.PROJECT_ID || '',
        MODEL_ID: promptConfig.MODEL_ID || env.MODEL_ID || process.env.MODEL_ID || '',
        MODEL_VERSION_ID: promptConfig.MODEL_VERSION_ID || env.MODEL_VERSION_ID || process.env.MODEL_VERSION_ID || '',
        MILESTONE_ID: promptConfig.MILESTONE_ID || env.MILESTONE_ID || process.env.MILESTONE_ID || '',
        TASK_STATUS_ID_VERIFIED: promptConfig.TASK_STATUS_ID_VERIFIED || env.TASK_STATUS_ID_VERIFIED || process.env.TASK_STATUS_ID_VERIFIED || '',
        SCOPE_ROW_ID: promptConfig.SCOPE_ROW_ID || env.SCOPE_ROW_ID || process.env.SCOPE_ROW_ID || '',
        SCOPE_TASK_ID: promptConfig.SCOPE_TASK_ID || env.SCOPE_TASK_ID || process.env.SCOPE_TASK_ID || '',
        ASSEMBLY_CODE: promptConfig.ASSEMBLY_CODE || env.ASSEMBLY_CODE || DEFAULTS.ASSEMBLY_CODE,
        ENTITY_TYPE: promptConfig.ENTITY_TYPE || env.ENTITY_TYPE || process.env.ENTITY_TYPE || DEFAULTS.ENTITY_TYPE,
        ELEMENT_CONTEXT: promptConfig.ELEMENT_CONTEXT || env.ELEMENT_CONTEXT || DEFAULTS.ELEMENT_CONTEXT,
        COMPANY_WEBSITE_URL: sanitizeValue(promptConfig.COMPANY_WEBSITE_URL || env.COMPANY_WEBSITE_URL || DEFAULTS.COMPANY_WEBSITE_URL)
    };
}

async function loadSeedData(cwdPath) {
    try {
        const raw = await readFile(path.join(cwdPath, 'sam-project-data.json'), 'utf8');
        const parsed = JSON.parse(raw);
        if (!parsed || typeof parsed !== 'object') {
            return null;
        }
        return parsed;
    } catch {
        return null;
    }
}

async function safeReadBody(response) {
    try {
        return await response.text();
    } catch {
        return '<no body>';
    }
}

async function apiGet(apiKey, endpoint, query = {}) {
    const url = new URL(`${API_BASE}${endpoint}`);
    for (const [key, value] of Object.entries(query)) {
        if (value !== undefined && value !== null && String(value).length > 0) {
            url.searchParams.set(key, String(value));
        }
    }

    const response = await fetch(url, {
        headers: {
            Authorization: `Bearer ${apiKey}`,
            Accept: 'application/json'
        }
    });

    if (!response.ok) {
        throw new Error(`GET ${endpoint} failed (${response.status}): ${await safeReadBody(response)}`);
    }

    return response.json();
}

async function apiPost(apiKey, endpoint, body) {
    const response = await fetch(`${API_BASE}${endpoint}`, {
        method: 'POST',
        headers: {
            Authorization: `Bearer ${apiKey}`,
            Accept: 'application/json',
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(body)
    });

    if (!response.ok) {
        throw new Error(`POST ${endpoint} failed (${response.status}): ${await safeReadBody(response)}`);
    }

    return response.json();
}

async function getModelVersions(apiKey, projectId, modelId) {
    const candidates = [
        `/projects/${projectId}/models/${modelId}/model_versions`,
        `/models/${modelId}/model_versions`,
        `/projects/${projectId}/models/${modelId}/versions`
    ];

    const errors = [];
    for (const endpoint of candidates) {
        try {
            const response = await apiGet(apiKey, endpoint);
            const versions = normalizeList(response);
            if (versions.length > 0) {
                return versions;
            }
        } catch (error) {
            errors.push(`${endpoint}: ${error.message}`);
        }
    }

    throw new Error(`Could not resolve model versions for model ${modelId}. Tried: ${errors.join(' | ')}`);
}

function normalizeList(data) {
    if (Array.isArray(data)) {
        return data;
    }
    if (!data || typeof data !== 'object') {
        return [];
    }

    const preferred = [
        'items',
        'data',
        'results',
        'projects',
        'models',
        'model_versions',
        'milestones',
        'task_statuses',
        'scope_tasks',
        'information_requirements'
    ];

    for (const key of preferred) {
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

function pluck(obj, keys, fallback = '') {
    for (const key of keys) {
        if (obj && obj[key] !== undefined && obj[key] !== null) {
            return obj[key];
        }
    }
    return fallback;
}

function toIsoDate(rawValue) {
    const value = String(rawValue || '').slice(0, 10);
    return /^\d{4}-\d{2}-\d{2}$/.test(value) ? value : '';
}

function matchProject(projects, selector) {
    const needle = String(selector || '').trim().toLowerCase();
    if (!needle) {
        return null;
    }

    const byId = projects.find((item) => {
        const id = String(pluck(item, ['id', 'uuid'], '')).toLowerCase();
        return id === needle;
    });
    if (byId) {
        return byId;
    }

    return projects.find((item) => {
        const title = String(pluck(item, ['title', 'name', 'project_title'], '')).trim().toLowerCase();
        return title === needle;
    }) || null;
}

function pickRequirementTitle(requirements, candidates, strict = true) {
    for (const candidate of candidates) {
        const exact = requirements.find((entry) => entry.title === candidate);
        if (exact) {
            return exact.title;
        }
    }

    for (const candidate of candidates) {
        const lowered = candidate.toLowerCase();
        const near = requirements.find((entry) => entry.title.toLowerCase() === lowered);
        if (near) {
            return near.title;
        }
    }

    for (const candidate of candidates) {
        const lowered = candidate.toLowerCase();
        const tokens = lowered.split(/\s+/).filter(Boolean);
        const fuzzy = requirements.find((entry) => {
            const title = entry.title.toLowerCase();
            return tokens.every((token) => title.includes(token));
        });
        if (fuzzy) {
            return fuzzy.title;
        }
    }

    if (strict) {
        throw new Error(`Missing required information requirement title for: ${candidates.join(', ')}`);
    }

    return '';
}

function readPropertyValue(element, title) {
    if (!element || !title) {
        return '';
    }

    const buckets = [
        element.properties,
        element.property_values,
        element.requested_properties,
        element.values,
        element.requirements,
        element
    ];

    for (const bucket of buckets) {
        if (!bucket || typeof bucket !== 'object') {
            continue;
        }

        if (Array.isArray(bucket)) {
            for (const row of bucket) {
                const rowTitle = String(pluck(row, ['title', 'name', 'requirement_title', 'property'], '')).trim();
                if (rowTitle === title) {
                    return String(pluck(row, ['value', 'display_value', 'result', 'text'], '')).trim();
                }
            }
            continue;
        }

        if (bucket[title] !== undefined && bucket[title] !== null) {
            const direct = bucket[title];
            if (direct && typeof direct === 'object') {
                return String(pluck(direct, ['value', 'display_value', 'result', 'text'], '')).trim();
            }
            return String(direct).trim();
        }

        for (const [key, value] of Object.entries(bucket)) {
            if (key.toLowerCase() === title.toLowerCase()) {
                if (value && typeof value === 'object') {
                    return String(pluck(value, ['value', 'display_value', 'result', 'text'], '')).trim();
                }
                return String(value ?? '').trim();
            }
        }
    }

    return '';
}

function parseNumericWithUnit(rawValue) {
    if (!rawValue || typeof rawValue !== 'string') {
        return { value: 0, unit: '', parseError: true };
    }
    const normalized = rawValue.replace(/,/g, '').trim();
    const match = normalized.match(/^([-+]?\d*\.?\d+)\s*(.*)$/);
    if (!match) {
        return { value: 0, unit: '', parseError: true };
    }

    return {
        value: Number.parseFloat(match[1]),
        unit: (match[2] || '').trim(),
        parseError: false
    };
}

function collectEntityTypeCandidates(row) {
    return [
        pluck(row, ['entity_type', 'entityType', 'ifc_entity', 'ifcEntity', 'ifc_type', 'ifcType'], ''),
        pluck(row?.element || {}, ['entity_type', 'entityType', 'ifc_entity', 'ifcEntity', 'ifc_type', 'ifcType'], ''),
        readPropertyValue(row, 'Entity Type'),
        readPropertyValue(row, 'IFC Entity'),
        readPropertyValue(row, 'IFC Type'),
        readPropertyValue(row, 'ifcWall')
    ]
        .map((value) => String(value || '').trim().toLowerCase())
        .filter(Boolean);
}

function matchesEntityType(row, expectedEntityType) {
    const target = String(expectedEntityType || '').trim().toLowerCase();
    if (!target) {
        return true;
    }

    const candidates = collectEntityTypeCandidates(row);

    return candidates.some((value) => value === target || value.includes(target));
}

function findRows(page) {
    if (!page || typeof page !== 'object') {
        return [];
    }
    if (Array.isArray(page)) {
        return page;
    }

    const keys = ['items', 'elements', 'rows', 'results', 'data'];
    for (const key of keys) {
        if (Array.isArray(page[key])) {
            return page[key];
        }
        if (page[key] && typeof page[key] === 'object') {
            const nested = findRows(page[key]);
            if (nested.length > 0) {
                return nested;
            }
        }
    }

    for (const value of Object.values(page)) {
        if (Array.isArray(value) && value.length > 0 && typeof value[0] === 'object') {
            return value;
        }
    }

    return [];
}

function flattenModelValueRows(rows) {
    const flattened = [];
    for (const row of rows) {
        if (row && Array.isArray(row.elements) && row.elements.length > 0) {
            for (const element of row.elements) {
                flattened.push({
                    ...element,
                    task: row.task || null,
                    scope_row: row.scope_row || null,
                    model: row.model || null,
                    model_version: row.model_version || null
                });
            }
            continue;
        }
        flattened.push(row);
    }
    return flattened;
}

function hexToRgb(hexValue) {
    const cleaned = hexValue.replace('#', '').trim();
    if (![3, 6].includes(cleaned.length) || !/^[0-9a-fA-F]+$/.test(cleaned)) {
        return null;
    }
    const full = cleaned.length === 3 ? cleaned.split('').map((c) => `${c}${c}`).join('') : cleaned;
    return {
        r: Number.parseInt(full.slice(0, 2), 16),
        g: Number.parseInt(full.slice(2, 4), 16),
        b: Number.parseInt(full.slice(4, 6), 16)
    };
}

function rgbToHex(rgb) {
    const clamp = (n) => Math.max(0, Math.min(255, Math.round(n)));
    const hex = (n) => clamp(n).toString(16).padStart(2, '0');
    return `#${hex(rgb.r)}${hex(rgb.g)}${hex(rgb.b)}`;
}

function darken(hexValue, factor) {
    const rgb = hexToRgb(hexValue);
    if (!rgb) {
        return hexValue;
    }
    return rgbToHex({
        r: rgb.r * (1 - factor),
        g: rgb.g * (1 - factor),
        b: rgb.b * (1 - factor)
    });
}

function lighten(hexValue, factor) {
    const rgb = hexToRgb(hexValue);
    if (!rgb) {
        return hexValue;
    }
    return rgbToHex({
        r: rgb.r + (255 - rgb.r) * factor,
        g: rgb.g + (255 - rgb.g) * factor,
        b: rgb.b + (255 - rgb.b) * factor
    });
}

function rgbToHsv(rgb) {
    const r = rgb.r / 255;
    const g = rgb.g / 255;
    const b = rgb.b / 255;
    const max = Math.max(r, g, b);
    const min = Math.min(r, g, b);
    const delta = max - min;
    const saturation = max === 0 ? 0 : delta / max;
    return { s: saturation, v: max };
}

function extractColors(text) {
    const out = [];
    const hexMatches = text.match(/#[0-9a-fA-F]{3,8}\b/g) || [];
    for (const hit of hexMatches) {
        const reduced = hit.length >= 7 ? hit.slice(0, 7).toLowerCase() : hit.toLowerCase();
        if (/^#[0-9a-f]{6}$/.test(reduced)) {
            out.push(reduced);
        }
    }

    const rgbRegex = /rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)/g;
    let match = rgbRegex.exec(text);
    while (match) {
        out.push(rgbToHex({
            r: Number.parseInt(match[1], 10),
            g: Number.parseInt(match[2], 10),
            b: Number.parseInt(match[3], 10)
        }).toLowerCase());
        match = rgbRegex.exec(text);
    }

    return out;
}

function resolveUrl(baseUrl, value) {
    try {
        return new URL(value, baseUrl).toString();
    } catch {
        return '';
    }
}

async function fetchBranding(companyUrl) {
    const fallback = {
        logoDataUri: '',
        logoSourceUrl: '',
        primaryColor: DEFAULTS.FALLBACK_PRIMARY,
        accentColor: DEFAULTS.FALLBACK_ACCENT,
        primaryHover: darken(DEFAULTS.FALLBACK_PRIMARY, 0.15),
        primarySoft: lighten(DEFAULTS.FALLBACK_PRIMARY, 0.7),
        usedFallbackColors: true,
        notes: []
    };

    let html = '';
    try {
        const response = await fetch(companyUrl);
        if (!response.ok) {
            fallback.notes.push(`Branding page fetch failed (${response.status}).`);
            return fallback;
        }
        html = await response.text();
    } catch (error) {
        fallback.notes.push(`Branding page fetch failed: ${error.message}`);
        return fallback;
    }

    const dom = new JSDOM(html);
    const doc = dom.window.document;

    const logoCandidates = [
        doc.querySelector('meta[property="og:image"],meta[name="og:image"]')?.getAttribute('content') || '',
        doc.querySelector('link[rel="apple-touch-icon"]')?.getAttribute('href') || '',
        doc.querySelector('link[rel="icon"],link[rel="shortcut icon"]')?.getAttribute('href') || '',
        doc.querySelector('header img, body img')?.getAttribute('src') || ''
    ].map((item) => resolveUrl(companyUrl, item)).filter(Boolean);

    const logoSourceUrl = logoCandidates[0] || '';
    let logoDataUri = '';
    if (logoSourceUrl) {
        try {
            const response = await fetch(logoSourceUrl);
            if (response.ok) {
                const mimeType = response.headers.get('content-type') || 'image/png';
                const bytes = Buffer.from(await response.arrayBuffer());
                logoDataUri = `data:${mimeType};base64,${bytes.toString('base64')}`;
            }
        } catch {
            fallback.notes.push('Logo fetch failed; no embedded logo data URI.');
        }
    }

    let cssBlob = html;
    const sheetUrls = [...doc.querySelectorAll('link[rel="stylesheet"]')]
        .map((node) => resolveUrl(companyUrl, node.getAttribute('href') || ''))
        .filter(Boolean)
        .slice(0, 6);

    for (const styleUrl of sheetUrls) {
        try {
            const response = await fetch(styleUrl);
            if (response.ok) {
                cssBlob += `\n${await response.text()}`;
            }
        } catch {
            fallback.notes.push(`Stylesheet fetch failed: ${styleUrl}`);
        }
    }

    let byVariable = '';
    const cssVarRegex = /--([a-zA-Z0-9-_]*(primary|brand|accent)[a-zA-Z0-9-_]*)\s*:\s*([^;]+);/g;
    let varMatch = cssVarRegex.exec(cssBlob);
    while (varMatch) {
        const color = extractColors(varMatch[3])[0] || '';
        if (color) {
            byVariable = color;
            break;
        }
        varMatch = cssVarRegex.exec(cssBlob);
    }

    const allColors = extractColors(cssBlob);
    const counts = new Map();
    for (const color of allColors) {
        counts.set(color, (counts.get(color) || 0) + 1);
    }

    let byFrequency = '';
    for (const [color] of [...counts.entries()].sort((a, b) => b[1] - a[1])) {
        if (color === '#000000' || color === '#ffffff') {
            continue;
        }
        const hsv = rgbToHsv(hexToRgb(color) || { r: 0, g: 0, b: 0 });
        if (hsv.s >= 0.05) {
            byFrequency = color;
            break;
        }
    }

    const primaryColor = byVariable || byFrequency || DEFAULTS.FALLBACK_PRIMARY;
    const usedFallbackColors = !byVariable && !byFrequency;

    return {
        logoDataUri,
        logoSourceUrl,
        primaryColor,
        accentColor: byFrequency || DEFAULTS.FALLBACK_ACCENT,
        primaryHover: darken(primaryColor, 0.15),
        primarySoft: lighten(primaryColor, 0.7),
        usedFallbackColors,
        notes: fallback.notes
    };
}

function monthsBetweenInclusive(startDate, endDate) {
    if (!startDate || !endDate) {
        return 0;
    }
    const start = new Date(`${startDate}T00:00:00Z`);
    const end = new Date(`${endDate}T00:00:00Z`);
    if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime()) || end < start) {
        return 0;
    }
    const years = end.getUTCFullYear() - start.getUTCFullYear();
    const months = end.getUTCMonth() - start.getUTCMonth();
    return Math.max(1, years * 12 + months + 1);
}

function buildMonthLabels(startDate, periodCount) {
    const labels = [];
    const start = new Date(`${startDate}T00:00:00Z`);
    if (Number.isNaN(start.getTime())) {
        return labels;
    }
    for (let index = 0; index < periodCount; index += 1) {
        const date = new Date(Date.UTC(start.getUTCFullYear(), start.getUTCMonth() + index, 1));
        labels.push(date.toLocaleString('en-US', { month: 'short', year: 'numeric', timeZone: 'UTC' }));
    }
    return labels;
}

function escapeHtml(value) {
    return String(value)
        .replaceAll('&', '&amp;')
        .replaceAll('<', '&lt;')
        .replaceAll('>', '&gt;')
        .replaceAll('"', '&quot;')
        .replaceAll("'", '&#39;');
}

async function buildPlannerlySnapshot(config) {
    if (!config.PLANNERLY_API_KEY) {
        throw new Error('Missing PLANNERLY_API_KEY in .env');
    }
    if (!config.PROJECT_TITLE_OR_ID) {
        throw new Error('Missing PROJECT_TITLE_OR_ID in .env');
    }

    const seedData = await loadSeedData(process.cwd());
    const seededProjectId = String(pluck(seedData?.project || {}, ['id'], '')).trim();
    const configuredProjectId = String(config.PROJECT_ID || '').trim();

    const projects = normalizeList(await apiGet(config.PLANNERLY_API_KEY, '/projects'));
    let project = null;
    if (configuredProjectId) {
        project = projects.find((item) => String(pluck(item, ['id', 'uuid'], '')) === configuredProjectId) || null;
    }
    if (!project) {
        project = matchProject(projects, config.PROJECT_TITLE_OR_ID);
    }
    if (!project && seededProjectId) {
        project = projects.find((item) => String(pluck(item, ['id', 'uuid'], '')) === seededProjectId) || null;
    }
    if (!project) {
        throw new Error('Could not resolve PROJECT_TITLE_OR_ID via GET /projects.');
    }

    const projectId = String(pluck(project, ['id', 'uuid']));
    const projectTitle = String(pluck(project, ['title', 'name', 'project_title'], projectId));

    const seededModelId = String(pluck(seedData?.seeds?.models || {}, ['id'], '')).trim();
    const seededVersionId = String(pluck(seedData?.seeds?.modelVersions || {}, ['id'], '')).trim();
    const configuredModelId = String(config.MODEL_ID || '').trim();
    const configuredVersionId = String(config.MODEL_VERSION_ID || '').trim();

    const models = normalizeList(await apiGet(config.PLANNERLY_API_KEY, `/projects/${projectId}/models`));
    if (models.length === 0) {
        throw new Error('No models found for the selected project.');
    }

    let selectedModel = null;
    let selectedVersion = null;
    for (const model of models) {
        const modelId = String(pluck(model, ['id', 'uuid']));
        if (!modelId) {
            continue;
        }
        if (configuredModelId && modelId !== configuredModelId) {
            continue;
        }
        if (!configuredModelId && seededModelId && modelId !== seededModelId) {
            continue;
        }
        const versions = await getModelVersions(config.PLANNERLY_API_KEY, projectId, modelId);
        const indexed = versions.find((item) => {
            const versionId = String(pluck(item, ['id', 'uuid']));
            const isIndexed = Boolean(pluck(item, ['model_indexed', 'indexed', 'is_indexed'], false));
            if (configuredVersionId) {
                return versionId === configuredVersionId && isIndexed;
            }
            if (!configuredVersionId && seededVersionId) {
                return versionId === seededVersionId && isIndexed;
            }
            return isIndexed;
        });
        if (indexed) {
            selectedModel = model;
            selectedVersion = indexed;
            break;
        }
    }

    if (!selectedModel || !selectedVersion) {
        for (const model of models) {
            const modelId = String(pluck(model, ['id', 'uuid']));
            if (!modelId) {
                continue;
            }
            const versions = await getModelVersions(config.PLANNERLY_API_KEY, projectId, modelId);
            const indexed = versions.find((item) => Boolean(pluck(item, ['model_indexed', 'indexed', 'is_indexed'], false)));
            if (indexed) {
                selectedModel = model;
                selectedVersion = indexed;
                break;
            }
        }
    }

    if (!selectedModel || !selectedVersion) {
        throw new Error('No indexed model version found (model_indexed=true).');
    }

    const modelId = String(pluck(selectedModel, ['id', 'uuid']));
    const modelTitle = String(pluck(selectedModel, ['title', 'name'], modelId));
    const modelVersionId = String(pluck(selectedVersion, ['id', 'uuid']));
    const modelVersionTitle = String(pluck(selectedVersion, ['title', 'name', 'version_name'], modelVersionId));

    const milestones = normalizeList(await apiGet(config.PLANNERLY_API_KEY, `/projects/${projectId}/milestones`));
    const taskStatuses = normalizeList(await apiGet(config.PLANNERLY_API_KEY, `/projects/${projectId}/task-statuses`));
    const scopeRows = normalizeList(await apiGet(config.PLANNERLY_API_KEY, `/projects/${projectId}/scope-rows`));

    const seededMilestoneId = String(pluck(seedData?.seeds?.milestones || {}, ['id'], '')).trim();
    const configuredMilestoneId = String(config.MILESTONE_ID || '').trim();
    const milestone = milestones.find((item) => String(pluck(item, ['id', 'uuid'], '')) === configuredMilestoneId)
        || milestones.find((item) => String(pluck(item, ['id', 'uuid'], '')) === seededMilestoneId)
        || milestones.find((item) => toIsoDate(pluck(item, ['start_date'])) && toIsoDate(pluck(item, ['end_date'])))
        || milestones[0]
        || null;

    const seededVerifiedStatusId = String(pluck(seedData?.seeds?.taskStatuses || {}, ['id'], '')).trim();
    const configuredVerifiedStatusId = String(config.TASK_STATUS_ID_VERIFIED || '').trim();
    const taskStatus = taskStatuses.find((item) => String(pluck(item, ['id', 'uuid'], '')) === configuredVerifiedStatusId)
        || taskStatuses.find((item) => String(pluck(item, ['id', 'uuid'], '')) === seededVerifiedStatusId)
        || taskStatuses.find((item) => String(pluck(item, ['title', 'name'], '')).toLowerCase() === 'verified')
        || taskStatuses[0]
        || null;

    const milestoneId = milestone ? String(pluck(milestone, ['id', 'uuid'])) : '';
    const milestoneTitle = milestone ? String(pluck(milestone, ['title', 'name'], milestoneId)) : '';
    const milestoneStartDate = milestone ? toIsoDate(pluck(milestone, ['start_date'])) : '';
    const milestoneEndDate = milestone ? toIsoDate(pluck(milestone, ['end_date'])) : '';

    const taskStatusId = taskStatus ? String(pluck(taskStatus, ['id', 'uuid'])) : '';
    const taskStatusTitle = taskStatus ? String(pluck(taskStatus, ['title', 'name'], taskStatusId)) : '';

    const seededScopeRowId = String(pluck(seedData?.seeds?.scopeRows || {}, ['id'], '')).trim();
    const configuredScopeRowId = String(config.SCOPE_ROW_ID || '').trim();
    const targetCode = String(config.ASSEMBLY_CODE || '').trim().toLowerCase();
    const targetEntity = String(config.ENTITY_TYPE || '').trim().toLowerCase();
    const matchedScopeRow = scopeRows.find((row) => {
        const rowId = String(pluck(row, ['id', 'uuid'], ''));
        const code = String(pluck(row, ['full_code', 'code'], '')).trim().toLowerCase();
        const entityType = String(pluck(row, ['entity_type'], '')).trim().toLowerCase();
        const codeMatch = !targetCode || code === targetCode;
        const entityMatch = !targetEntity || entityType === targetEntity;
        if (configuredScopeRowId && rowId === configuredScopeRowId) {
            return true;
        }
        if (!configuredScopeRowId && seededScopeRowId && rowId === seededScopeRowId) {
            return true;
        }
        return codeMatch && entityMatch;
    }) || null;

    const scopeRowIds = matchedScopeRow ? [String(pluck(matchedScopeRow, ['id', 'uuid']))] : [];
    const scopeRowCode = matchedScopeRow ? String(pluck(matchedScopeRow, ['full_code', 'code'], '')) : '';
    const scopeRowEntityType = matchedScopeRow ? String(pluck(matchedScopeRow, ['entity_type'], '')) : '';
    const scopeRowTitle = matchedScopeRow ? String(pluck(matchedScopeRow, ['title'], '')) : '';

    const scopeTaskQuery = {
        include: 'scope_row'
    };
    if (milestoneId) {
        scopeTaskQuery['filter[milestone_id]'] = milestoneId;
    }
    if (scopeRowIds.length > 0) {
        scopeTaskQuery['filter[scope_row_id]'] = scopeRowIds.join(',');
    }

    let scopeTasks = normalizeList(await apiGet(config.PLANNERLY_API_KEY, `/projects/${projectId}/scope-tasks`, scopeTaskQuery));
    if (scopeTasks.length === 0 && taskStatusId) {
        scopeTaskQuery['filter[task_status_id]'] = taskStatusId;
        scopeTasks = normalizeList(await apiGet(config.PLANNERLY_API_KEY, `/projects/${projectId}/scope-tasks`, scopeTaskQuery));
    }

    let scopeTaskIds = scopeTasks.map((item) => String(pluck(item, ['id', 'uuid']))).filter(Boolean);
    if (config.SCOPE_TASK_ID) {
        scopeTaskIds = [String(config.SCOPE_TASK_ID).trim()];
    }
    const scopeTaskTitle = scopeTasks[0] ? String(pluck(scopeTasks[0], ['title', 'name'], '')) : '';

    const requirementsRaw = normalizeList(await apiGet(config.PLANNERLY_API_KEY, `/projects/${projectId}/information-requirements`));
    const requirements = requirementsRaw.map((item) => ({
        id: String(pluck(item, ['id', 'uuid'])),
        title: String(pluck(item, ['title', 'name'], '')).trim()
    })).filter((entry) => entry.title.length > 0);

    const reqTypeName = pickRequirementTitle(requirements, ['Type Name', 'Type', 'TypeName']);
    const reqFireRating = pickRequirementTitle(requirements, ['Fire Rating', 'FireRating']);
    const reqAcousticRating = pickRequirementTitle(requirements, ['Acoustic Rating', 'AcousticRating']);
    const reqArea = pickRequirementTitle(requirements, ['Area', 'Element Area']);
    const reqVolume = pickRequirementTitle(requirements, ['Volume', 'Element Volume']);
    const reqAssemblyCode = pickRequirementTitle(requirements, ['Assembly code', 'Assembly Code', 'Assembly'], false);

    const possibleAssemblyTitles = [
        reqAssemblyCode,
        ...requirements
            .map((item) => item.title)
            .filter((title) => {
                const lowered = title.toLowerCase();
                return lowered.includes('assembly') || lowered.includes('code');
            }),
        'Assembly Code'
    ].filter((title, index, arr) => title && arr.indexOf(title) === index);

    const requestedProperties = [reqTypeName, reqFireRating, reqAcousticRating, reqArea, reqVolume].filter(Boolean);

    const scopeStrategies = [];
    if (scopeTaskIds.length > 0 && milestoneId && taskStatusId) {
        scopeStrategies.push({
            key: 'scope_task_ids + milestone/task_status',
            apply: (body) => {
                body.scope_task_ids = scopeTaskIds;
                body.milestone_id = milestoneId;
                body.task_status_id = taskStatusId;
            }
        });
    }
    if (scopeTaskIds.length > 0) {
        scopeStrategies.push({
            key: 'scope_task_ids only',
            apply: (body) => {
                body.scope_task_ids = scopeTaskIds;
            }
        });
    }
    if (milestoneId && taskStatusId) {
        scopeStrategies.push({
            key: 'milestone/task_status only',
            apply: (body) => {
                body.milestone_id = milestoneId;
                body.task_status_id = taskStatusId;
            }
        });
    }
    if (scopeRowIds.length > 0 && scopeTaskIds.length > 0) {
        scopeStrategies.push({
            key: 'scope_row_ids + scope_task_ids',
            apply: (body) => {
                body.scope_row_ids = scopeRowIds;
                body.scope_task_ids = scopeTaskIds;
            }
        });
    }
    if (scopeRowIds.length > 0) {
        scopeStrategies.push({
            key: 'scope_row_ids only',
            apply: (body) => {
                body.scope_row_ids = scopeRowIds;
            }
        });
    }

    if (scopeStrategies.length === 0) {
        throw new Error('No valid scope filters discovered. API requires at least one scope filter.');
    }

    const propertyFilterStrategies = possibleAssemblyTitles.length > 0
        ? possibleAssemblyTitles.map((title) => ({ use: true, title }))
        : [{ use: false, title: '' }];
    const queryProfiles = [
        {
            key: 'strict_verified_with_assembly',
            elementStatus: 'correct',
            matchMode: 'all_requirements_correct',
            usePropertyFilter: true
        },
        {
            key: 'strict_verified_without_assembly',
            elementStatus: 'correct',
            matchMode: 'all_requirements_correct',
            usePropertyFilter: false
        },
        {
            key: 'relaxed_status_with_assembly',
            elementStatus: '',
            matchMode: '',
            usePropertyFilter: true
        },
        {
            key: 'relaxed_status_without_assembly',
            elementStatus: '',
            matchMode: '',
            usePropertyFilter: false
        }
    ];

    let selectedAssemblyTitle = possibleAssemblyTitles[0] || '';
    let selectedScopeStrategy = scopeStrategies[0].key;
    let selectedQueryProfile = queryProfiles[0];
    let pages = [];
    let rows = [];

    for (const queryProfile of queryProfiles) {
        const candidateFilters = queryProfile.usePropertyFilter ? propertyFilterStrategies : [{ use: false, title: '' }];
        for (const propertyFilter of candidateFilters) {
            for (const strategy of scopeStrategies) {
                const trialPages = [];
                const trialRows = [];
                let hasMore = true;
                let cursor = null;

                while (hasMore) {
                    const body = {
                        model_version_id: modelVersionId,
                        requested_properties: requestedProperties,
                        pagination: {
                            limit: 200,
                            cursor
                        }
                    };

                    if (queryProfile.elementStatus) {
                        body.element_status = queryProfile.elementStatus;
                    }
                    if (queryProfile.matchMode) {
                        body.match_mode = queryProfile.matchMode;
                    }

                    if (propertyFilter.use) {
                        body.property_filters = {
                            [propertyFilter.title]: {
                                operator: 'equals',
                                value: config.ASSEMBLY_CODE
                            }
                        };
                    }

                    strategy.apply(body);

                    const page = await apiPost(config.PLANNERLY_API_KEY, `/projects/${projectId}/model-values/query`, body);
                    trialPages.push(page);
                    trialRows.push(...flattenModelValueRows(findRows(page)));

                    const paging = pluck(page, ['pagination'], {});
                    hasMore = Boolean(pluck(paging, ['has_more'], false));
                    cursor = pluck(paging, ['cursor', 'next_cursor'], null);
                }

                if (trialRows.length > 0) {
                    selectedAssemblyTitle = propertyFilter.title;
                    selectedScopeStrategy = strategy.key;
                    selectedQueryProfile = queryProfile;
                    pages = trialPages;
                    rows = trialRows;
                    break;
                }

                if (pages.length === 0) {
                    pages = trialPages;
                }
            }
            if (rows.length > 0) {
                break;
            }
        }
        if (rows.length > 0) {
            break;
        }
    }

    const rowsBeforeEntityFilter = rows.length;
    let entityFilterApplied = false;
    if (config.ENTITY_TYPE) {
        const rowsWithEntityHints = rows.filter((row) => collectEntityTypeCandidates(row).length > 0);
        if (rowsWithEntityHints.length > 0) {
            rows = rows.filter((row) => matchesEntityType(row, config.ENTITY_TYPE));
            entityFilterApplied = true;
        }
    }

    const groups = new Map();
    const parseErrors = [];
    let allCorrect = true;
    let allAssemblyMatch = true;

    for (const row of rows) {
        const typeName = readPropertyValue(row, reqTypeName) || 'Unspecified Type';
        const fireRating = readPropertyValue(row, reqFireRating) || 'Unspecified Fire';
        const acousticRating = readPropertyValue(row, reqAcousticRating) || 'Unspecified Acoustic';

        const areaText = readPropertyValue(row, reqArea);
        const volumeText = readPropertyValue(row, reqVolume);
        const assemblyText = selectedAssemblyTitle ? readPropertyValue(row, selectedAssemblyTitle) : config.ASSEMBLY_CODE;

        const area = parseNumericWithUnit(areaText);
        const volume = parseNumericWithUnit(volumeText);

        if (area.parseError || volume.parseError) {
            parseErrors.push({
                elementId: String(pluck(row, ['id', 'uuid'], '')),
                areaText,
                volumeText
            });
        }

        const overallStatus = String(pluck(row, ['overall_status', 'status', 'element_status'], 'correct')).toLowerCase();
        if (overallStatus !== 'correct') {
            allCorrect = false;
        }

        if (selectedAssemblyTitle && String(assemblyText).trim() !== String(config.ASSEMBLY_CODE).trim()) {
            allAssemblyMatch = false;
        }

        const key = `${typeName}||${fireRating}||${acousticRating}`;
        if (!groups.has(key)) {
            groups.set(key, {
                typeName,
                fireRating,
                acousticRating,
                elementCount: 0,
                areaValue: 0,
                areaUnit: area.unit,
                volumeValue: 0,
                volumeUnit: volume.unit,
                defaultRate: 12
            });
        }

        const bucket = groups.get(key);
        bucket.elementCount += 1;
        bucket.areaValue += area.value;
        bucket.volumeValue += volume.value;
        if (!bucket.areaUnit && area.unit) {
            bucket.areaUnit = area.unit;
        }
        if (!bucket.volumeUnit && volume.unit) {
            bucket.volumeUnit = volume.unit;
        }
    }

    const grouped = [...groups.values()].sort((left, right) => {
        if (left.typeName !== right.typeName) {
            return left.typeName.localeCompare(right.typeName);
        }
        if (left.fireRating !== right.fireRating) {
            return left.fireRating.localeCompare(right.fireRating);
        }
        return left.acousticRating.localeCompare(right.acousticRating);
    });

    const totals = grouped.reduce((acc, row) => {
        acc.verifiedElementCount += row.elementCount;
        acc.areaValue += row.areaValue;
        acc.volumeValue += row.volumeValue;
        if (!acc.areaUnit && row.areaUnit) {
            acc.areaUnit = row.areaUnit;
        }
        if (!acc.volumeUnit && row.volumeUnit) {
            acc.volumeUnit = row.volumeUnit;
        }
        return acc;
    }, {
        verifiedElementCount: 0,
        areaValue: 0,
        areaUnit: '',
        volumeValue: 0,
        volumeUnit: ''
    });

    const monthCount = monthsBetweenInclusive(milestoneStartDate, milestoneEndDate);
    const timelineMonths = monthCount > 0 ? monthCount : 12;
    const periodLabels = monthCount > 0
        ? buildMonthLabels(milestoneStartDate, timelineMonths)
        : Array.from({ length: timelineMonths }, (_, index) => `Period ${index + 1}`);

    const crossCheck = {
        rawCount: rows.length,
        groupedCount: totals.verifiedElementCount,
        rawArea: totals.areaValue,
        groupedArea: grouped.reduce((sum, row) => sum + row.areaValue, 0),
        rawVolume: totals.volumeValue,
        groupedVolume: grouped.reduce((sum, row) => sum + row.volumeValue, 0),
        parseErrors
    };

    return {
        project: { id: projectId, title: projectTitle },
        model: {
            id: modelId,
            title: modelTitle,
            versionId: modelVersionId,
            versionTitle: modelVersionTitle
        },
        scope: {
            milestoneId,
            milestoneTitle,
            taskStatusId,
            taskStatusTitle,
            scopeTaskIds,
            scopeTaskTitle,
            scopeRowIds,
            scopeRowTitle,
            scopeRowCode,
            scopeRowEntityType,
            startDate: milestoneStartDate,
            endDate: milestoneEndDate,
            timelineMonths,
            periodLabels
        },
        requirements: {
            titles: requestedProperties,
            typeName: reqTypeName,
            fireRating: reqFireRating,
            acousticRating: reqAcousticRating,
            area: reqArea,
            volume: reqVolume,
            assemblyCode: selectedAssemblyTitle
        },
        filters: {
            assemblyCode: config.ASSEMBLY_CODE,
            entityType: config.ENTITY_TYPE || null,
            element_status: selectedQueryProfile.elementStatus || null,
            match_mode: selectedQueryProfile.matchMode || null,
            model_version_id: modelVersionId,
            scope_task_ids: scopeTaskIds,
            scope_row_ids: scopeRowIds,
            milestone_id: milestoneId,
            task_status_id: taskStatusId,
            requested_properties: requestedProperties,
            property_filters: selectedAssemblyTitle ? {
                [selectedAssemblyTitle]: { operator: 'equals', value: config.ASSEMBLY_CODE }
            } : {},
            scope_strategy: selectedScopeStrategy,
            query_profile: selectedQueryProfile.key,
            entity_filter_applied: entityFilterApplied
        },
        aggregates: { groups: grouped, totals, crossCheck },
        queryStats: {
            pages: pages.length,
            rows: rows.length,
            rowsBeforeEntityFilter
        },
        generatedAt: new Date().toISOString(),
        requirementsRecheckNeeded: !allCorrect || !allAssemblyMatch
    };
}

async function buildHtmlFile(config, snapshot, branding) {
    const templatePath = path.join(process.cwd(), 'dashboard-template.html');
    const template = await readFile(templatePath, 'utf8');

    const payload = JSON.stringify({
        elementContext: config.ELEMENT_CONTEXT,
        websiteUrl: config.COMPANY_WEBSITE_URL,
        branding,
        data: snapshot
    });
    const payloadBase64 = Buffer.from(payload, 'utf8').toString('base64');

    const reportTitle = escapeHtml(config.ELEMENT_CONTEXT || DEFAULTS.ELEMENT_CONTEXT);
    const siteUrl = escapeHtml(config.COMPANY_WEBSITE_URL || DEFAULTS.COMPANY_WEBSITE_URL);

    return template
        .replaceAll('__REPORT_TITLE__', reportTitle)
        .replaceAll('__SITE_URL__', siteUrl)
        .replaceAll('__PAYLOAD_BASE64__', payloadBase64);
}

async function main() {
    const cwdPath = process.cwd();
    const config = await loadConfig(cwdPath);

    const snapshot = await buildPlannerlySnapshot(config);
    const branding = await fetchBranding(config.COMPANY_WEBSITE_URL);

    const countDelta = Math.abs(snapshot.aggregates.crossCheck.rawCount - snapshot.aggregates.crossCheck.groupedCount);
    const areaDelta = Math.abs(snapshot.aggregates.crossCheck.rawArea - snapshot.aggregates.crossCheck.groupedArea);
    const volumeDelta = Math.abs(snapshot.aggregates.crossCheck.rawVolume - snapshot.aggregates.crossCheck.groupedVolume);
    if (countDelta !== 0 || areaDelta > 1e-6 || volumeDelta > 1e-6) {
        throw new Error(`Cross-check mismatch: countΔ=${countDelta}, areaΔ=${areaDelta}, volumeΔ=${volumeDelta}`);
    }

    const html = await buildHtmlFile(config, snapshot, branding);
    const outputPath = path.join(cwdPath, 'dashboard.html');
    await writeFile(outputPath, html, 'utf8');

    console.log(JSON.stringify({
        outputPath,
        verifiedElements: snapshot.aggregates.totals.verifiedElementCount,
        totalArea: snapshot.aggregates.totals.areaValue,
        totalVolume: snapshot.aggregates.totals.volumeValue,
        pagesFetched: snapshot.queryStats.pages,
        rowsFetched: snapshot.queryStats.rows,
        rowsBeforeEntityFilter: snapshot.queryStats.rowsBeforeEntityFilter,
        entityType: config.ENTITY_TYPE || null,
        brandingFallback: branding.usedFallbackColors,
        requirementsRecheckNeeded: snapshot.requirementsRecheckNeeded
    }, null, 2));
}

main().catch((error) => {
    console.error(error.message || error);
    process.exit(1);
});
