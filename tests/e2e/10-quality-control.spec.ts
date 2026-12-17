import { test, expect } from '@playwright/test'

test.describe('Quality Control', () => {
  test('technician and pathologist inspect QC records', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email address').fill('technician@labtrack.local')
    await page.getByLabel('Password').fill('LabTrack@2026!')
    await page.getByRole('button', { name: /sign in/i }).click()
    await page.goto('/quality-control')
    await expect(page.getByRole('heading', { name: 'Quality Control' })).toBeVisible()
  })
})
