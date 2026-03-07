import { test, expect } from '@playwright/test';

test.beforeEach(async ({ page }) => {
  await page.route('**/api/auth/login', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ access_token: 'fake-token' }),
    });
  });

  await page.goto('/');
  await page.getByLabel('Email Address').fill('doctor@hospital.com');
  await page.getByLabel('Password').fill('123456');
  await page.getByRole('button', { name: 'Sign In' }).click();
});

test('user enters workspace after login', async ({ page }) => {
  await expect(page.locator('body')).toContainText('New Analysis');
});

test('user can navigate to history screen', async ({ page }) => {
  await page.getByRole('button', { name: 'History' }).click();
  await expect(page.locator('body')).toContainText('History');
});