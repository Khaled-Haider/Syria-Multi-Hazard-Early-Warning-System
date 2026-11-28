"""Simulate many visitors:  locust -f locustfile.py --host http://127.0.0.1:8000
Then open http://localhost:8089 and try e.g. 300 users, spawn rate 30/s."""
from locust import HttpUser, between, task


class Visitor(HttpUser):
    wait_time = between(1, 5)

    @task(5)
    def home(self):
        self.client.get("/")

    @task(3)
    def hazard(self):
        self.client.get("/hazard/flood/?sub=flash-flood")

    @task(4)
    def api_map(self):
        self.client.get("/api/v1/map/")

    @task(2)
    def api_timeseries(self):
        self.client.get("/api/v1/timeseries/?sub=flash-flood")
