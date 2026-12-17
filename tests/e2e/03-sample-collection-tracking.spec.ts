import { test, expect } from '@playwright/test'

test.describe('Scenario 2 & 3: Sample Collection and Tracking', () => {
  test('phlebotomist accesses sample collection and tracking pages', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email address').fill('phlebotomist@labtrack.local')
    await page.getByLabel('Password').fill('LabTrack@2026!')
    await page.getByRole('button', { name: /sign in/i }).click()
    await expect(page).toHaveURL(/dashboard/)

    await page.goto('/samples')
    await expect(page.getByRole('heading', { name: 'Sample Collection' })).toBeVisible()
    await page.goto('/sample-tracking')
    await expect(page.getByRole('heading', { name: 'Sample Tracking' })).toBeVisible()
  })
})
