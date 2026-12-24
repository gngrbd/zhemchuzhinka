from locust import HttpUser, task, between


class PearlMarketUser(HttpUser):
    # Пауза между действиями пользователя (от 1 до 3 секунд)
    wait_time = between(1, 3)

    @task(3)
    def view_home(self):
        """Главная витрина — самый частый запрос к БД."""
        self.client.get("/")

    @task(1)
    def view_about(self):
        """Страница 'О нас'."""
        self.client.get("/about/")

    @task(1)
    def view_login(self):
        """Страница входа."""
        self.client.get("/login/")

    @task(1)
    def view_register(self):
        """Страница регистрации."""
        self.client.get("/register/")