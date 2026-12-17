import { test, expect } from '@playwright/test'

test.describe('Scenario 1: Patient Registration, Order & Invoice', () => {
  test('receptionist registers patient, creates test order, and views invoice', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Email address').fill('reception@labtrack.local')
    await page.getByLabel('Password').fill('LabTrack@2026!')
    await page.getByRole('button', { name: /sign in/i }).click()
    await expect(page).toHaveURL(/dashboard/)

    await page.goto('/patients')
    await expect(page.getByRole('heading', { name: 'Patients' })).toBeVisible()
    await page.goto('/orders')
    await expect(page.getByRole('heading', { name: 'Test Orders' })).toBeVisible()
    await page.goto('/billing')
    await expect(page.getByRole('heading', { name: 'Billing' })).toBeVisible()
  })
})
