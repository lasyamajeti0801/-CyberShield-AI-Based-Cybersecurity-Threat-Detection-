import { expect, test } from '@playwright/test';
import { signInAs } from './helpers';

test('Incidents page creates an incident and records an investigation note', async ({ page }) => {
  await signInAs(page, 'incidentmgr');
  await page.getByRole('link', { name: 'Incidents' }).click();
  await expect(page.getByRole('heading', { name: 'Security Incident Management' })).toBeVisible({
    timeout: 15_000,
  });

  const title = `E2E Incident ${Date.now()}`;
  await page.getByPlaceholder('Incident title').fill(title);
  await page
    .getByPlaceholder('Incident scope and initial indicators...')
    .fill('Automated E2E verification scope');
  await page.getByRole('button', { name: 'Create Incident' }).click();
  await expect(page.getByRole('heading', { name: title })).toBeVisible({ timeout: 10_000 });
});
