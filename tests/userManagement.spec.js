const { test, expect } = require('@playwright/test');
const { LoginPage } = require('../pages/LoginPage');
const { AdminPage } = require('../pages/AdminPage');

const ADMIN_USERNAME = 'Admin';
const ADMIN_PASSWORD = 'admin123';

// Unique username per run so re-runs don't clash with leftover data
const runId = Date.now();
const newUser = {
  userRole: 'ESS',
  employeeName: 'Amelia',
  status: 'Enabled',
  username: `qa_auto_${runId}`,
  password: 'Automate@123',
};

test.describe.serial('OrangeHRM - User Management E2E (Admin module)', () => {
  test.beforeEach(async ({ page }) => {
    const loginPage = new LoginPage(page);
    await loginPage.goto();
    await loginPage.login(ADMIN_USERNAME, ADMIN_PASSWORD);
  });

  test('TC01 - Navigate to Admin > User Management module', async ({ page }) => {
    const adminPage = new AdminPage(page);
    await adminPage.gotoUserManagement();
    await expect(adminPage.pageHeader).toHaveText('User Management');
  });

  test('TC02 - Add a new user successfully', async ({ page }) => {
    const adminPage = new AdminPage(page);
    await adminPage.gotoUserManagement();
    await adminPage.clickAdd();
    await adminPage.addUser(newUser);

    await adminPage.searchByUsername(newUser.username);
    await expect(adminPage.getFirstResultRow()).toContainText(newUser.username);
  });

  test('TC03 - Search for the newly created user', async ({ page }) => {
    const adminPage = new AdminPage(page);
    await adminPage.gotoUserManagement();
    await adminPage.searchByUsername(newUser.username);
    await expect(adminPage.getFirstResultRow()).toContainText(newUser.username);
    await expect(adminPage.getFirstResultRow()).toContainText(newUser.userRole);
  });

  test('TC04 - Search with a non-existent username shows no records', async ({ page }) => {
    const adminPage = new AdminPage(page);
    await adminPage.gotoUserManagement();
    await adminPage.searchByUsername('no_such_user_xyz_999');
    await expect(adminPage.noRecordsFound).toBeVisible();
  });

  test('TC05 - Edit user details (status) and save', async ({ page }) => {
    const adminPage = new AdminPage(page);
    await adminPage.gotoUserManagement();
    await adminPage.searchByUsername(newUser.username);
    await adminPage.openEditForFirstResult();
    await adminPage.editUser({ status: 'Disabled' });
  });

  test('TC06 - Validate the updated user details persisted', async ({ page }) => {
    const adminPage = new AdminPage(page);
    await adminPage.gotoUserManagement();
    await adminPage.searchByUsername(newUser.username);
    await expect(adminPage.getFirstResultRow()).toContainText('Disabled');
  });

  test('TC07 - Delete the created user', async ({ page }) => {
    const adminPage = new AdminPage(page);
    await adminPage.gotoUserManagement();
    await adminPage.searchByUsername(newUser.username);
    await adminPage.deleteFirstResult();
  });

  test('TC08 - Validate deleted user no longer exists', async ({ page }) => {
    const adminPage = new AdminPage(page);
    await adminPage.gotoUserManagement();
    await adminPage.searchByUsername(newUser.username);
    await expect(adminPage.noRecordsFound).toBeVisible();
  });
});
