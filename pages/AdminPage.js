class AdminPage {
  /**
   * @param {import('@playwright/test').Page} page
   */
  constructor(page) {
    this.page = page;

    // Nav
    this.adminMenuLink = page.getByRole('link', { name: 'Admin' });

    // Header / Add
    this.addButton = page.getByRole('button', { name: 'Add' });
    this.pageHeader = page.locator('.oxd-topbar-header-breadcrumb h6').last();

    // Add/Edit User form fields
    this.userRoleDropdown = page.locator('.oxd-select-text').first();
    this.employeeNameInput = page.getByPlaceholder('Type for hints...');
    this.statusDropdown = page.locator('.oxd-select-text').nth(1);
    this.usernameInputs = page.locator('input[autocomplete="off"]');
    this.passwordInput = page.locator('input[type="password"]').first();
    this.confirmPasswordInput = page.locator('input[type="password"]').nth(1);
    this.saveButton = page.getByRole('button', { name: 'Save' });

    // Search filters
    this.searchUsernameInput = page
  .locator('.oxd-form .oxd-input-group')
  .filter({ hasText: 'Username' })
  .locator('input');
    this.searchButton = page.getByRole('button', { name: 'Search' });
    this.resetButton = page.getByRole('button', { name: 'Reset' });

    // Table
    this.tableRows = page.locator('.oxd-table-card');
    this.recordsFoundText = page.locator('.orangehrm-horizontal-padding.orangehrm-vertical-padding span').first();
    this.noRecordsFound = page.locator('span.oxd-text--span').filter({ hasText: 'No Records Found' });

    // Row-level actions
    this.editIconInRow = (row) => row.locator('.bi-pencil-fill, [class*="edit"]').first();
    this.deleteIconInRow = (row) => row.locator('.bi-trash, [class*="trash"]').first();

    // Delete confirmation modal
    this.confirmDeleteButton = page.getByRole('button', { name: 'Yes, Delete' });

    // Toast
    this.toastMessage = page.locator('.oxd-toast-content');
  }

  async gotoUserManagement() {
    await this.adminMenuLink.click();
    await this.page.waitForURL(/viewSystemUsers/);
  }

  async clickAdd() {
    await this.addButton.click();
    await this.page.waitForURL(/saveSystemUser/);
  }

  async selectDropdownOption(dropdownLocator, optionText) {
    await dropdownLocator.click();
    await this.page
      .locator('.oxd-select-dropdown .oxd-select-option', { hasText: optionText })
      .click();
  }

  /**
   * Fill and submit the Add User form.
   * @param {{userRole: string, employeeName: string, status: string, username: string, password: string}} user
   */
  async addUser(user) {
    await this.selectDropdownOption(this.userRoleDropdown, user.userRole);
    await this.employeeNameInput.fill(user.employeeName);
    // wait for and pick the first autocomplete suggestion
    await this.page.locator('.oxd-autocomplete-option').first().click();
    await this.selectDropdownOption(this.statusDropdown, user.status);

    await this.usernameInputs.nth(0).fill(user.username);
    await this.passwordInput.fill(user.password);
    await this.confirmPasswordInput.fill(user.password);

    await this.saveButton.click();
    await this.page.waitForURL(/viewSystemUsers/);
  }

  async searchByUsername(username) {
    await this.searchUsernameInput.fill(username);
    await this.searchButton.click();
    await this.page.waitForLoadState('networkidle');
  }

  async resetSearch() {
    await this.resetButton.click();
  }

  getFirstResultRow() {
    return this.tableRows.first();
  }

  async openEditForFirstResult() {
    const row = this.getFirstResultRow();
    await this.editIconInRow(row).click();
    await this.page.waitForURL(/saveSystemUser/);
  }

  /**
   * Edit fields on an already-opened Edit User form. Any field left undefined is untouched.
   * @param {{status?: string, userRole?: string, employeeName?: string, password?: string}} updates
   */
  async editUser(updates) {
    if (updates.userRole) {
      await this.selectDropdownOption(this.userRoleDropdown, updates.userRole);
    }
    if (updates.employeeName) {
      await this.employeeNameInput.fill('');
      await this.employeeNameInput.fill(updates.employeeName);
      await this.page.locator('.oxd-autocomplete-option').first().click();
    }
    if (updates.status) {
      await this.selectDropdownOption(this.statusDropdown, updates.status);
    }
    await this.saveButton.click();
    await this.page.waitForURL(/viewSystemUsers/);
  }

  async deleteFirstResult() {
    const row = this.getFirstResultRow();
    await this.deleteIconInRow(row).click();
    await this.confirmDeleteButton.click();
    await this.page.waitForLoadState('networkidle');
  }
}

module.exports = { AdminPage };
