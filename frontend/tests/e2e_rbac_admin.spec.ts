import { expect, test } from '@playwright/test';
import { signInAs } from './helpers';

test('Admin user accesses Administration while Viewer is restricted from mutations', async ({
  page,
}) => {
  await signInAs(page, 'secadmin');
  await expect(page.getByRole('link', { name: 'Administration' })).toBeVisible();
  await page.getByRole('link', { name: 'Administration' }).click();
  await expect(
    page.getByRole('heading', { name: 'Administration & RBAC Management' }),
  ).toBeVisible();
  await page.getByRole('button', { name: 'Logout' }).click();
  await expect(page).toHaveURL(/\/login/);

  await signInAs(page, 'viewer');
  await expect(page.getByRole('link', { name: 'Administration' })).toHaveCount(0);
  await page.getByRole('link', { name: 'Security Alerts' }).click();
  await expect(page.getByRole('button', { name: 'Create Alert' })).toHaveCount(0);
});
