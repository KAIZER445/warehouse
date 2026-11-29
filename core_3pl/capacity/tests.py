from decimal import Decimal

from django.db import transaction
from django.test import TestCase, TransactionTestCase
from rest_framework import status
from rest_framework.test import APIClient

from capacity.adapters.driven.repositories import CapacityRepository
from capacity.models import Capacity
from users.models import Ops, User


class CapacityEndpointsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.capacity = Capacity.objects.create(
            total_capacity=Decimal("100000.00000"),
            current_allocated_space=Decimal("1000.00000")
        )
        # Register and auth ops user
        self.client.post("/user/register/", {
            "email": "ops_cap@example.com",
            "password": "Password123!",
            "role": "ops",
            "full_name": "Cap Ops",
            "department": "capacity_management"
        }, format="json")
        tok_res = self.client.post("/api/token/", {
            "email": "ops_cap@example.com",
            "password": "Password123!"
        }, format="json")
        token = tok_res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_get_capacity(self):
        res = self.client.get("/capacity/get/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(Decimal(res.data["total_capacity"]), Decimal("100000.00000"))

    def test_update_allocated_space_addition(self):
        res = self.client.patch("/capacity/update-allocated-space/", {
            "amount": "500.00000",
            "operation": "addition"
        }, format="json")
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.capacity.refresh_from_db()
        self.assertEqual(self.capacity.current_allocated_space, Decimal("1500.00000"))

    def test_update_allocated_space_subtraction(self):
        res = self.client.patch("/capacity/update-allocated-space/", {
            "amount": "500.00000",
            "operation": "subtraction"
        }, format="json")
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.capacity.refresh_from_db()
        self.assertEqual(self.capacity.current_allocated_space, Decimal("500.00000"))


class CapacityTransactionTestCase(TransactionTestCase):
    """Run without a wrapping transaction to catch select_for_update misuse."""

    def setUp(self):
        self.client = APIClient()
        self.client.post("/user/register/", {
            "email": "ops_txn@example.com",
            "password": "Password123!",
            "role": "ops",
            "full_name": "Txn Ops",
            "department": "capacity_management"
        }, format="json")
        tok_res = self.client.post("/api/token/", {
            "email": "ops_txn@example.com",
            "password": "Password123!"
        }, format="json")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tok_res.data['access']}")

    def test_get_capacity_without_wrapping_transaction(self):
        Capacity.objects.create(
            total_capacity=Decimal("100000.00000"),
            current_allocated_space=Decimal("1000.00000")
        )
        res = self.client.get("/capacity/get/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(Decimal(res.data["total_capacity"]), Decimal("100000.00000"))
        self.assertEqual(Decimal(res.data["current_allocated_space"]), Decimal("1000.00000"))

    def test_update_allocated_space_without_wrapping_transaction(self):
        capacity = Capacity.objects.create(
            total_capacity=Decimal("1000.00000"),
            current_allocated_space=Decimal("100.00000")
        )
        res = self.client.patch("/capacity/update-allocated-space/", {
            "amount": "50.00000",
            "operation": "addition"
        }, format="json")
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        capacity.refresh_from_db()
        self.assertEqual(capacity.current_allocated_space, Decimal("150.00000"))

    def test_no_capacity_row(self):
        repo = CapacityRepository()
        # read-only get() needs no transaction and returns None
        self.assertIsNone(repo.get())
        # get_for_update() returns None inside a transaction when no row exists
        with transaction.atomic():
            self.assertIsNone(repo.get_for_update())
        # PATCH reports ValueError as 400, not a 500
        res = self.client.patch("/capacity/update-allocated-space/", {
            "amount": "50.00000",
            "operation": "addition"
        }, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(res.data["error"], "Capacity configuration not found")
