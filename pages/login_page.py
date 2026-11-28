from playwright.sync_api import Page, expect


class LoginPage:
    def __init__(self, page: Page, base_url: str):
        self.page, self.base_url = page, base_url
        self.username = page.get_by_test_id("username")
        self.password = page.get_by_test_id("password")
        self.submit = page.get_by_test_id("login-btn")
        self.error = page.get_by_test_id("login-error")

    def open(self):
        self.page.goto(self.base_url + "/")
        return self

    def login(self, username: str, password: str):
        self.username.fill(username)
        self.password.fill(password)
        self.submit.click()

    def expect_error(self, text: str):
        expect(self.error).to_have_text(text)
