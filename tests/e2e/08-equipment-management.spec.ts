import { test, expect } from '@playwright/test'

test.describe('Equipment & Maintenance', () => {
  test('lab admin views and registers laboratory equipment', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email address').fill('labadmin@labtrack.local')
    await page.getByLabel('Password').fill('LabTrack@2026!')
    await page.getByRole('button', { name: /sign in/i }).click()
    await page.goto('/equipment')
    await expect(page.getByRole('heading', { name: 'Laboratory Equipment' })).toBeVisible()
  })
})
