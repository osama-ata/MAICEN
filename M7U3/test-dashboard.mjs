#!/usr/bin/env node

import path from 'node:path';
import { JSDOM, VirtualConsole } from 'jsdom';

function waitFor(ms) {
    return new Promise((resolve) => {
        setTimeout(resolve, ms);
    });
}

function toNumberFromCurrency(textValue) {
    const cleaned = String(textValue || '').replace(/[^\d.-]/g, '');
    return Number(cleaned || 0);
}

async function runTest() {
    const filePath = path.join(process.cwd(), 'dashboard.html');
    const errors = [];

    const virtualConsole = new VirtualConsole();
    virtualConsole.on('jsdomError', (error) => {
        errors.push(`jsdomError: ${error.message}`);
    });
    virtualConsole.on('error', (message) => {
        errors.push(`console.error: ${message}`);
    });

    const dom = await JSDOM.fromFile(filePath, {
        runScripts: 'dangerously',
        pretendToBeVisual: true,
        virtualConsole
    });

    await waitFor(1800);

    const documentNode = dom.window.document;
    const countText = documentNode.querySelector('#kpiCount')?.textContent?.trim() || '';
    const baseText = documentNode.querySelector('#kpiBase')?.textContent?.trim() || '';
    const riskText = documentNode.querySelector('#kpiRisk')?.textContent?.trim() || '';
    const riskLabelBefore = documentNode.querySelector('#riskLabel')?.textContent?.trim() || '';

    const estimateRows = documentNode.querySelectorAll('#estimateTableBody tr').length;
    const evmCells = documentNode.querySelectorAll('#evmStrip .evm-kpi').length;

    if (!countText) {
        errors.push('KPI count did not populate.');
    }
    if (!baseText) {
        errors.push('Base estimate KPI did not populate.');
    }
    if (!riskText) {
        errors.push('Risk-adjusted KPI did not populate.');
    }
    if (estimateRows <= 0) {
        errors.push('Estimate table has no rows.');
    }
    if (evmCells < 6) {
        errors.push('EVM KPI strip is incomplete.');
    }

    const before = toNumberFromCurrency(riskText);
    const slider = documentNode.querySelector('#riskSlider');
    slider.value = '20';
    slider.dispatchEvent(new dom.window.Event('input', { bubbles: true }));
    await waitFor(100);
    const after = toNumberFromCurrency(documentNode.querySelector('#kpiRisk')?.textContent || '');
    const riskLabelAfter = documentNode.querySelector('#riskLabel')?.textContent?.trim() || '';

    if (before > 0 && !(after > before)) {
        errors.push('Risk slider did not increase risk-adjusted total for non-zero base estimate.');
    }
    if (!riskLabelAfter.includes('20%')) {
        errors.push('Risk slider did not update risk label percentage.');
    }
    if (riskLabelBefore === riskLabelAfter) {
        errors.push('Risk label did not change after slider input.');
    }

    const provenance = documentNode.querySelector('#provenanceBlock')?.textContent || '';
    if (!provenance.includes('project_id:')) {
        errors.push('Provenance block missing project_id.');
    }
    if (!provenance.includes('scenario_end_values:')) {
        errors.push('Provenance block missing scenario end values.');
    }

    if (errors.length > 0) {
        throw new Error(errors.join('\n'));
    }

    console.log('dashboard.html smoke test passed');
}

runTest().catch((error) => {
    console.error(error.message || error);
    process.exit(1);
});
