import { expect, test } from "@playwright/test";

test("consumer OS opens without developer telemetry", async ({ page }) => {
  await page.goto("./");
  await expect(page.getByRole("heading", { name: "MISSASI OS" }).first()).toBeVisible();
  await expect(page.getByText("Good morning, gorgeous.")).toBeVisible();
  await expect(page.getByText("Session events")).toHaveCount(0);
  await expect(page.getByRole("button", { name: "Toggle developer toolbar" })).toBeVisible();
});

test("shared simulator session drives OS, Remote, and laboratory modes", async ({ page }) => {
  await page.goto("./");
  await expect(page.getByRole("heading", { name: "MISSASI OS" }).first()).toBeVisible();
  await page.getByRole("button", { name: "Toggle developer toolbar" }).click();
  await page.getByRole("button", { name: "Ignition on" }).click();
  await expect(page.getByText("booting", { exact: false }).first()).toBeVisible();
  await page.getByRole("button", { name: "MISSASI Remote" }).click();
  await expect(page.getByRole("heading", { name: "MISSASI Remote" }).first()).toBeVisible();
  await page.getByRole("button", { name: "Close developer toolbar" }).click();
  await page.getByRole("button", { name: "Begin pairing" }).click();
  await expect(page.getByText("waiting approval", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Toggle developer toolbar" }).click();
  await page.getByRole("button", { name: "Design Studio" }).click();
  await expect(page.getByRole("heading", { name: "Design Studio" }).first()).toBeVisible();
});

test("OS applications expose functional navigation, radio, phone and vehicle controls", async ({ page }) => {
  await page.goto("./");
  await page.getByRole("button", { name: "navigation" }).click();
  await page.getByRole("button", { name: "Start demo route" }).click();
  await expect(page.getByText("To Demo overlook")).toBeVisible();
  await page.getByRole("button", { name: "radio" }).click();
  await page.getByRole("button", { name: "Play" }).click();
  await expect(page.getByText("On air")).toBeVisible();
  await page.getByRole("button", { name: "phone" }).click();
  await page.getByRole("button", { name: /Maya/ }).click();
  await expect(page.getByText("Incoming simulated call")).toBeVisible();
  await page.getByRole("button", { name: "Toggle developer toolbar" }).click();
  await page.getByRole("button", { name: "Ignition on" }).click();
  await page.getByRole("button", { name: "Complete boot" }).click();
  await page.getByRole("button", { name: "Close developer toolbar" }).click();
  await page.getByRole("button", { name: "vehicle" }).click();
  await page.getByRole("button", { name: "R", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Rear parking view" })).toBeVisible();
  await expect(page.getByText("Feed unavailable")).toBeVisible();
});

test("theme selection remains local and visible", async ({ page }) => {
  await page.goto("./");
  await page.getByRole("button", { name: "Toggle developer toolbar" }).click();
  await page.getByLabel("Theme").selectOption("high-contrast");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "high-contrast");
  await page.reload();
  await page.getByRole("button", { name: "Toggle developer toolbar" }).click();
  await expect(page.getByLabel("Theme")).toHaveValue("high-contrast");
});
