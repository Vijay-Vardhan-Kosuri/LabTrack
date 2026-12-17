import { test, expect } from '@playwright/test'

test.describe('Scenario 4 & 5: Test Allocation & Technician Workspace', () => {
  test('technician opens allocation and result entry workspace', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email address').fill('technician@labtrack.local')
    await page.getByLabel('Password').fill('LabTrack@2026!')
    await page.getByRole('button', { name: /sign in/i }).click()
    await expect(page).toHaveURL(/dashboard/)

    await page.goto('/test-allocation')
    await expect(page.getByRole('heading', { name: 'Test Allocation' })).toBeVisible()
    await page.goto('/workspace')
    await expect(page.getByRole('heading', { name: 'Technician Workspace' })).toBeVisible()
  })
})
