import { test, expect } from '@playwright/test'

test.describe('Unauthorized Access & RBAC Route Guards', () => {
  test('unauthenticated user is redirected to login from protected routes', async ({ page }) => {
    for (const path of ['/patients', '/billing', '/users', '/roles', '/audit-logs']) {
      await page.goto(path)
      await expect(page).toHaveURL(/login/)
    }
  })
})
