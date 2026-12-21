import { expect, test } from '@playwright/test';
import { signInAs } from './helpers';

test('Network Traffic Monitoring renders analytics and CSV export', async ({ page }) => {
  await signInAs(page, 'analyst');
  await page.getByRole('link', { name: 'Network Traffic' }).click();
  await expect(page.getByRole('heading', { name: 'Network Traffic Monitoring' })).toBeVisible({
    timeout: 15_000,
  });
  await expect(page.getByText('Total Traffic Flows')).toBeVisible({ timeout: 10_000 });
  await expect(page.getByRole('button', { name: 'Export CSV' })).toBeVisible();
});
