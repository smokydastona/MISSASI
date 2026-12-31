import { expect, test } from "@playwright/test";

test("shared simulator session drives OS, Remote, and laboratory modes", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "MISSASI OS" }).first()).toBeVisible();
  await page.getByRole("button", { name: "Toggle developer toolbar" }).click();
  await page.getByRole("button", { name: "Ignition on" }).click();
  await expect(page.getByText("booting", { exact: false }).first()).toBeVisible();
  await page.getByRole("button", { name: "MISSASI Remote" }).click();
  await expect(page.getByRole("heading", { name: "MISSASI Remote" }).first()).toBeVisible();
  await page.getByRole("button", { name: "Begin pairing" }).click();
  await expect(page.getByText("waiting approval", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Design Studio" }).click();
  await expect(page.getByRole("heading", { name: "Design Studio" }).first()).toBeVisible();
});

test("theme selection remains local and visible", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Toggle developer toolbar" }).click();
  await page.getByLabel("Theme").selectOption("high-contrast");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "high-contrast");
  await page.reload();
  await expect(page.getByLabel("Theme")).toHaveValue("high-contrast");
});
