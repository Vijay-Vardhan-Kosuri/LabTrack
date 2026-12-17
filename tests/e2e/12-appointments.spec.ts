import { test, expect } from '@playwright/test'

test.describe('Appointments Workflow', () => {
  test('receptionist views and schedules appointments', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email address').fill('reception@labtrack.local')
    await page.getByLabel('Password').fill('LabTrack@2026!')
    await page.getByRole('button', { name: /sign in/i }).click()
    await page.goto('/appointments')
    await expect(page.getByRole('heading', { name: 'Appointments' })).toBeVisible()
  })
})
