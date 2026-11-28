from playwright.sync_api import Page, expect


class TasksPage:
    def __init__(self, page: Page):
        self.page = page
        self.input = page.get_by_test_id("task-input")
        self.add_btn = page.get_by_test_id("add-btn")
        self.error = page.get_by_test_id("error")
        self.items = page.get_by_test_id("task")
        self.count = page.get_by_test_id("count")

    def add(self, title: str):
        self.input.fill(title)
        self.add_btn.click()

    def item(self, title: str):
        return self.items.filter(has_text=title)

    def toggle(self, title: str):
        self.item(title).get_by_test_id("toggle").click()

    def delete(self, title: str):
        self.item(title).get_by_test_id("delete").click()

    def expect_open_count(self, n: int):
        expect(self.count).to_have_text(f"{n} open")
