import { expect, Page } from '@playwright/test';

export async function signInAs(page: Page, username: string, password = 'CyberShield!Dev2026') {
  await page.goto('/login');
  await page.getByLabel('Username or Email').fill(username);
  await page.getByLabel('Password').fill(password);
  await page.getByRole('button', { name: 'Sign In' }).click();
  await expect(page.getByRole('heading', { name: 'Security Operations Dashboard' })).toBeVisible({
    timeout: 20_000,
  });
}
