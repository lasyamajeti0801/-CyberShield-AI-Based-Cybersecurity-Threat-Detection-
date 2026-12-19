import { expect, test } from '@playwright/test';

test.describe('CyberShield End-to-End SOC Workflows', () => {
  test('unauthenticated user redirects to login, authenticates, and navigates modules', async ({
    page,
  }) => {
    await page.goto('/');
    await expect(page).toHaveURL(/\/login/);

    await page.getByLabel('Username or Email').fill('analyst');
    await page.getByLabel('Password').fill('CyberShield!Dev2026');
    await page.getByRole('button', { name: 'Sign In' }).click();

    await expect(page.getByRole('heading', { name: 'Security Operations Dashboard' })).toBeVisible({
      timeout: 15_000,
    });
    await expect(page.getByText('Total Monitored Events')).toBeVisible();
    await expect(page.getByText('Network Risk Score')).toBeVisible();

    // Toggle light/dark mode
    const html = page.locator('html');
    await expect(html).toHaveClass(/dark/);
    await page.getByRole('button', { name: 'Toggle light or dark theme' }).click();
    await expect(html).not.toHaveClass(/dark/);
    await page.getByRole('button', { name: 'Toggle light or dark theme' }).click();
    await expect(html).toHaveClass(/dark/);

    // Phishing Analyzer flow
    await page.getByRole('link', { name: 'Phishing Analyzer' }).click();
    await expect(page.getByRole('heading', { name: 'Offline Phishing Detection' })).toBeVisible();
    await page
      .getByPlaceholder('http://192.168.10.5/verify-login-secure.tk')
      .fill('http://192.168.10.22/verify-login.tk');
    await page.getByRole('button', { name: 'Run Offline Phishing Check' }).click();
    await expect(page.getByText('Recommended Defensive Actions')).toBeVisible({ timeout: 10_000 });

    // Explainable AI flow
    await page.getByRole('link', { name: 'Explainable AI' }).click();
    await expect(page.getByRole('heading', { name: 'Explainable AI (SHAP & LIME)' })).toBeVisible();
    await page.getByRole('button', { name: 'Explain Prediction' }).click();
    await expect(page.getByText('Model Limitations')).toBeVisible({ timeout: 20_000 });

    // Alerts flow
    await page.getByRole('link', { name: 'Security Alerts' }).click();
    await expect(page.getByRole('heading', { name: 'Security Alerts' })).toBeVisible();
    await page.getByPlaceholder('Suspicious outbound C2 beacon').fill('E2E Verification Alert');
    await page.getByRole('button', { name: 'Create Alert' }).click();
    await expect(page.getByRole('cell', { name: 'E2E Verification Alert' }).first()).toBeVisible({
      timeout: 10_000,
    });

    // Reports flow
    await page.getByRole('link', { name: 'Reports & Export' }).click();
    await expect(page.getByRole('heading', { name: 'Reports & Analytics' })).toBeVisible();
    await page.getByPlaceholder('Executive Security Summary').fill('E2E Executive Security Report');
    await page.getByRole('button', { name: 'Generate Report' }).click();
    await expect(page.getByText('E2E Executive Security Report').first()).toBeVisible({
      timeout: 10_000,
    });
  });
});
