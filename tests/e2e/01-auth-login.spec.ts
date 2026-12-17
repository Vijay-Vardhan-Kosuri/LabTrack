import { test, expect } from '@playwright/test'

test.describe('Authentication Flow', () => {
  test('displays login page and validates empty submission', async ({ page }) => {
    await page.goto('/login')
    await expect(page.getByText('Sign in to your account')).toBeVisible()
    await page.getByRole('button', { name: /sign in/i }).click()
    await expect(page.getByText(/Enter a valid email address/i)).toBeVisible()
  })

  test('navigates to forgot password and registration pages', async ({ page }) => {
    await page.goto('/login')
    await page.getByText('Forgot password?').click()
    await expect(page).toHaveURL(/forgot-password/)
    await page.goto('/login')
    await page.getByText('Create an account').click()
    await expect(page).toHaveURL(/register/)
  })
})
