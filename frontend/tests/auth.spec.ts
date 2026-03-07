import { test, expect } from '@playwright/test';

test.beforeEach(async ({ page }) => {
  await page.route('**/api/auth/login', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ access_token: 'fake-token' }),
    });
  });

  await page.route('**/api/history**', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        items: [],
        total: 0,
        pages: 1,
      }),
    });
  });

  await page.goto('/');
  await page.getByLabel('Email Address').fill('doctor@hospital.com');
  await page.getByLabel('Password').fill('123456');
  await page.getByRole('button', { name: 'Sign In' }).click();
  await page.getByRole('button', { name: 'History' }).click();
});

test('history screen loads', async ({ page }) => {
  await expect(page.locator('body')).toContainText('History');
});