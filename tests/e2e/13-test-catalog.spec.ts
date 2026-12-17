import { test, expect } from '@playwright/test'

test.describe('Test Catalog', () => {
  test('lab admin views diagnostic test catalog', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email address').fill('labadmin@labtrack.local')
    await page.getByLabel('Password').fill('LabTrack@2026!')
    await page.getByRole('button', { name: /sign in/i }).click()
    await page.goto('/test-catalog')
    await expect(page.getByRole('heading', { name: 'Test Catalog' })).toBeVisible()
  })
})
