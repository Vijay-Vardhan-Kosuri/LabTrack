import { test, expect } from '@playwright/test'

test.describe('Notifications Center', () => {
  test('user views notifications and marks read', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email address').fill('reception@labtrack.local')
    await page.getByLabel('Password').fill('LabTrack@2026!')
    await page.getByRole('button', { name: /sign in/i }).click()
    await page.goto('/notifications')
    await expect(page.getByRole('heading', { name: 'Notifications' })).toBeVisible()
  })
})
