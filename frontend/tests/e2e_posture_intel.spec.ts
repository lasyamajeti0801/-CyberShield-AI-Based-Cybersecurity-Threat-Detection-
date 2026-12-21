import { expect, test } from '@playwright/test';
import { signInAs } from './helpers';

test('Assets, Vulnerabilities, and Threat Intelligence pages render and correlate IOCs', async ({
  page,
}) => {
  await signInAs(page, 'analyst');

  await page.getByRole('link', { name: 'Asset Inventory' }).click();
  await expect(page.getByRole('heading', { name: 'Asset Inventory' })).toBeVisible();
  await expect(page.getByText('fw-edge-01').first()).toBeVisible({ timeout: 10_000 });

  await page.getByRole('link', { name: 'Vulnerabilities' }).click();
  await expect(page.getByRole('heading', { name: 'Vulnerability Management' })).toBeVisible();
  await expect(page.getByText('CVE-2026-1042').first()).toBeVisible({ timeout: 10_000 });

  await page.getByRole('link', { name: 'Threat Intelligence' }).click();
  await expect(page.getByRole('heading', { name: 'Threat Intelligence Feeds' })).toBeVisible();
  await page.getByRole('button', { name: 'Correlate Logs with IOCs' }).click();
  await expect(page.getByText(/Correlation complete:/i)).toBeVisible({ timeout: 10_000 });
});
