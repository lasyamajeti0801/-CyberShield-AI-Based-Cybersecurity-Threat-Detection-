import { expect, test } from '@playwright/test';
import { signInAs } from './helpers';

test('Models, Audit Logs, Sessions, and Settings pages render operational data', async ({
  page,
}) => {
  await signInAs(page, 'analyst');

  await page.getByRole('link', { name: 'Model Management' }).click();
  await expect(page.getByRole('heading', { name: 'Model & Dataset Management' })).toBeVisible({
    timeout: 15_000,
  });
  await expect(page.getByText('Confusion (TP/FP/FN/TN)')).toBeVisible({ timeout: 10_000 });

  await page.getByRole('link', { name: 'Audit Logs' }).click();
  await expect(page.getByRole('heading', { name: 'Security Audit Logs' })).toBeVisible({
    timeout: 15_000,
  });
  await expect(page.getByRole('button', { name: 'Compliance CSV Export' })).toBeVisible();

  await page.getByRole('link', { name: 'My Sessions' }).click();
  await expect(page.getByRole('heading', { name: 'Active JWT Sessions' })).toBeVisible({
    timeout: 15_000,
  });

  await page.getByRole('link', { name: 'Settings' }).click();
  await expect(page.getByRole('heading', { name: 'Settings & Detection Configuration' })).toBeVisible({
    timeout: 15_000,
  });
});
