import { test, expect } from '@playwright/test'

test.describe('Inventory & Low Stock Alerts', () => {
  test('inventory manager monitors reagents and consumables', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email address').fill('inventory@labtrack.local')
    await page.getByLabel('Password').fill('LabTrack@2026!')
    await page.getByRole('button', { name: /sign in/i }).click()
    await page.goto('/inventory')
    await expect(page.getByRole('heading', { name: 'Inventory Management' })).toBeVisible()
  })
})
