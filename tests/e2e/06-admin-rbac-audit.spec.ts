import { test, expect } from '@playwright/test'

test.describe('Scenario 9-12: Admin, Inventory, Audit & RBAC', () => {
  test('super admin accesses users, roles, audit logs, and settings', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email address').fill('superadmin@labtrack.local')
    await page.getByLabel('Password').fill('LabTrack@2026!')
    await page.getByRole('button', { name: /sign in/i }).click()
    await expect(page).toHaveURL(/dashboard/)

    for (const [path, heading] of [
      ['/users', 'User Management'],
      ['/roles', 'Roles & Permissions'],
      ['/audit-logs', 'Audit Logs'],
      ['/settings', 'Laboratory Settings'],
    ]) {
      await page.goto(path)
      await expect(page.getByRole('heading', { name: heading })).toBeVisible()
    }
  })
})
