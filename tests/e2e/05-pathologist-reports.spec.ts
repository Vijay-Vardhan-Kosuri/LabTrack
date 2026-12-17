import { test, expect } from '@playwright/test'

test.describe('Scenario 6 & 7: Pathologist Verification & Report Release', () => {
  test('pathologist reviews pending results and manages reports', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email address').fill('pathologist@labtrack.local')
    await page.getByLabel('Password').fill('LabTrack@2026!')
    await page.getByRole('button', { name: /sign in/i }).click()
    await expect(page).toHaveURL(/dashboard/)

    await page.goto('/report-verification')
    await expect(page.getByRole('heading', { name: 'Report Verification' })).toBeVisible()
    await page.goto('/reports')
    await expect(page.getByRole('heading', { name: 'Diagnostic Reports' })).toBeVisible()
  })
})
