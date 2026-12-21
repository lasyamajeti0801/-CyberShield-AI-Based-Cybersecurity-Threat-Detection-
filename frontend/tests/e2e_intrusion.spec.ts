import { expect, test } from '@playwright/test';
import { signInAs } from './helpers';

test('AI Intrusion Detection classifies a suspicious flow record', async ({ page }) => {
  await signInAs(page, 'analyst');
  await page.getByRole('link', { name: 'Intrusion Detection' }).click();
  await expect(page.getByRole('heading', { name: 'AI Intrusion Detection' })).toBeVisible({
    timeout: 15_000,
  });
  await page.getByRole('button', { name: 'Detect Threat' }).click();
  await expect(page.getByText('THREAT').first()).toBeVisible({ timeout: 15_000 });
});
