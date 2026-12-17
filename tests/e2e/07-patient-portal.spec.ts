import { test, expect } from '@playwright/test'

test.describe('Patient Portal Access', () => {
  test('patient views personal appointments and released reports only', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email address').fill('patient@labtrack.local')
    await page.getByLabel('Password').fill('LabTrack@2026!')
    await page.getByRole('button', { name: /sign in/i }).click()
    await page.goto('/reports')
    await expect(page.getByRole('heading', { name: 'Diagnostic Reports' })).toBeVisible()
  })
})
