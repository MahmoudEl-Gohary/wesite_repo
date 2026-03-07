import { test, expect } from '@playwright/test';

test('upload flow test placeholder', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('body')).toBeVisible();
});