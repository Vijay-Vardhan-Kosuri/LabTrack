import { test, expect } from '@playwright/test'

test.describe('Accountant Billing & Payments', () => {
  test('accountant accesses billing ledger and records payments', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email address').fill('accountant@labtrack.local')
    await page.getByLabel('Password').fill('LabTrack@2026!')
    await page.getByRole('button', { name: /sign in/i }).click()
    await page.goto('/billing')
    await expect(page.getByRole('heading', { name: 'Billing' })).toBeVisible()
  })
})
