import { expect, test } from '@playwright/test';
import { signInAs } from './helpers';

test('Anomaly Detection evaluates flow score and updates comparison', async ({ page }) => {
  await signInAs(page, 'analyst');
  await page.getByRole('link', { name: 'Anomaly Detection' }).click();
  await expect(page.getByRole('heading', { name: 'Anomaly Detection' })).toBeVisible({
    timeout: 15_000,
  });
  await page.getByRole('button', { name: 'Evaluate Anomaly Score' }).click();
  await expect(page.getByText('10.0.5.77').first()).toBeVisible({ timeout: 15_000 });
});
